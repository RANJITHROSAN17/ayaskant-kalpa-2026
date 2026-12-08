"""Tests for the reference-track-free MagNav/IGRF estimator boundary."""
import inspect
import unittest
from datetime import datetime
from unittest.mock import patch

import numpy as np
import ppigrf

import run_full_test_suite as suite
from src.magnav import core_field_total


class GPSDeniedPipelineTests(unittest.TestCase):
    def test_core_field_wrapper_uses_ppigrf_longitude_latitude_order(self):
        lat = np.array([45.0, 45.1])
        lon = np.array([-75.0, -74.9])
        alt_m = np.array([300.0, 320.0])
        date = datetime(2020, 7, 2, 0)
        be, bn, bu = ppigrf.igrf(lon, lat, alt_m / 1000.0, date)
        expected = np.sqrt(be ** 2 + bn ** 2 + bu ** 2)
        actual = core_field_total(lat, lon, alt_m, 2020.5)
        np.testing.assert_allclose(np.ravel(actual), np.ravel(expected), rtol=1e-8)
        self.assertTrue(np.all(np.isfinite(actual)))

    def setUp(self):
        self.n = 5
        self.hz = np.array([0, 2, 4])
        self.ins_lat = np.array([45.0000, 45.0005, 45.0010, 45.0015, 45.0020])
        self.ins_lon = np.array([-75.0000, -74.9995, -74.9990, -74.9985, -74.9980])
        self.alt = np.full(self.n, 300.0)
        self.raw = np.full(self.n, 50_100.0)
        self.diurnal = np.zeros(self.n)

    def test_real_ppigrf_accepts_estimated_track_arrays(self):
        from datetime import datetime

        def identity_nav(anomaly, lat0, lon0, ins_lat, ins_lon, amap, hz, dt):
            return np.asarray(ins_lat)[hz].copy(), np.asarray(ins_lon)[hz].copy(), "identity"

        with patch.object(suite, "nav_eval_portfolio", side_effect=identity_nav):
            lat, lon, _, anomaly, diag = suite.gps_denied_mag_nav(
                self.raw, self.diurnal, self.alt, self.ins_lat, self.ins_lon,
                float(self.ins_lat[0]), float(self.ins_lon[0]), object(), self.hz,
                datetime(2020, 7, 2), max_core_iterations=2)
        self.assertEqual(len(anomaly), self.n)
        self.assertTrue(np.all(np.isfinite(anomaly)))
        self.assertTrue(diag["core_iteration_converged"])
        np.testing.assert_allclose(lat, self.ins_lat[self.hz])
        np.testing.assert_allclose(lon, self.ins_lon[self.hz])

    def test_flat_map_fails_closed_instead_of_returning_arbitrary_fix(self):
        lat_axis = np.linspace(44.9, 45.1, 31)
        lon_axis = np.linspace(-75.1, -74.9, 31)
        flat = suite.MapGrid(lat_axis, lon_axis, np.ones((31, 31)))
        n = 180
        lat = np.full(n, 45.0)
        lon = np.full(n, -75.0)
        signal = np.sin(np.arange(n) / 7.0)
        with self.assertRaisesRegex(ValueError, "no valid in-map magnetic candidates"):
            suite.nav_eval_portfolio(
                signal, 45.0, -75.0, lat, lon, flat,
                np.arange(n), 1.0,
            )

    def test_map_sampling_never_extrapolates_outside_coverage(self):
        grid = suite.MapGrid(
            np.array([0.0, 1.0]), np.array([0.0, 1.0]), np.ones((2, 2))
        )
        # Candidate 0 stays on-map; candidate 1 is far north of the map.
        sampled = grid.rows(
            np.array([0.0, 250_000.0]), np.array([0.0, 0.0]),
            np.array([0.0, 0.0]), np.array([0.0, 0.0]), 0.0, 0.0,
        )
        self.assertTrue(np.isfinite(sampled[0]).all())
        self.assertTrue(np.isnan(sampled[1]).all())

    def test_reference_track_is_not_an_estimator_argument(self):
        params = inspect.signature(suite.gps_denied_mag_nav).parameters
        self.assertFalse(any("truth" in name or "reference" in name for name in params))
        nav_params = inspect.signature(suite.nav_eval).parameters
        self.assertNotIn("lat_s", nav_params)
        self.assertNotIn("lon_s", nav_params)

    def test_core_field_is_recomputed_at_estimated_track(self):
        target_lat = np.array([45.0008, 45.0018, 45.0028])
        target_lon = np.array([-74.9990, -74.9980, -74.9970])
        igrf_positions = []
        nav_calls = []

        def fake_igrf(lon, lat, alt_km, date):
            # Model ppigrf's public (longitude, latitude, altitude, date) argument order.
            lat = np.asarray(lat, dtype=float).copy()
            lon = np.asarray(lon, dtype=float).copy()
            igrf_positions.append((lat, lon))
            # Position-varying core field makes the iteration observable in the test.
            be = np.zeros_like(lat)
            bn = 1000.0 + 10.0 * lat
            bu = np.full_like(lat, 50_000.0)
            return be, bn, bu

        def fake_nav(anomaly, lat0, lon0, ins_lat, ins_lon, amap, hz, dt):
            nav_calls.append((lat0, lon0, np.asarray(anomaly).copy()))
            return target_lat.copy(), target_lon.copy(), "test-estimator"

        with patch.object(suite.ppigrf, "igrf", side_effect=fake_igrf), \
             patch.object(suite, "nav_eval_portfolio", side_effect=fake_nav):
            lat, lon, method, anomaly, diag = suite.gps_denied_mag_nav(
                self.raw, self.diurnal, self.alt, self.ins_lat, self.ins_lon,
                float(self.ins_lat[0]), float(self.ins_lon[0]), object(), self.hz,
                "test-date", max_core_iterations=3, convergence_m=25.0)

        self.assertGreaterEqual(len(igrf_positions), 2)
        np.testing.assert_allclose(igrf_positions[0][0], self.ins_lat[self.hz])
        np.testing.assert_allclose(igrf_positions[1][0], target_lat)
        np.testing.assert_allclose(igrf_positions[1][1], target_lon)
        np.testing.assert_allclose(lat, target_lat)
        np.testing.assert_allclose(lon, target_lon)
        self.assertEqual(method, "test-estimator")
        self.assertTrue(diag["core_iteration_converged"])
        self.assertLessEqual(diag["core_position_update_max_m"], 25.0)
        self.assertEqual(len(nav_calls), 2)

    def test_nonconvergence_is_reported_and_shape_mismatch_fails(self):
        count = {"n": 0}
        path_a = (self.ins_lat[self.hz] + 0.001, self.ins_lon[self.hz])
        path_b = (self.ins_lat[self.hz] + 0.002, self.ins_lon[self.hz])

        def fake_igrf(lon, lat, alt_km, date):
            lat = np.asarray(lat, dtype=float)
            return np.zeros_like(lat), np.zeros_like(lat), np.full_like(lat, 50_000.0)

        def alternating_nav(*args):
            count["n"] += 1
            path = path_a if count["n"] % 2 else path_b
            return np.asarray(path[0]).copy(), np.asarray(path[1]).copy(), "alternating"

        with patch.object(suite.ppigrf, "igrf", side_effect=fake_igrf), \
             patch.object(suite, "nav_eval_portfolio", side_effect=alternating_nav):
            *_, diag = suite.gps_denied_mag_nav(
                self.raw, self.diurnal, self.alt, self.ins_lat, self.ins_lon,
                float(self.ins_lat[0]), float(self.ins_lon[0]), object(), self.hz,
                "test-date", max_core_iterations=2, convergence_m=25.0)
        self.assertFalse(diag["core_iteration_converged"])
        self.assertGreater(diag["core_position_update_max_m"], 25.0)

        with self.assertRaises(ValueError):
            suite.gps_denied_mag_nav(
                self.raw[:-1], self.diurnal, self.alt, self.ins_lat, self.ins_lon,
                float(self.ins_lat[0]), float(self.ins_lon[0]), object(), self.hz,
                "test-date")


if __name__ == "__main__":
    unittest.main()
