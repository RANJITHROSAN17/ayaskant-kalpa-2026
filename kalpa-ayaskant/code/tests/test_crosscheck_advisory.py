"""Integration tests for synthetic advisory successes and common-mode failure."""
from pathlib import Path
import unittest
from evaluate_crosscheck_advisory import run_case
from src.datalib import load_map
from src.magnav import AnomalyMap

class CrosscheckAdvisoryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        grid, lat, lon, cls.alt = load_map(Path(__file__).resolve().parents[1]/'data', 'Perth_800')
        cls.map = AnomalyMap(lat, lon, grid)
        cls.lat = float((lat[0]+lat[-1])/2)
        cls.lon = float((lon[0]+lon[-1])/2)

    def test_combined_fault_warns_even_without_magnetic_aiding(self):
        result = run_case('bias_static', 601, self.map, self.lat, self.lon, self.alt, 90)
        self.assertEqual(result['post_samples'], 30)
        self.assertEqual(result['flagged_samples'], 30)
        self.assertEqual(result['flagged_when_magnetic_unavailable'], 30)
        self.assertGreater(result['output_error_max_m'], 499)

    def test_common_mode_error_can_evade_warning(self):
        result = run_case('shared_drift', 601, self.map, self.lat, self.lon, self.alt, 120)
        self.assertEqual(result['flagged_samples'], 0)
        self.assertGreater(result['gnss_error_over_200m_not_flagged'], 0)

if __name__ == '__main__': unittest.main()
