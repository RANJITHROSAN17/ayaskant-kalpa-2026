#!/usr/bin/env python3
"""Offline candidate warning study, not a deployed or calibrated integrity monitor."""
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

CASES = ('nominal', 'shared_drift', 'shared_drift_bias', 'magnetic_bias', 'high_noise', 'static')


def run_case(case, seed, amap, lat, lon, alt, duration=120):
    sim=AlternateRoute(amap,lat,lon,alt,ScenarioConfig(duration_s=duration,seed=seed,
        attack='static' if case=='static' else 'none',attack_start_s=60,
        noise_sigma_nt=20 if case=='high_noise' else 5))
    cfg=RealtimeConfig(seed=17,measurement_sigma_nt=5)
    nav=RealtimeNavigator(amap,lat,lon,'Perth_800',cfg)
    rows=[]
    for i in range(sim.count):
        sample,truth=sim.sample(i)
        dt=max(0.,sample.timestamp_s-60)
        if case in ('shared_drift','shared_drift_bias'):
            shift=math.degrees(5*dt/EARTH_RADIUS_M)
            sample=replace(sample,ins_lat_deg=sample.ins_lat_deg+shift,
                           gnss=replace(sample.gnss,lat_deg=sample.gnss.lat_deg+shift))
        if case in ('magnetic_bias','shared_drift_bias') and sample.timestamp_s>=60:
            sample=replace(sample,raw_total_nt=sample.raw_total_nt+100)
        out=nav.update(sample)
        if sample.timestamp_s<60: continue
        # Inspect internal candidate only in this research script, never publish it
        # as a usable fix. It is computed from INS and thus not independent of INS.
        position=nav._last_magnetic_position
        covariance=nav._last_magnetic_covariance
        max_var=float(np.linalg.eigvalsh(covariance)[-1])
        mag_uncertainty=max(cfg.uncertainty_floor_m,3*math.sqrt(max(max_var,0)))
        eligible=(out.sample_count>cfg.warmup_samples and out.map_coverage>=cfg.min_map_coverage
            and out.observability_nt_per_m>=cfg.min_gradient_nt_per_m
            and out.effective_sample_size >= cfg.min_ess_fraction*cfg.particle_count
            and mag_uncertainty<=cfg.max_magnetic_uncertainty_m)
        distance=horizontal_error_m(sample.gnss.lat_deg,sample.gnss.lon_deg,*position)
        # Fixed experimental 300 m warning; not a false-alarm-calibrated threshold.
        flag=eligible and distance>300
        gnss_error=horizontal_error_m(sample.gnss.lat_deg,sample.gnss.lon_deg,truth['latitude_deg'],truth['longitude_deg'])
        rows.append((out,eligible,flag,gnss_error,distance))
    large=[r for r in rows if r[3]>200]
    return {'case':case,'seed':seed,'samples':len(rows),
      'eligible_samples':sum(r[1] for r in rows),'flagged_samples':sum(r[2] for r in rows),
      'first_flag_latency_s':next((r[0].timestamp_s-60 for r in rows if r[2]),None),
      'flagged_while_magnetic_output_unavailable':sum(r[2] and not r[0].magnetic_available for r in rows),
      'gnss_error_over_200m_samples':len(large),
      'gnss_error_over_200m_flagged':sum(r[2] for r in large),
      'gnss_error_over_200m_unevaluated':sum(not r[1] for r in large),
      'max_gnss_magnetic_separation_m':max(r[4] for r in rows)}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--output',type=Path,required=True)
    p.add_argument('--seeds',type=int,nargs='+',default=[701,702,703])
    args=p.parse_args()
    grid,lat,lon,alt=load_map(DATA_DIR,'Perth_800');amap=AnomalyMap(lat,lon,grid)
    lat0,lon0=float((lat[0]+lat[-1])/2),float((lon[0]+lon[-1])/2)
    rows=[]
    for case in CASES:
        for seed in args.seeds:
            try: rows.append(run_case(case,seed,amap,lat0,lon0,alt))
            except ValueError as exc: rows.append({'case':case,'seed':seed,'error':str(exc)})
    payload={'status':'synthetic_candidate_only','threshold_m':300,
        'warning':'Experimental, post-hoc candidate score on causal estimates; magnetic estimate depends on INS and is not independent. Not a protection limit.', 'cases':rows}
    args.output.parent.mkdir(parents=True,exist_ok=True)
    args.output.write_text(json.dumps(payload,indent=2,allow_nan=False)+'\n')
    print(f"Wrote {len(rows)} cases; {sum('error' in r for r in rows)} errors")

if __name__=='__main__': main()
