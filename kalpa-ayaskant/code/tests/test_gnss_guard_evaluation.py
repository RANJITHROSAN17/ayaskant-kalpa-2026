"""Research guard behavior and failure modes; not operational integrity tests."""
import math
import unittest
import numpy as np
from evaluate_gnss_guard import GnssInsGuard
from src.config import EARTH_RADIUS_M
from src.realtime import GnssFix, NavigationInput, RealtimeConfig


def sample(ins_offset_m=0, gnss_offset_m=0, age=0):
    return NavigationInput(timestamp_s=60, ins_lat_deg=45+math.degrees(ins_offset_m/EARTH_RADIUS_M),
                           ins_lon_deg=-75, altitude_m=800, velocity_north_mps=50,
                           velocity_east_mps=0, raw_total_nt=50000,
                           gnss=GnssFix(45+math.degrees(gnss_offset_m/EARTH_RADIUS_M), -75, age_s=age))


class GnssInsGuardTests(unittest.TestCase):
    def setUp(self):
        self.guard=GnssInsGuard(RealtimeConfig())
        self.mag=(45.,-75.)
        self.covariance=np.eye(2)*1_000_000

    def test_large_gnss_ins_disagreement_is_latched(self):
        state=self.guard.update(sample(gnss_offset_m=500),self.mag,self.covariance)
        self.assertEqual(state['status'], 'REJECTED_SUSPECT')
        self.assertTrue(state['alarm'])
        self.assertIn('source not proven faulty',state['reason'])

    def test_good_gnss_can_be_rejected_when_ins_is_wrong(self):
        state=self.guard.update(sample(ins_offset_m=500),self.mag,self.covariance)
        self.assertTrue(state['alarm'])
        self.assertEqual(state['status'], 'REJECTED_SUSPECT')

    def test_stale_gnss_does_not_trigger_new_guard_alarm(self):
        state=self.guard.update(sample(gnss_offset_m=500,age=3),self.mag,self.covariance)
        self.assertEqual(state['status'], 'UNAVAILABLE')
        self.assertFalse(state['alarm'])

if __name__=='__main__': unittest.main()
