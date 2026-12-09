import unittest
from unittest.mock import patch
import numpy as np
from src.magnav import AnomalyMap
from src.realtime import RealtimeNavigator
from run_robustness_benchmark import run_case

class RobustnessBenchmarkTests(unittest.TestCase):
    def test_denied_case_never_passes_gnss_and_flat_map_degrades(self):
        lat = np.linspace(44.6, 44.9, 51)
        lon = np.linspace(-76.2, -75.8, 51)
        grid = np.add.outer(np.linspace(0, 200, 51), np.linspace(0, 100, 51))
        amap = AnomalyMap(lat, lon, grid)
        original = RealtimeNavigator.update
        self_test = self
        def assert_gnss_denied(navigator, sample):
            self_test.assertIsNone(sample.gnss)
            return original(navigator, sample)
        with patch.object(RealtimeNavigator, 'update', assert_gnss_denied):
            result = run_case('flat_map', amap, 44.75, -76, 800, duration_s=90, seed=23)
        self.assertEqual(result['degraded_fraction_after_60s'], 1)
        self.assertEqual(result['sources_after_60s'], {'INS': 30})
        self.assertEqual(result['navigator_errors_m'], result['ins_errors_m'])

    def test_short_duration_rejected(self):
        with self.assertRaisesRegex(ValueError, 'at least 90'):
            run_case('baseline', None, 0, 0, 800, duration_s=30)
