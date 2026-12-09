"""Integration regression checks for an undeployed synthetic candidate."""
from pathlib import Path
import unittest
from evaluate_magnetic_crosscheck import run_case
from src.datalib import load_map
from src.magnav import AnomalyMap

class MagneticCrosscheckTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        grid, lat, lon, cls.alt = load_map(Path(__file__).resolve().parents[1]/'data', 'Perth_800')
        cls.map = AnomalyMap(lat, lon, grid)
        cls.lat = float((lat[0]+lat[-1])/2)
        cls.lon = float((lon[0]+lon[-1])/2)

    def test_shared_error_is_not_identified(self):
        row = run_case('shared_drift', 701, self.map, self.lat, self.lon, self.alt)
        self.assertGreater(row['gnss_error_over_200m_samples'], 0)
        self.assertEqual(row['gnss_error_over_200m_flagged'], 0)

    def test_magnetic_fault_can_cause_warning_with_correct_gnss(self):
        row = run_case('magnetic_bias', 701, self.map, self.lat, self.lon, self.alt)
        self.assertEqual(row['gnss_error_over_200m_samples'], 0)
        self.assertGreater(row['flagged_samples'], 0)

if __name__ == '__main__': unittest.main()
