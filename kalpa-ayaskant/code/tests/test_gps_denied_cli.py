"""End-to-end smoke test with a deterministic synthetic flight (not flight evidence)."""
from __future__ import annotations

import json
import tempfile
import unittest
from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd
import ppigrf

from run_gps_denied import estimate_csv
from run_full_test_suite import MapGrid
from src.config import EARTH_RADIUS_M
from src.datalib import load_map


class GPSDeniedCliSyntheticTests(unittest.TestCase):
    def test_cli_pipeline_runs_without_truth_and_falls_back_when_ambiguous(self):
        data_dir = Path(__file__).resolve().parents[1] / "data"
        grid, map_lat, map_lon, map_alt = load_map(data_dir, "Perth_800")
        map_grid = MapGrid(map_lat, map_lon, grid)
        n = 180
        t = np.arange(n, dtype=float)
        initial_lat = float(map_lat[len(map_lat) // 2])
        initial_lon = float(map_lon[len(map_lon) // 2])
        radius = EARTH_RADIUS_M

        # Hidden ground-truth path for test scoring only. It is not written to the
        # input CSV and is not passed to the estimator.
        truth_lat = initial_lat + np.degrees((22 * t + 180 * np.sin(t / 28)) / radius)
        truth_lon = initial_lon + np.degrees(
            (28 * t + 220 * np.sin(t / 37)) /
            (radius * np.cos(np.radians(initial_lat)))
        )
        # A small pre-alignment offset is intentionally included; the initial fix
        # should translate the INS track without changing its relative motion.
        ins_lat = truth_lat + np.degrees((0.8 * t + 2.0) / radius)
        ins_lon = truth_lon + np.degrees(
            (-0.5 * t - 1.0) / (radius * np.cos(np.radians(initial_lat)))
        )
        magnetic_anomaly = np.array([
            map_grid.point(lat, lon) for lat, lon in zip(truth_lat, truth_lon)
        ])
        self.assertTrue(np.isfinite(magnetic_anomaly).all())
        date = datetime(2020, 7, 2)
        be, bn, bu = ppigrf.igrf(
            truth_lon, truth_lat, np.full(n, map_alt / 1000.0), date
        )
        core_total = np.sqrt(be ** 2 + bn ** 2 + bu ** 2).reshape(-1)
        diurnal = np.linspace(-2.0, 2.0, n)
        raw_total = magnetic_anomaly + core_total + diurnal

        with tempfile.TemporaryDirectory() as temp:
            input_path = Path(temp) / "synthetic_input.csv"
            output_path = Path(temp) / "estimated_track.csv"
            pd.DataFrame({
                "raw_total_nT": raw_total,
                "diurnal_nT": diurnal,
                "altitude_m": np.full(n, map_alt),
                "ins_lat_deg": ins_lat,
                "ins_lon_deg": ins_lon,
            }).to_csv(input_path, index=False)
            report = estimate_csv(
                input_path, output_path, "Perth_800", initial_lat, initial_lon,
                date, data_dir, max_core_iterations=3, convergence_m=25.0,
            )
            estimate = pd.read_csv(output_path)
            sidecar = json.loads(
                output_path.with_suffix(".csv.diagnostics.json").read_text()
            )

        self.assertEqual(len(estimate), n)
        self.assertIn("estimated_lat_deg", estimate)
        self.assertIn("estimated_lon_deg", estimate)
        self.assertTrue(report["core_iteration_converged"])
        self.assertGreater(report["input_first_ins_fix_offset_m"], 2.0)
        self.assertLess(report["input_first_ins_fix_offset_m"], 2.5)
        # Preserve the declared fix exactly at the first estimated sample.
        self.assertAlmostEqual(estimate["estimated_lat_deg"].iloc[0], initial_lat, places=10)
        self.assertAlmostEqual(estimate["estimated_lon_deg"].iloc[0], initial_lon, places=10)
        warmup = report["magnetic_aiding_warmup_samples"]
        if warmup:
            np.testing.assert_allclose(
                estimate["estimated_lat_deg"].iloc[:warmup],
                estimate["ins_lat_deg"].iloc[:warmup], atol=1e-10,
            )
            np.testing.assert_allclose(
                estimate["estimated_lon_deg"].iloc[:warmup],
                estimate["ins_lon_deg"].iloc[:warmup], atol=1e-10,
            )
        self.assertTrue(sidecar["gps_denied_after_initial_fix"])
        self.assertFalse(sidecar["cold_start_supported"])
        self.assertFalse(sidecar["real_flight_validation"])

        def error_m(lat, lon):
            north = np.radians(lat - truth_lat) * radius
            east = np.radians(lon - truth_lon) * radius * np.cos(np.radians(initial_lat))
            return np.hypot(north, east)

        aligned_ins_end_error = error_m(
            estimate["ins_lat_deg"].to_numpy(), estimate["ins_lon_deg"].to_numpy()
        )[-1]
        estimate_end_error = error_m(
            estimate["estimated_lat_deg"].to_numpy(),
            estimate["estimated_lon_deg"].to_numpy(),
        )[-1]
        # Software-only behavior check: apply aiding when candidate tracks agree;
        # otherwise the provisional ambiguity guard must return the INS baseline.
        # This is not a measured aircraft-performance claim.
        if sidecar["magnetic_aiding_fallback_to_ins"]:
            self.assertEqual(sidecar["navigation_mode"], "ins_only_ambiguity_fallback")
            self.assertAlmostEqual(estimate_end_error, aligned_ins_end_error, delta=0.05)
        else:
            self.assertLess(estimate_end_error, aligned_ins_end_error)


if __name__ == "__main__":
    unittest.main()
