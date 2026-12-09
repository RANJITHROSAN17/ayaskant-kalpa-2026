#!/usr/bin/env python3
"""Paired synthetic ESS gate research; not independent flight validation."""
from __future__ import annotations
import argparse
from collections import Counter
from dataclasses import replace
import json
from pathlib import Path
import numpy as np
from src.config import DATA_DIR
from src.datalib import load_map
from src.magnav import AnomalyMap
from src.realtime import RealtimeConfig, RealtimeNavigator
from src.scenario import ScenarioConfig, SyntheticScenario, horizontal_error_m


class PreEssGate(RealtimeNavigator):
    """Experiment-only: gate on raw pre-resampling ESS, without changing resampling."""
    threshold = 0.15

    def _ess_gate_rejects(self, post_ess, pre_ess):
        return pre_ess is None or pre_ess < self.threshold * self.config.particle_count


class PreEssGate05(PreEssGate):
    threshold = 0.05


class Pre15Guard(PreEssGate):
    """Research variant: allow ESS-rejected candidates to inform the guard only."""
    def _disagreement_candidate_usable(self, magnetic_available, reasons):
        # Fail closed if *any* other reason is present, including unknown future reasons.
        return magnetic_available or reasons == ['Magnetic hypotheses are too dispersed']


class AlternateRoute(SyntheticScenario):
    """Rotate the existing smooth synthetic trajectory, including its velocity."""
    def truth_local(self, index):
        n, e, vn, ve = super().truth_local(index)
        # 90-degree rotation gives a different map traversal, not an independent flight.
        return -e, n, -ve, vn


GATES = {'legacy_post_15': RealtimeNavigator, 'pre_15': PreEssGate, 'pre_05': PreEssGate05, 'pre_15_guard': Pre15Guard}
CASES = ('baseline', 'high_noise', 'magnetic_bias', 'static_spoof', 'nominal_gnss')


def run_case(case, seed, amap, lat, lon, altitude, duration):
    scenario = AlternateRoute(amap, lat, lon, altitude, ScenarioConfig(
        duration_s=duration, seed=seed, noise_sigma_nt=20 if case == 'high_noise' else 5,
        attack='static' if case == 'static_spoof' else 'none', attack_start_s=60))
    navs = {key: cls(amap, lat, lon, 'Perth_800', RealtimeConfig(seed=17, measurement_sigma_nt=5))
            for key, cls in GATES.items()}
    rows = {key: [] for key in GATES}
    for i in range(scenario.count):
        sample, truth = scenario.sample(i)
        if case not in ('static_spoof', 'nominal_gnss'):
            sample = replace(sample, gnss=None)
        if case == 'magnetic_bias' and sample.timestamp_s >= 60:
            sample = replace(sample, raw_total_nt=sample.raw_total_nt + 100)
        ins_error = horizontal_error_m(sample.ins_lat_deg, sample.ins_lon_deg,
                                       truth['latitude_deg'], truth['longitude_deg'])
        for name, nav in navs.items():
            out = nav.update(sample)
            error = horizontal_error_m(out.latitude_deg, out.longitude_deg,
                                       truth['latitude_deg'], truth['longitude_deg'])
            rows[name].append((out, error, ins_error))
    result = {}
    for name, allrows in rows.items():
        after = [r for r in allrows if r[0].timestamp_s >= 60]
        before = [r for r in allrows if r[0].timestamp_s < 60]
        errors = [r[1] for r in after]
        rejects = [r[0].timestamp_s for r in after if r[0].integrity['status'] == 'REJECTED_SUSPECT']
        result[name] = {
            'p95_m': float(np.percentile(errors, 95)), 'max_m': max(errors),
            'terminal_m': errors[-1], 'ins_p95_m': float(np.percentile([r[2] for r in after], 95)),
            'sources': dict(Counter(r[0].source for r in after)),
            'gnss_not_evaluated_after_60': sum(r[0].integrity['status'] == 'NOT_EVALUATED' for r in after),
            'gnss_rejected_before_60': sum(r[0].integrity['status'] == 'REJECTED_SUSPECT' for r in before),
            'gnss_rejected_after_60': len(rejects),
            'first_rejection_latency_s': (rejects[0] - 60 if rejects and case == 'static_spoof' else None),
            'magnetic_disagreement_latched_after_60': sum(r[0].magnetic_disagreement_alarm for r in after),
            'ess_gate_rejection_samples_after_60': sum(
                'Magnetic hypotheses are too dispersed' in r[0].reasons for r in after),
        }
    return {'case': case, 'seed': seed, 'samples': scenario.count, 'gates': result}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--seeds', type=int, nargs='+', default=[101, 102, 103])
    parser.add_argument('--duration', type=int, default=120)
    args = parser.parse_args()
    if args.duration < 90: parser.error('duration must be at least 90 s')
    grid, lat, lon, altitude = load_map(DATA_DIR, 'Perth_800')
    amap = AnomalyMap(lat, lon, grid)
    lat0, lon0 = float((lat[0]+lat[-1])/2), float((lon[0]+lon[-1])/2)
    cases = []
    for case in CASES:
        for seed in args.seeds:
            try:
                cases.append(run_case(case, seed, amap, lat0, lon0, altitude, args.duration))
            except ValueError as exc:
                cases.append({'case': case, 'seed': seed, 'error': str(exc)})
    result = {'status': 'synthetic_only_not_independent_flight_validation',
              'description': 'Paired new seeds and rotated route on the same map and simulator; thresholds exploratory, no tuning or certification.',
              'particle_count': 512, 'resampling_fraction_unchanged': 0.15,
              'assessment_window_s': [60, args.duration - 1], 'cases': cases}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2, allow_nan=False)+'\n')
    print(f"Wrote {len(cases)} paired cases; {sum('error' in c for c in cases)} errors")

if __name__ == '__main__': main()
