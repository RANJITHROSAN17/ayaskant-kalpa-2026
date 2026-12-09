"""Synthetic integration controls: reference, correlated failure and dropout."""
from pathlib import Path
import unittest
from evaluate_auxiliary_reference import run_case
from src.datalib import load_map
from src.magnav import AnomalyMap

class AuxiliaryEvaluationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        grid,lat,lon,cls.alt=load_map(Path(__file__).resolve().parents[1]/'data','Perth_800')
        cls.amap=AnomalyMap(lat,lon,grid)
        cls.lat=float((lat[0]+lat[-1])/2);cls.lon=float((lon[0]+lon[-1])/2)

    def test_independent_reference_flags_shared_error(self):
        row=run_case('shared_drift',801,self.amap,self.lat,self.lon,self.alt)
        self.assertGreater(row['gnss_over_200_m'],0)
        self.assertEqual(row['gnss_over_200_m_warned'],row['gnss_over_200_m'])
        self.assertGreater(row['navigator_output_p95_m'],200) # warning does not correct output

    def test_correlated_reference_misses_same_error(self):
        row=run_case('shared_correlated',801,self.amap,self.lat,self.lon,self.alt)
        self.assertGreater(row['gnss_over_200_m'],0)
        self.assertEqual(row['gnss_over_200_m_warned'],0)
        self.assertEqual(row['gnss_over_200_m_no_disagreement'],row['gnss_over_200_m'])

    def test_reference_dropout_is_unavailable_not_pass(self):
        row=run_case('shared_dropout',801,self.amap,self.lat,self.lon,self.alt,90)
        self.assertEqual(row['reference_unavailable'],30)
        self.assertEqual(row['warnings'],0)

if __name__=='__main__': unittest.main()
