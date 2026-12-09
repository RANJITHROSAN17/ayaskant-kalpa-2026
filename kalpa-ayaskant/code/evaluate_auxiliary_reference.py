#!/usr/bin/env python3
"""Evaluate an auxiliary-reference cross-check on simulated aircraft telemetry.

The reference is a synthetic noisy position signal generated from simulator
truth, used only by the separate research cross-check, never by the navigator.
It is not a measured sensor or evidence of real-world independence.
"""
from __future__ import annotations
import argparse
from dataclasses import replace
import json, math
from pathlib import Path
import numpy as np
from evaluate_ess_gates import AlternateRoute
from src.auxiliary_crosscheck import PositionObservation, assess
from src.config import DATA_DIR, EARTH_RADIUS_M
from src.datalib import load_map
from src.magnav import AnomalyMap
from src.realtime import RealtimeConfig, RealtimeNavigator
from src.scenario import ScenarioConfig, horizontal_error_m

CASES=('nominal', 'shared_drift', 'aux_bad', 'shared_correlated', 'shared_dropout', 'shared_stale', 'static')


def run_case(case, seed, amap, lat, lon, alt, duration=120):
    sim=AlternateRoute(amap,lat,lon,alt,ScenarioConfig(duration_s=duration,seed=seed,
       attack='static' if case=='static' else 'none', attack_start_s=60,noise_sigma_nt=5))
    nav=RealtimeNavigator(amap,lat,lon,'Perth_800',RealtimeConfig(seed=17,measurement_sigma_nt=5))
    rng=np.random.default_rng(seed+10000)
    rows=[]
    for i in range(sim.count):
        sample,truth=sim.sample(i)
        t=sample.timestamp_s; drift=5*max(0.,t-60)
        shared=case in ('shared_drift','shared_correlated','shared_dropout','shared_stale')
        if shared:
            shift=math.degrees(drift/EARTH_RADIUS_M)
            sample=replace(sample,ins_lat_deg=sample.ins_lat_deg+shift,
                           gnss=replace(sample.gnss,lat_deg=sample.gnss.lat_deg+shift))
        result=nav.update(sample)  # auxiliary is never input to the navigator
        noise_n,noise_e=rng.normal(0,20,2)
        aux_bias=(drift if case=='shared_correlated' else 300 if case=='aux_bad' and t>=60 else 0)
        aux_lat=truth['latitude_deg']+math.degrees((noise_n+aux_bias)/EARTH_RADIUS_M)
        aux_lon=truth['longitude_deg']+math.degrees(noise_e/(EARTH_RADIUS_M*math.cos(math.radians(lat))))
        aux = None if case=='shared_dropout' and t>=60 else PositionObservation(aux_lat,aux_lon,3 if case=='shared_stale' and t>=60 else 0)
        gnss=PositionObservation(sample.gnss.lat_deg,sample.gnss.lon_deg,sample.gnss.age_s) if sample.gnss else None
        ins=PositionObservation(sample.ins_lat_deg,sample.ins_lon_deg,0)
        check=assess(aux,gnss,ins)
        if t>=60:
            gnss_err=horizontal_error_m(sample.gnss.lat_deg,sample.gnss.lon_deg,truth['latitude_deg'],truth['longitude_deg'])
            output_error=horizontal_error_m(result.latitude_deg,result.longitude_deg,truth['latitude_deg'],truth['longitude_deg'])
            rows.append((t,check,gnss_err,output_error))
    flags=[r for r in rows if r[1]['status']=='DISAGREEMENT']
    large=[r for r in rows if r[2]>200]
    return {'case':case,'seed':seed,'samples':len(rows),'warnings':len(flags),
        'first_warning_latency_s':flags[0][0]-60 if flags else None,
        'reference_unavailable':sum(r[1]['status']=='REFERENCE_UNAVAILABLE' for r in rows),
        'gnss_over_200_m':len(large),'gnss_over_200_m_warned':sum(r[1]['status']=='DISAGREEMENT' for r in large),
        'gnss_over_200_m_reference_unavailable':sum(r[1]['status']=='REFERENCE_UNAVAILABLE' for r in large),
        'gnss_over_200_m_no_disagreement':sum(r[1]['status']=='NO_DISAGREEMENT' for r in large),
        'navigator_output_p95_m':float(np.percentile([r[3] for r in rows],95)),
        'note':'Warning only; navigator output is unchanged; all inputs synthetic.'}


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--output',type=Path,required=True)
    p.add_argument('--seeds',type=int,nargs='+',default=[801,802,803]);args=p.parse_args()
    grid,lat,lon,alt=load_map(DATA_DIR,'Perth_800');amap=AnomalyMap(lat,lon,grid)
    lat0,lon0=float((lat[0]+lat[-1])/2),float((lon[0]+lon[-1])/2)
    rows=[]
    for case in CASES:
        for seed in args.seeds:
            try: rows.append(run_case(case,seed,amap,lat0,lon0,alt))
            except ValueError as exc: rows.append({'case':case,'seed':seed,'error':str(exc)})
    payload={'status':'synthetic_reference_only_not_flight_validation', 'threshold_m':150, 'reference_noise_sigma_m_per_axis':20,
      'warning':'Simulated reference generated from truth outside navigator; independence not established for any real sensor; no source selection.', 'cases':rows}
    args.output.parent.mkdir(parents=True,exist_ok=True)
    args.output.write_text(json.dumps(payload,indent=2,allow_nan=False)+'\n')
    print(f"Wrote {len(rows)} cases; {sum('error' in r for r in rows)} errors")
if __name__=='__main__': main()
