#!/usr/bin/env python3
"""Synthetic, causal fault-injection checks; never evidence of flight performance."""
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

CASES = (
    ('baseline', 'GNSS withheld; 5 nT magnetic noise'),
    ('high_noise', 'GNSS withheld; 20 nT magnetic noise'),
    ('magnetic_bias', 'GNSS withheld; +100 nT magnetic bias from 60 s'),
    ('flat_map', 'GNSS withheld; estimator uses a flat magnetic map'),
    ('limited_coverage', 'GNSS withheld; estimator map truncated north of initial fix'),
    ('initial_fix_error', 'GNSS withheld; initial fix displaced 100 m north'),
    ('static_spoof', 'GNSS offset by 500 m from 60 s'),
    ('nominal_gnss', 'GNSS available; no injected fault'),
)


def run_case(case, amap, initial_lat, initial_lon, altitude, duration_s=120, seed=23):
    if duration_s < 90:
        raise ValueError('duration must be at least 90 seconds')
    attack = 'static' if case == 'static_spoof' else 'none'
    scenario = SyntheticScenario(amap, initial_lat, initial_lon, altitude,
        ScenarioConfig(duration_s=duration_s, noise_sigma_nt=20 if case == 'high_noise' else 5,
                       attack=attack, attack_start_s=60, seed=seed))
    navmap = amap
    if case == 'flat_map':
        navmap = AnomalyMap(amap.lat, amap.lon, np.zeros_like(amap.val))
    elif case == 'limited_coverage':
        # Retain a real subsection; the observation generator still sees the full map.
        mask = amap.lat <= initial_lat + .015
        navmap = AnomalyMap(amap.lat[mask], amap.lon, amap.val[mask, :])
    fix_lat = initial_lat + (100 / 111195 if case == 'initial_fix_error' else 0)
    navigator = RealtimeNavigator(navmap, fix_lat, initial_lon, 'Perth_800',
                                  RealtimeConfig(seed=17, measurement_sigma_nt=5))
    rows = []
    for i in range(scenario.count):
        sample, truth = scenario.sample(i)
        if case not in ('nominal_gnss', 'static_spoof'):
            sample = replace(sample, gnss=None)
        if case == 'magnetic_bias' and sample.timestamp_s >= 60:
            sample = replace(sample, raw_total_nt=sample.raw_total_nt + 100)
        result = navigator.update(sample)
        error = horizontal_error_m(result.latitude_deg, result.longitude_deg,
                                   truth['latitude_deg'], truth['longitude_deg'])
        ins_error = horizontal_error_m(sample.ins_lat_deg, sample.ins_lon_deg,
                                       truth['latitude_deg'], truth['longitude_deg'])
        rows.append((result, error, ins_error))
    post = [r for r in rows if r[0].timestamp_s >= 60]
    errors = [r[1] for r in post]; baseline = [r[2] for r in post]
    rejected = [r[0].timestamp_s for r in post if r[0].integrity['status'] == 'REJECTED_SUSPECT']
    before = [r for r in rows if r[0].timestamp_s < 60]
    return {
        'case': case, 'seed': seed, 'samples': len(rows), 'assessment_window_s': [60, rows[-1][0].timestamp_s],
        'navigator_errors_m': {'median': float(np.percentile(errors, 50)), 'p95': float(np.percentile(errors, 95)),
                               'max': max(errors), 'terminal': errors[-1]},
        'ins_errors_m': {'median': float(np.percentile(baseline, 50)), 'p95': float(np.percentile(baseline, 95)),
                         'max': max(baseline), 'terminal': baseline[-1]},
        'sources_after_60s': dict(Counter(r[0].source for r in post)),
        'degraded_fraction_after_60s': sum(r[0].status == 'DEGRADED' for r in post) / len(post),
        'heuristic_uncertainty_coverage_fraction_after_60s': sum(r[1] <= r[0].horizontal_uncertainty_m for r in post) / len(post),
        'minimum_particle_map_coverage_after_60s': min(r[0].map_coverage for r in post),
        'magnetic_disagreement_before_60s': sum(r[0].magnetic_disagreement_alarm for r in before),
        'magnetic_disagreement_after_60s': sum(r[0].magnetic_disagreement_alarm for r in post),
        'magnetic_disagreement_latency_s': (next((r[0].timestamp_s - 60 for r in post if r[0].magnetic_disagreement_alarm), None) if case == 'magnetic_bias' else None),
        'rejected_before_60s': sum(r[0].integrity['status'] == 'REJECTED_SUSPECT' for r in before),
        'rejected_after_60s': len(rejected),
        'first_rejection_latency_s': (rejected[0] - 60 if case == 'static_spoof' and rejected else None),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--duration', type=int, default=120)
    parser.add_argument('--seeds', type=int, nargs='+', default=[23, 24, 25])
    args = parser.parse_args()
    if args.duration < 90: parser.error('duration must be at least 90 seconds')
    grid, lat, lon, altitude = load_map(DATA_DIR, 'Perth_800')
    amap = AnomalyMap(lat, lon, grid)
    lat0, lon0 = float((lat[0]+lat[-1])/2), float((lon[0]+lon[-1])/2)
    results = []
    for case, description in CASES:
        for seed in args.seeds:
            try:
                result = run_case(case, amap, lat0, lon0, altitude, args.duration, seed)
                result['description'] = description
            except ValueError as exc:
                # E.g. the generated synthetic trajectory leaves the map: report,
                # do not silently discard the scenario or claim a passing result.
                result = {'case': case, 'seed': seed, 'description': description, 'error': str(exc)}
            results.append(result)
    payload = {'status': 'synthetic_only_not_flight_validation', 'map': 'Perth_800',
               'warning': 'Constructed observations and fault injections; not aircraft performance, certification, or calibrated safety probabilities.',
               'cases': results}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(payload, indent=2, allow_nan=False) + '\n')
    print(f"Wrote {len(results)} synthetic cases to {args.output}; {sum('error' in r for r in results)} could not run.")

if __name__ == '__main__': main()
