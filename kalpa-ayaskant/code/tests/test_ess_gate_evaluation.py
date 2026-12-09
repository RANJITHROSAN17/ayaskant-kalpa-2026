"""Checks for the research-only paired ESS comparison."""
import unittest
from pathlib import Path
from evaluate_ess_gates import PreEssGate, PreEssGate05, Pre15Guard, run_case
from src.datalib import load_map
from src.magnav import AnomalyMap
from src.realtime import RealtimeConfig, RealtimeNavigator


class EssComparisonTests(unittest.TestCase):
    def test_gate_boundaries_and_missing_weights(self):
        for cls, fraction in [(PreEssGate, .15), (PreEssGate05, .05)]:
            nav = object.__new__(cls)
            nav.config = RealtimeConfig()
            cutoff = nav.config.particle_count * fraction
            self.assertTrue(nav._ess_gate_rejects(512, None))
            self.assertTrue(nav._ess_gate_rejects(512, cutoff - .001))
            self.assertFalse(nav._ess_gate_rejects(512, cutoff))
        nav = object.__new__(RealtimeNavigator)
        nav.config = RealtimeConfig()
        self.assertFalse(nav._ess_gate_rejects(512, 1))  # legacy, post-resampling

    def test_guard_variant_never_uses_otherwise_unusable_candidate(self):
        nav = object.__new__(Pre15Guard)
        ess = 'Magnetic hypotheses are too dispersed'
        self.assertTrue(nav._disagreement_candidate_usable(False, [ess]))
        self.assertFalse(nav._disagreement_candidate_usable(False, []))
        for reason in ('Insufficient magnetic map coverage',
                       'Magnetic terrain lacks position information',
                       'Magnetic filter warm-up; INS position shown',
                       'Magnetic position uncertainty exceeds advisory limit',
                       'Telemetry gap exceeded magnetic update limit',
                       'No magnetic map coverage around the predicted track', 'Unknown future reason'):
            self.assertFalse(nav._disagreement_candidate_usable(False, [ess, reason]))

    def test_guard_recovers_latch_for_high_noise_regression(self):
        grid, lat, lon, alt = load_map(Path(__file__).resolve().parents[1] / 'data', 'Perth_800')
        amap = AnomalyMap(lat, lon, grid)
        case = run_case('high_noise', 102, amap, float((lat[0]+lat[-1])/2),
                        float((lon[0]+lon[-1])/2), alt, 120)['gates']
        self.assertEqual(case['pre_15']['magnetic_disagreement_latched_after_60'], 0)
        self.assertEqual(case['pre_15_guard']['magnetic_disagreement_latched_after_60'], 60)
        self.assertEqual(case['pre_15_guard']['sources'], {'INS': 60})
        self.assertLess(case['pre_15_guard']['p95_m'], case['pre_15']['p95_m'])

    def test_paired_case_is_reproducible(self):
        grid, lat, lon, alt = load_map(Path(__file__).resolve().parents[1] / 'data', 'Perth_800')
        amap = AnomalyMap(lat, lon, grid)
        args = ('baseline', 101, amap, float((lat[0]+lat[-1])/2), float((lon[0]+lon[-1])/2), alt, 90)
        result = run_case(*args)
        self.assertEqual(result, run_case(*args))
        self.assertEqual(set(result['gates']), {'legacy_post_15', 'pre_15', 'pre_05', 'pre_15_guard'})
        self.assertTrue(all(sum(v['sources'].values()) == 30 for v in result['gates'].values()))

if __name__ == '__main__': unittest.main()
