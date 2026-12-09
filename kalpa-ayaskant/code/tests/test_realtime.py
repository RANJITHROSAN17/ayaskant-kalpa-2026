"""Causal navigator behavior tests using synthetic observations from a real map."""
from __future__ import annotations

import inspect
from dataclasses import fields, replace
from pathlib import Path
import time
import unittest

import numpy as np

from src.datalib import load_map
from src.magnav import AnomalyMap
from src.realtime import GnssFix, NavigationInput, RealtimeConfig, RealtimeNavigator
from src.scenario import ScenarioConfig, SyntheticScenario, horizontal_error_m


class RealtimeNavigatorTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        data_dir = Path(__file__).resolve().parents[1] / "data"
        grid, lat, lon, altitude = load_map(data_dir, "Perth_800")
        cls.amap = AnomalyMap(lat, lon, grid)
        cls.initial_lat = float((lat[0] + lat[-1]) / 2)
        cls.initial_lon = float((lon[0] + lon[-1]) / 2)
        cls.altitude = altitude

    def navigator(self, **overrides):
        values = {
            "rejuvenation_fraction": 0.01,
            "rejuvenation_sigma_m": 300.0,
            "measurement_sigma_nt": 5.0,
        }
        values.update(overrides)
        return RealtimeNavigator(
            self.amap, self.initial_lat, self.initial_lon, "Perth_800",
            RealtimeConfig(**values),
        )

    def scenario(self, **overrides):
        values = {"noise_sigma_nt": 5.0, "duration_s": 100.0}
        values.update(overrides)
        return SyntheticScenario(
            self.amap, self.initial_lat, self.initial_lon, self.altitude,
            ScenarioConfig(**values),
        )

    def test_reports_weight_concentration_before_resampling(self):
        scenario = self.scenario(attack="jamming", attack_start_s=0, duration_s=3)
        navigator = self.navigator(min_ess_fraction=.95, measurement_sigma_nt=1)
        sample, _ = scenario.sample(0)
        estimate = navigator.update(sample)
        self.assertTrue(estimate.particles_resampled)
        self.assertIsNotNone(estimate.pre_resampling_effective_sample_size)
        self.assertLess(estimate.pre_resampling_effective_sample_size, .95 * navigator.config.particle_count)
        self.assertEqual(estimate.effective_sample_size, navigator.config.particle_count)
        self.assertEqual(estimate.to_dict()['particles_resampled'], True)

    def test_missing_map_coverage_has_no_pre_resampling_ess(self):
        lat = np.linspace(self.initial_lat + .1, self.initial_lat + .2, 5)
        lon = np.linspace(self.initial_lon + .1, self.initial_lon + .2, 5)
        amap = AnomalyMap(lat, lon, np.zeros((5, 5)))
        navigator = RealtimeNavigator(amap, self.initial_lat, self.initial_lon)
        sample, _ = self.scenario(attack="jamming", attack_start_s=0, duration_s=3).sample(0)
        estimate = navigator.update(sample)
        self.assertIsNone(estimate.pre_resampling_effective_sample_size)
        self.assertFalse(estimate.particles_resampled)
        self.assertFalse(estimate.magnetic_available)
        self.assertEqual(estimate.map_coverage, 0)

    def test_stale_gnss_never_selected_when_magnetic_unavailable(self):
        scenario = self.scenario(attack="none", duration_s=3)
        nav = self.navigator()
        sample, _ = scenario.sample(0)
        stale = replace(sample, gnss=replace(sample.gnss, age_s=nav.config.gnss_max_age_s + 1))
        result = nav.update(stale)  # warm-up means MagNav is unavailable
        self.assertFalse(result.magnetic_available)
        self.assertEqual(result.source, "INS")
        self.assertEqual(result.integrity['status'], 'UNAVAILABLE')
        self.assertIsNone(result.gnss_ins_separation_m)

    def test_gnss_ins_separation_visible_without_magnetic_reference(self):
        sample, _ = self.scenario(attack="none", duration_s=3).sample(0)
        result = self.navigator().update(sample)
        self.assertFalse(result.magnetic_available)
        self.assertEqual(result.integrity['status'], 'NOT_EVALUATED')
        self.assertEqual(result.source, 'GNSS')
        self.assertEqual(result.quality, 'CAUTION')
        self.assertIn('not cross-checked', result.uncertainty_basis)
        self.assertAlmostEqual(result.gnss_ins_separation_m, 2.24, delta=.05)
        self.assertEqual(result.to_dict()['gnss_ins_separation_m'], result.gnss_ins_separation_m)

    def test_gnss_ins_advisory_active_without_magnetic_fix(self):
        sample, _ = self.scenario(attack="none", duration_s=3).sample(0)
        bad_fix = replace(sample.gnss, lat_deg=sample.gnss.lat_deg + 500 / 111195)
        estimate = self.navigator().update(replace(sample, gnss=bad_fix, timestamp_s=1000000))
        self.assertFalse(estimate.magnetic_available)
        self.assertEqual(estimate.integrity['status'], 'NOT_EVALUATED')
        self.assertTrue(estimate.gnss_ins_advisory_conflict)
        self.assertEqual(estimate.gnss_ins_advisory_limit_m, 150.0)
        self.assertEqual(estimate.status, 'DEGRADED')
        self.assertEqual(estimate.quality, 'CAUTION')
        self.assertIn('source disagreement', estimate.uncertainty_basis)
        self.assertEqual(estimate.source, 'GNSS')  # warns, does not diagnose or switch
        self.assertTrue(any('source of error unknown' in r for r in estimate.reasons))

    def test_gnss_ins_advisory_handles_absent_and_stale_data(self):
        sample, _ = self.scenario(attack="none", duration_s=3).sample(0)
        for fix in (None, replace(sample.gnss, age_s=3)):
            estimate = self.navigator().update(replace(sample, gnss=fix))
            self.assertIsNone(estimate.gnss_ins_advisory_conflict)
            self.assertIsNone(estimate.gnss_ins_advisory_limit_m)
            self.assertIsNone(estimate.gnss_ins_separation_m)

    def test_advisory_time_origin_and_reset(self):
        sample, _ = self.scenario(attack="none", duration_s=3).sample(0)
        nav = self.navigator()
        first = nav.update(replace(sample, timestamp_s=5000))
        second = nav.update(replace(sample, timestamp_s=5002))
        self.assertEqual(first.gnss_ins_advisory_limit_m, 150.0)
        self.assertEqual(second.gnss_ins_advisory_limit_m, 151.0)
        nav.reset()
        self.assertEqual(nav.update(replace(sample, timestamp_s=7000)).gnss_ins_advisory_limit_m, 150.0)

    def test_config_rejects_nonfinite_values_and_invalid_shapes(self):
        for spec in fields(RealtimeConfig):
            for value in (float('nan'), float('inf'), float('-inf')):
                with self.subTest(field=spec.name, value=value), self.assertRaises(ValueError):
                    RealtimeConfig(**{spec.name: value})
        for kwargs in ({'robust_degrees_of_freedom': 0}, {'robust_degrees_of_freedom': -1},
                       {'cusum_slack': -1}, {'seed': -1}, {'particle_count': 32.5},
                       {'warmup_samples': 1.5}, {'seed': True}, {'measurement_sigma_nt': '5'}):
            with self.subTest(config=kwargs), self.assertRaises(ValueError):
                RealtimeConfig(**kwargs)
        self.assertEqual(RealtimeConfig(cusum_slack=0).cusum_slack, 0)

    def test_invalid_advisory_parameters_are_rejected(self):
        for kwargs in ({'gnss_ins_advisory_base_m': 0}, {'gnss_ins_advisory_base_m': float('nan')},
                       {'gnss_ins_advisory_growth_mps': -1}, {'gnss_ins_advisory_growth_mps': float('inf')}):
            with self.assertRaises(ValueError): RealtimeConfig(**kwargs)

    def test_gnss_unavailability_does_not_clear_existing_alarm(self):
        nav = self.navigator()
        sample, _ = self.scenario(attack="none", duration_s=3).sample(0)
        nav.monitor.state.alarm = True
        nav.monitor.state.status = 'REJECTED_SUSPECT'
        result = nav.update(replace(sample, gnss=replace(sample.gnss, age_s=3)))
        self.assertEqual(result.source, 'INS')
        self.assertEqual(result.integrity['status'], 'UNAVAILABLE')
        self.assertTrue(result.integrity['alarm'])
        self.assertTrue(nav.monitor.state.alarm)
        later = nav.update(replace(sample, timestamp_s=1))
        self.assertEqual(later.source, 'INS')
        self.assertTrue(later.integrity['alarm'])
        self.assertEqual(later.integrity['status'], 'REJECTED_SUSPECT')

    def test_no_gnss_denial_claim_without_ins_provenance(self):
        sample, _ = self.scenario(attack="none", duration_s=3).sample(0)
        nav = self.navigator()
        first = nav.update(sample)
        self.assertIsNone(first.gps_denied_after_initial_fix)
        self.assertFalse(first.explicit_gnss_received_after_initial_update)
        second = nav.update(replace(sample, timestamp_s=1, gnss=None))
        self.assertIsNone(second.gps_denied_after_initial_fix)
        self.assertFalse(second.explicit_gnss_received_after_initial_update)
        third = nav.update(replace(sample, timestamp_s=2, gnss=replace(sample.gnss, age_s=3)))
        self.assertTrue(third.explicit_gnss_received_after_initial_update)
        self.assertIsNone(third.gps_denied_after_initial_fix)
        nav.reset()
        self.assertFalse(nav.update(replace(sample, timestamp_s=10)).explicit_gnss_received_after_initial_update)

    def test_ins_uncertainty_uses_elapsed_time_not_timestamp_origin(self):
        sample, _ = self.scenario(attack="none", duration_s=3).sample(0)
        nav_a, nav_b = self.navigator(), self.navigator()
        for t in (0, 1, 2):
            a = nav_a.update(replace(sample, timestamp_s=t, gnss=None))
            b = nav_b.update(replace(sample, timestamp_s=1_000_000 + t, gnss=None))
            self.assertEqual(a.source, 'INS')
            self.assertEqual(a.horizontal_uncertainty_m, b.horizontal_uncertainty_m)
        self.assertEqual(a.horizontal_uncertainty_m, 36.0)

    def test_navigator_boundary_does_not_accept_truth(self):
        parameters = inspect.signature(RealtimeNavigator.update).parameters
        self.assertEqual(list(parameters), ["self", "sample"])
        self.assertNotIn("truth", inspect.signature(RealtimeNavigator).parameters)

    def test_jamming_switches_to_magnetic_without_future_samples(self):
        scenario = self.scenario(attack="jamming", attack_start_s=20.0)
        navigator = self.navigator()
        outputs = []
        started = time.perf_counter()
        for index in range(scenario.count):
            sample, truth = scenario.sample(index)
            estimate = navigator.update(sample)
            # Every call is scored immediately: no complete-track information is
            # available to the estimator and no future observation is preloaded.
            outputs.append((estimate, sample, truth))
        elapsed = time.perf_counter() - started
        post_jam = [row for row in outputs if row[0].timestamp_s >= 20]
        self.assertTrue(any(row[0].source == "MAGNETIC" for row in post_jam))
        self.assertTrue(all(row[0].source != "GNSS" for row in post_jam))
        estimate, sample, truth = outputs[-1]
        estimate_error = horizontal_error_m(
            estimate.latitude_deg, estimate.longitude_deg,
            truth["latitude_deg"], truth["longitude_deg"],
        )
        ins_error = horizontal_error_m(
            sample.ins_lat_deg, sample.ins_lon_deg,
            truth["latitude_deg"], truth["longitude_deg"],
        )
        self.assertLess(estimate_error, ins_error)
        self.assertTrue(estimate.real_time)
        self.assertFalse(estimate.operational_use)
        self.assertLess(elapsed / scenario.count, 0.10, "target <100 ms per 1 Hz sample")

    def test_static_spoof_is_rejected_without_claiming_proven_spoof(self):
        scenario = self.scenario(attack="static", attack_start_s=20.0, duration_s=240.0)
        navigator = self.navigator()
        rejected_at = None
        for index in range(scenario.count):
            sample, _ = scenario.sample(index)
            estimate = navigator.update(sample)
            if rejected_at is None and estimate.integrity["status"] == "REJECTED_SUSPECT":
                rejected_at = estimate.timestamp_s
            if rejected_at is not None:
                self.assertNotEqual(estimate.source, "GNSS")
        self.assertIsNotNone(rejected_at)
        self.assertLessEqual(rejected_at, 25.0)
        self.assertEqual(estimate.integrity["status"], "REJECTED_SUSPECT")
        self.assertEqual(estimate.source, "MAGNETIC")
        self.assertIn("not proven faulty", estimate.integrity["reason"])

    def test_honest_gnss_is_not_rejected_in_nominal_case(self):
        scenario = self.scenario(attack="none")
        navigator = self.navigator()
        for index in range(scenario.count):
            sample, _ = scenario.sample(index)
            estimate = navigator.update(sample)
            self.assertNotEqual(estimate.integrity["status"], "REJECTED_SUSPECT")

    def test_stale_gnss_is_never_used_as_the_output_source(self):
        scenario = self.scenario(attack="none", duration_s=20.0)
        navigator = self.navigator()
        for index in range(scenario.count):
            sample, _ = scenario.sample(index)
            if index == 12:
                sample = NavigationInput(
                    timestamp_s=sample.timestamp_s,
                    ins_lat_deg=sample.ins_lat_deg, ins_lon_deg=sample.ins_lon_deg,
                    altitude_m=sample.altitude_m,
                    velocity_north_mps=sample.velocity_north_mps,
                    velocity_east_mps=sample.velocity_east_mps,
                    raw_total_nt=sample.raw_total_nt, diurnal_nt=sample.diurnal_nt,
                    gnss=GnssFix(sample.ins_lat_deg, sample.ins_lon_deg, age_s=10.0),
                )
            estimate = navigator.update(sample)
            if index == 12:
                self.assertNotEqual(estimate.source, "GNSS")
                self.assertEqual(estimate.integrity["status"], "UNAVAILABLE")

    def test_flat_map_falls_back_instead_of_fabricating_a_fix(self):
        flat = AnomalyMap(
            np.linspace(self.initial_lat - 0.1, self.initial_lat + 0.1, 21),
            np.linspace(self.initial_lon - 0.1, self.initial_lon + 0.1, 21),
            np.ones((21, 21)),
        )
        scenario = SyntheticScenario(
            flat, self.initial_lat, self.initial_lon, self.altitude,
            ScenarioConfig(duration_s=20.0, attack="jamming", attack_start_s=0.0),
        )
        navigator = RealtimeNavigator(flat, self.initial_lat, self.initial_lon, "flat")
        for index in range(scenario.count):
            sample, _ = scenario.sample(index)
            estimate = navigator.update(sample)
        self.assertFalse(estimate.magnetic_available)
        self.assertIn("INS", estimate.source)
        self.assertTrue(any("lacks position information" in r for r in estimate.reasons))

    def test_partial_map_coverage_uses_fraction_of_particles(self):
        # The fix lies on the western edge; the initial cloud straddles it.
        lat = np.linspace(self.initial_lat - .05, self.initial_lat + .05, 21)
        lon = np.linspace(self.initial_lon, self.initial_lon + .05, 21)
        grid = np.tile(np.linspace(0, 100, 21), (21, 1))
        amap = AnomalyMap(lat, lon, grid)
        navigator = RealtimeNavigator(amap, self.initial_lat, self.initial_lon,
                                      config=RealtimeConfig(warmup_samples=1))
        sample = NavigationInput(0, self.initial_lat, self.initial_lon, self.altitude,
                                 0, 0, 50000, gnss=None)
        estimate = navigator.update(sample)
        self.assertGreater(estimate.map_coverage, 0.25)
        self.assertLess(estimate.map_coverage, 0.65)
        self.assertFalse(estimate.magnetic_available)
        self.assertIn("Insufficient magnetic map coverage", estimate.reasons)

    def test_magnetic_disagreement_withholds_then_latches_until_reset(self):
        scenario = self.scenario(attack="jamming", attack_start_s=0, duration_s=90)
        navigator = self.navigator()
        pending_seen = latched_seen = False
        for index in range(scenario.count):
            sample, _ = scenario.sample(index)
            if index >= 40:
                sample = replace(sample, raw_total_nt=sample.raw_total_nt + 100)
            estimate = navigator.update(sample)
            if estimate.magnetic_disagreement_pending:
                pending_seen = True
                self.assertFalse(estimate.magnetic_available)
                self.assertEqual(estimate.status, "DEGRADED")
                self.assertEqual(estimate.source, "INS")
            if estimate.magnetic_disagreement_alarm:
                latched_seen = True
                self.assertFalse(estimate.magnetic_available)
                self.assertIn("source of error unknown", " ".join(estimate.reasons))
            if latched_seen:
                self.assertTrue(estimate.magnetic_disagreement_alarm)
        self.assertTrue(pending_seen)
        self.assertTrue(latched_seen)
        navigator.reset()
        first, _ = self.scenario(attack="jamming", attack_start_s=0, duration_s=1).sample(0)
        self.assertFalse(navigator.update(first).magnetic_disagreement_alarm)

    def test_invalid_and_out_of_order_telemetry_is_rejected(self):
        scenario = self.scenario(duration_s=2.0)
        navigator = self.navigator()
        sample, _ = scenario.sample(0)
        navigator.update(sample)
        with self.assertRaisesRegex(ValueError, "finite"):
            NavigationInput(
                timestamp_s=sample.timestamp_s, ins_lat_deg=sample.ins_lat_deg,
                ins_lon_deg=sample.ins_lon_deg, altitude_m=sample.altitude_m,
                velocity_north_mps=0.0, velocity_east_mps=0.0,
                raw_total_nt=float("nan"),
            )
        future = NavigationInput(
            timestamp_s=sample.timestamp_s + 20.0, ins_lat_deg=sample.ins_lat_deg,
            ins_lon_deg=sample.ins_lon_deg, altitude_m=sample.altitude_m,
            velocity_north_mps=0.0, velocity_east_mps=0.0, raw_total_nt=50_000.0,
        )
        with self.assertRaisesRegex(ValueError, "gap"):
            navigator.update(future)

    def test_reset_restores_deterministic_behavior(self):
        scenario = self.scenario(duration_s=12.0)
        navigator = self.navigator()
        first = []
        for index in range(scenario.count):
            sample, _ = scenario.sample(index)
            first.append(navigator.update(sample).to_dict())
        navigator.reset()
        scenario = self.scenario(duration_s=12.0)
        second = []
        for index in range(scenario.count):
            sample, _ = scenario.sample(index)
            second.append(navigator.update(sample).to_dict())
        self.assertEqual(first, second)


if __name__ == "__main__":
    unittest.main()
