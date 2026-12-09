#!/usr/bin/env python3
"""Exploratory recorded-INS replay, not GPS-denied validation. Raw data stays external."""
import argparse
import hashlib
import json
from collections import Counter
from pathlib import Path
import h5py
import numpy as np
from src.config import DATA_DIR, EARTH_RADIUS_M
from src.datalib import load_map
from src.magnav import AnomalyMap
from src.realtime import NavigationInput, RealtimeConfig, RealtimeNavigator
from src.scenario import horizontal_error_m


def run(path, output):
    path = Path(path)
    if path.resolve() == Path(output).resolve():
        raise ValueError('output must not overwrite the input flight file')
    digest = hashlib.md5(path.read_bytes()).hexdigest()  # source integrity only
    if digest != '762e902bb3363508d5b947b7f4910eed':
        raise ValueError('Unexpected checksum; expected Zenodo v3 Flt2005_train.h5')
    with h5py.File(path, 'r') as f:
        fix_lat, fix_lon = float(f['lat'][0]), float(f['lon'][0])
        index = np.arange(0, len(f['tt']), 10)  # 10 Hz -> 1 Hz; no future averaging
        t = f['tt'][index] - f['tt'][0]
        ilat, ilon = np.degrees(f['ins_lat'][index]), np.degrees(f['ins_lon'][index])
        ilat += fix_lat - ilat[0]; ilon += fix_lon - ilon[0]
        alt, mag, diurnal = f['ins_alt'][index], f['mag_1_c'][index], f['diurnal'][index]
        if not all(np.isfinite(a).all() for a in (t, ilat, ilon, alt, mag, diurnal)):
            raise ValueError('non-finite input')
        if not np.allclose(np.diff(t), 1, atol=1e-5):
            raise ValueError('unexpected sampling cadence')
        grid, yy, xx, map_alt = load_map(DATA_DIR, 'Eastern_395')
        nav = RealtimeNavigator(AnomalyMap(yy, xx, grid), fix_lat, fix_lon, 'Eastern_395',
                                RealtimeConfig(reference_year_decimal=2021 + 354 / 365))
        estimates = []
        for i in range(len(t)):
            # Causal INS-position differences; do not misinterpret wander-frame velocity.
            if i:
                vn = np.radians(ilat[i]-ilat[i-1])*EARTH_RADIUS_M/(t[i]-t[i-1])
                ve = np.radians(ilon[i]-ilon[i-1])*EARTH_RADIUS_M*np.cos(np.radians(ilat[i]))/(t[i]-t[i-1])
            else:
                vn = ve = 0.0
            estimates.append(nav.update(NavigationInput(float(t[i]),float(ilat[i]),float(ilon[i]),float(alt[i]),float(vn),float(ve),float(mag[i]),float(diurnal[i]),gnss=None)))
        # After the navigator completes, use recorded positions for scoring.
        lat, lon = f['lat'][index], f['lon'][index]
    errors = np.asarray([horizontal_error_m(e.latitude_deg,e.longitude_deg,a,b) for e,a,b in zip(estimates,lat,lon)])
    baseline = np.array([horizontal_error_m(a,b,c,d) for a,b,c,d in zip(ilat,ilon,lat,lon)])
    def stats(a):
        return {'median_m':float(np.percentile(a,50)), 'p95_m':float(np.percentile(a,95)), 'terminal_m':float(a[-1]), 'max_m':float(np.max(a))}
    report = {'title':'Recorded-flight integration check · not GPS-denied validation','flight':'Flt2005_train, line 2004','source':'DAF–MIT AIA Open Flight Data for Magnetic Navigation Research v3','doi':'https://doi.org/10.5281/zenodo.12723700','md5':digest,'samples':len(t),'duration_s':float(t[-1]),'sample_interval_s':1,'initial_fix':'first recorded reference position','navigator_gnss_input':'none after initial fix; recorded INS may contain GNSS aiding','reference':'recorded lat/lon; independence from recorded INS is unverified','sensor':'mag_1_c: compensated tail-stinger total field; not cabin sensor','map':'Eastern_395','map_altitude_m':float(map_alt),'flight_altitude_min_m':float(np.min(alt)),'flight_altitude_max_m':float(np.max(alt)),'navigator':stats(errors),'recorded_ins':stats(baseline),'source_counts':dict(Counter(e.source for e in estimates)),'warnings':['Recorded INS GNSS dependence is unverified; do not call this GPS-denied accuracy.','Comparison reference independence is unverified.','Single flight segment and one seed; no held-out multi-flight validation.','Map altitude differs from flight altitude; no altitude continuation in this causal replay.','No injected jamming or spoofing; GNSS monitor is unavailable.','Magnetic sensor is a compensated tail-stinger, not a calibrated cabin installation.']}
    Path(output).write_text(json.dumps(report,indent=2,allow_nan=False)+'\n')
    return report

if __name__ == '__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('file');p.add_argument('--output',required=True);a=p.parse_args()
    print(json.dumps(run(a.file,a.output),indent=2))
