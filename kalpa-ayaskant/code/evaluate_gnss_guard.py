#!/usr/bin/env python3
"""Evaluate an experimental GNSS/INS plausibility guard on paired synthetic cases.

This script does not modify the production navigator. Thresholds are engineering
assumptions, not calibrated integrity limits. All observations and faults are synthetic.
"""
from __future__ import annotations
import argparse
from collections import Counter
from dataclasses import replace
import json
from pathlib import Path
import math
import numpy as np
from evaluate_ess_gates import AlternateRoute
from src.config import DATA_DIR, EARTH_RADIUS_M
from src.datalib import load_map
from src.magnav import AnomalyMap
from src.realtime import IntegrityMonitor, RealtimeConfig, RealtimeNavigator
from src.scenario import ScenarioConfig, horizontal_error_m


class GnssInsGuard(IntegrityMonitor):
    """Research-only check during usable magnetic updates; disagreement is not diagnosis."""
    def update(self, sample, magnetic_position, magnetic_covariance):
        state = super().update(sample, magnetic_position, magnetic_covariance)
        fix = sample.gnss
        if fix is None or fix.age_s > self.config.gnss_max_age_s:
            return state
        dn = math.radians(fix.lat_deg - sample.ins_lat_deg) * EARTH_RADIUS_M
        de = math.radians(fix.lon_deg - sample.ins_lon_deg) * EARTH_RADIUS_M * math.cos(math.radians(sample.ins_lat_deg))
        # A provisional corridor, not an INS error bound or protection level.
        limit = 150.0 + self.config.ins_drift_rate_mps * sample.timestamp_s
        if math.hypot(dn, de) > limit:
            self.state.alarm = True
            self.state.status = 'REJECTED_SUSPECT'
            self.state.recovery_streak = 0
            self.state.reason = 'GNSS/INS disagreement; source not proven faulty'
        return vars(self.state).copy()


CASES = ('nominal', 'static_500', 'slow_120', 'ins_fault', 'bias_and_static', 'jamming')


def run_case(case, seed, amap, lat, lon, alt, duration=120):
    attack = {'static_500': 'static', 'slow_120': 'drift', 'bias_and_static': 'static', 'jamming': 'jamming'}.get(case, 'none')
    sim = AlternateRoute(amap, lat, lon, alt, ScenarioConfig(duration_s=duration, seed=seed,
         attack=attack, attack_start_s=60, drift_attack_m_per_min=120, noise_sigma_nt=5))
    cfg = RealtimeConfig(seed=17, measurement_sigma_nt=5)
    legacy = RealtimeNavigator(amap, lat, lon, 'Perth_800', cfg)
    candidate = RealtimeNavigator(amap, lat, lon, 'Perth_800', cfg)
    candidate.monitor = GnssInsGuard(cfg)
    navs = {'current': legacy, 'candidate': candidate}
    records = {k: [] for k in navs}
    for i in range(sim.count):
        sample, truth = sim.sample(i)
        if case == 'ins_fault' and sample.timestamp_s >= 60:
            # Gradual, physically plausible additional INS north drift (not real hardware fault).
            sample = replace(sample, ins_lat_deg=sample.ins_lat_deg +
                             math.degrees(3 * (sample.timestamp_s - 60) / EARTH_RADIUS_M))
        if case == 'bias_and_static' and sample.timestamp_s >= 60:
            sample = replace(sample, raw_total_nt=sample.raw_total_nt + 100)
        for name, nav in navs.items():
            out = nav.update(sample)
            err = horizontal_error_m(out.latitude_deg, out.longitude_deg, truth['latitude_deg'], truth['longitude_deg'])
            records[name].append((out, err))
    result = {}
    for name, rows in records.items():
        post = [r for r in rows if r[0].timestamp_s >= 60]
        before = [r for r in rows if r[0].timestamp_s < 60]
        alarms = [r[0].timestamp_s for r in post if r[0].integrity['status'] == 'REJECTED_SUSPECT']
        errors = [r[1] for r in post]
        result[name] = {'p95_m': float(np.percentile(errors, 95)), 'max_m': max(errors),
            'terminal_m': errors[-1], 'sources': dict(Counter(r[0].source for r in post)),
            'rejected_before': sum(r[0].integrity['status'] == 'REJECTED_SUSPECT' for r in before),
            'rejected_after': len(alarms), 'first_rejection_after_60_s': alarms[0]-60 if alarms else None,
            'not_evaluated_after': sum(r[0].integrity['status'] == 'NOT_EVALUATED' for r in post),
            'gnss_output_error_over_200m_samples': sum(r[0].source == 'GNSS' and r[1] > 200 for r in post)}
    return {'case': case, 'seed': seed, 'samples': sim.count, 'policies': result}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--output', type=Path, required=True)
    p.add_argument('--seeds', type=int, nargs='+', default=[301,302,303])
    p.add_argument('--duration', type=int, default=120)
    args=p.parse_args()
    if args.duration < 90: p.error('duration must be at least 90 seconds')
    grid, lat, lon, alt=load_map(DATA_DIR, 'Perth_800')
    amap=AnomalyMap(lat,lon,grid)
    lat0,lon0=float((lat[0]+lat[-1])/2),float((lon[0]+lon[-1])/2)
    rows=[]
    for case in CASES:
        for seed in args.seeds:
            try: rows.append(run_case(case,seed,amap,lat0,lon0,alt,args.duration))
            except ValueError as e: rows.append({'case':case,'seed':seed,'error':str(e)})
    payload={'status':'synthetic_only_not_flight_validation', 'threshold_m':'150 + 0.5 * elapsed_seconds',
       'warning':'Research candidate only; nominal and faults are constructed. Threshold is not calibrated. Gate runs only with usable magnetic updates.',
       'assessment_window_s':[60,args.duration-1], 'cases':rows}
    args.output.parent.mkdir(parents=True,exist_ok=True)
    args.output.write_text(json.dumps(payload,indent=2,allow_nan=False)+'\n')
    print(f"Wrote {len(rows)} cases, {sum('error' in x for x in rows)} failures")

if __name__ == '__main__': main()
