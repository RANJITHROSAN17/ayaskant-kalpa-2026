#!/usr/bin/env python3
"""Evaluate the uncalibrated GNSS/INS advisory on synthetic causal scenarios only."""
from __future__ import annotations
import argparse
from dataclasses import replace
import json
import math
from pathlib import Path
import numpy as np
from evaluate_ess_gates import AlternateRoute
from src.config import DATA_DIR, EARTH_RADIUS_M
from src.datalib import load_map
from src.magnav import AnomalyMap
from src.realtime import RealtimeConfig, RealtimeNavigator
from src.scenario import ScenarioConfig, horizontal_error_m

CASES = ('nominal', 'static', 'bias_static', 'ins_drift', 'shared_drift', 'jamming')


def run_case(case, seed, amap, lat, lon, alt, duration):
    attack = 'static' if case in ('static', 'bias_static') else 'jamming' if case == 'jamming' else 'none'
    sim = AlternateRoute(amap, lat, lon, alt, ScenarioConfig(duration_s=duration, seed=seed,
                  attack=attack, attack_start_s=60, noise_sigma_nt=5))
    nav = RealtimeNavigator(amap, lat, lon, 'Perth_800', RealtimeConfig(seed=17, measurement_sigma_nt=5))
    after = []
    for i in range(sim.count):
        sample, truth = sim.sample(i)
        dt = max(0., sample.timestamp_s - 60)
        if case in ('ins_drift', 'shared_drift'):
            offset = (3 if case == 'ins_drift' else 5) * dt
            shift = math.degrees(offset / EARTH_RADIUS_M)
            sample = replace(sample, ins_lat_deg=sample.ins_lat_deg + shift)
            if case == 'shared_drift' and sample.gnss is not None:
                sample = replace(sample, gnss=replace(sample.gnss, lat_deg=sample.gnss.lat_deg + shift))
        if case == 'bias_static' and sample.timestamp_s >= 60:
            sample = replace(sample, raw_total_nt=sample.raw_total_nt + 100)
        estimate = nav.update(sample)
        if sample.timestamp_s >= 60:
            gnss_error = (horizontal_error_m(sample.gnss.lat_deg, sample.gnss.lon_deg,
                            truth['latitude_deg'], truth['longitude_deg']) if sample.gnss else None)
            output_error = horizontal_error_m(estimate.latitude_deg, estimate.longitude_deg,
                                              truth['latitude_deg'], truth['longitude_deg'])
            after.append((estimate, gnss_error, output_error))
    flagged = [row[0].timestamp_s for row in after if row[0].gnss_ins_advisory_conflict is True]
    large = [row for row in after if row[1] is not None and row[1] > 200]
    missed = [row for row in large if row[0].gnss_ins_advisory_conflict is not True]
    return {'case':case,'seed':seed,'post_samples':len(after), 'flagged_samples':len(flagged),
            'first_flag_latency_s':flagged[0]-60 if flagged else None,
            'flagged_when_magnetic_unavailable':sum(e.gnss_ins_advisory_conflict is True and not e.magnetic_available for e,_,_ in after),
            'advisory_not_evaluated':sum(e.gnss_ins_advisory_conflict is None for e,_,_ in after),
            'gnss_error_over_200m_samples':len(large),'gnss_error_over_200m_not_flagged':len(missed),
            'output_error_p95_m':float(np.percentile([r[2] for r in after],95)),
            'output_error_max_m':max(r[2] for r in after),
            'uncalibrated_warning':'Advisory does not automatically reject GNSS or establish fault source.'}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--output', type=Path, required=True)
    p.add_argument('--seeds',type=int,nargs='+',default=[601,602,603])
    p.add_argument('--duration',type=int,default=120)
    args=p.parse_args()
    if args.duration < 90: p.error('duration must be at least 90 seconds')
    grid,lat,lon,alt=load_map(DATA_DIR,'Perth_800')
    amap=AnomalyMap(lat,lon,grid)
    lat0,lon0=float((lat[0]+lat[-1])/2),float((lon[0]+lon[-1])/2)
    rows=[]
    for case in CASES:
        for seed in args.seeds:
            try: rows.append(run_case(case,seed,amap,lat0,lon0,alt,args.duration))
            except ValueError as exc: rows.append({'case':case,'seed':seed,'error':str(exc)})
    payload={'status':'synthetic_only_not_independent_flight_validation',
             'advisory_corridor':'150 m + 0.5 m/s since first update',
             'assessment_window_s':[60,args.duration-1], 'cases':rows}
    args.output.parent.mkdir(parents=True,exist_ok=True)
    args.output.write_text(json.dumps(payload,indent=2,allow_nan=False)+'\n')
    print(f"Wrote {len(rows)} cases; {sum('error' in r for r in rows)} failures")

if __name__=='__main__': main()
