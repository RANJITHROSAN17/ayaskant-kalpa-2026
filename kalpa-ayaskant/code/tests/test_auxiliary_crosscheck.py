"""Auxiliary research check must never infer source correctness or hide missing data."""
import math
import unittest
from src.auxiliary_crosscheck import PositionObservation as P, assess, separation_m

class AuxiliaryCrosscheckTests(unittest.TestCase):
    def test_shared_divergence_detected_only_as_disagreement(self):
        ref=P(45,-75,0); bad=P(45.004,-75,0)
        result=assess(ref,bad,bad)
        self.assertEqual(result['status'],'DISAGREEMENT')
        self.assertTrue(result['gnss_conflict'])
        self.assertTrue(result['ins_conflict'])
        self.assertIn('fault source unverified',result['note'])

    def test_reference_fault_also_causes_disagreement(self):
        result=assess(P(45.004,-75,0),P(45,-75,0),P(45,-75,0))
        self.assertEqual(result['status'],'DISAGREEMENT')
        self.assertTrue(result['gnss_conflict'])
        self.assertTrue(result['ins_conflict'])

    def test_common_error_can_agree(self):
        result=assess(P(45.004,-75,0),P(45.004,-75,0),P(45.004,-75,0))
        self.assertEqual(result['status'],'NO_DISAGREEMENT')
        self.assertFalse(result['gnss_conflict'])
        self.assertFalse(result['ins_conflict'])

    def test_stale_or_missing_is_not_a_pass(self):
        for auxiliary in (None,P(45,-75,2.01)):
            result=assess(auxiliary,P(45,-75,0),P(45,-75,0))
            self.assertEqual(result['status'],'REFERENCE_UNAVAILABLE')
            self.assertIsNone(result['gnss_conflict'])
        self.assertEqual(assess(P(45,-75,0),None,None)['status'],'NOT_EVALUATED')
        self.assertEqual(assess(P(45,-75,0),None,P(45,-75,0))['status'],'PARTIAL_NO_DISAGREEMENT')
        self.assertIsNone(assess(P(45,-75,0),P(45,-75,3),P(45,-75,0))['gnss_conflict'])

    def test_boundary_and_antimeridian(self):
        ref=P(0,179.999,0); other=P(0,-179.999,0)
        self.assertLess(separation_m(ref,other),225)
        distance=separation_m(ref,other)
        self.assertFalse(assess(ref,other,None,threshold_m=distance)['gnss_conflict'])
        self.assertTrue(assess(ref,other,None,threshold_m=distance-.01)['gnss_conflict'])

    def test_input_validation(self):
        for x in ((91,0,0),(0,181,0),(0,0,-1),(math.nan,0,0)):
            with self.assertRaises(ValueError): P(*x)
        for args in ({'threshold_m':0},{'threshold_m':float('nan')},{'max_age_s':-1},{'max_age_s':float('inf')}):
            with self.assertRaises(ValueError): assess(None,None,None,**args)

if __name__=='__main__': unittest.main()
