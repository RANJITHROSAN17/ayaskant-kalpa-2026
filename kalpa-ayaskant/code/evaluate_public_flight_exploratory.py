#!/usr/bin/env python3
"""Exploratory recorded-INS replay, not GPS-denied validation. Raw data stays external."""
import argparse
import hashlib
import json
from collections import Counter
from pathlib import Path
from typing import Sequence
import h5py
import numpy as np
from src.config import DATA_DIR, EARTH_RADIUS_M
from src.datalib import load_map
from src.magnav import AnomalyMap
from src.realtime import NavigationEstimate, NavigationInput, RealtimeConfig, RealtimeNavigator
from src.scenario import horizontal_error_m


# Fixed in advance: one contiguous segment per file; one map per segment.
PROFILES = {
    '762e902bb3363508d5b947b7f4910eed': ('Flt2005_train, line 2004', 2004.0, 'Eastern_395', 2021 + 354 / 365),
    'ad29d8bb5ab8a3c97ac02b8f83b41b01': ('Flt1007_train, line 1007.02', 1007.02, 'Perth_800', 2020 + 188 / 366),
    'a8ed06c21d699ac09851fb70382ca749': ('Flt2007_train, line 2005.01', 2005.01, 'Eastern_drape', 2021 + 357 / 365),
}

def summarize_diagnostics(estimates: Sequence[NavigationEstimate], errors: Sequence[float]) -> dict[str, object]:
    """Summarize states and scored discrepancies, without publishing tracks.

    Reasons overlap and output-source groups are not randomized.
    """
    if len(estimates) != len(errors) or not len(estimates):
        raise ValueError('estimates and errors must have the same nonzero length')
    reasons = Counter(reason for estimate in estimates for reason in set(estimate.reasons))
    counts = Counter(estimate.source for estimate in estimates)
    scored = {}
    for source in sorted(counts):
        group = np.array([float(err) for est, err in zip(estimates, errors) if est.source == source])
        if not np.isfinite(group).all():
            raise ValueError('non-finite scoring error')
        scored[source] = {'samples': len(group), 'median_m': float(np.percentile(group, 50)),
                          'p95_m': float(np.percentile(group, 95)), 'max_m': float(np.max(group))}
    latched = [estimate.timestamp_s for estimate in estimates if estimate.magnetic_disagreement_alarm]
    pre_ess = [estimate.pre_resampling_effective_sample_size for estimate in estimates
               if estimate.pre_resampling_effective_sample_size is not None]
    ess_stats = (None if not pre_ess else {'samples': len(pre_ess),
                 'min': float(min(pre_ess)), 'median': float(np.median(pre_ess))})
    resampled = sum(estimate.particles_resampled for estimate in estimates)
    return {'pre_resampling_ess': ess_stats, 'resampled_samples': resampled,
            'reason_sample_counts': dict(sorted(reasons.items())),
            'errors_by_output_source': scored,
            'first_magnetic_disagreement_latch_s': float(latched[0]) if latched else None,
            'magnetic_disagreement_latched_samples': len(latched),
            'interpretation': 'Reason counts may overlap. Conditional errors are descriptive, not causal or independent flight validation.'}


def run(path, output):
    path = Path(path)
    if path.resolve() == Path(output).resolve():
        raise ValueError('output must not overwrite the input flight file')
    digest = hashlib.md5(path.read_bytes()).hexdigest()  # source integrity only
    if digest not in PROFILES:
        raise ValueError('Unexpected checksum; expected a supported Zenodo v3 flight file')
    flight, line, map_name, year = PROFILES[digest]
    with h5py.File(path, 'r') as f:
        selected = np.flatnonzero(np.isclose(f['line'][:], line, rtol=0, atol=1e-5))
        if len(selected) < 20 or not np.all(np.diff(selected) == 1):
            raise ValueError('selected flight line is empty or not contiguous')
        index = selected[::10]  # 10 Hz -> 1 Hz; no future averaging
        fix_lat, fix_lon = float(f['lat'][index[0]]), float(f['lon'][index[0]])
        t = f['tt'][index] - f['tt'][index[0]]
        ilat, ilon = np.degrees(f['ins_lat'][index]), np.degrees(f['ins_lon'][index])
        ilat += fix_lat - ilat[0]; ilon += fix_lon - ilon[0]
        alt, mag, diurnal = f['ins_alt'][index], f['mag_1_c'][index], f['diurnal'][index]
        if not all(np.isfinite(a).all() for a in (t, ilat, ilon, alt, mag, diurnal)):
            raise ValueError('non-finite input')
        if not np.allclose(np.diff(t), 1, atol=1e-5):
            raise ValueError('unexpected sampling cadence')
        grid, yy, xx, map_alt = load_map(DATA_DIR, map_name)
        nav = RealtimeNavigator(AnomalyMap(yy, xx, grid), fix_lat, fix_lon, map_name,
                                RealtimeConfig(reference_year_decimal=year))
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
    report = {'title':'Recorded-flight integration check · not GPS-denied validation','flight':flight,'source':'DAF–MIT AIA Open Flight Data for Magnetic Navigation Research v3','doi':'https://doi.org/10.5281/zenodo.12723700','md5':digest,'samples':len(t),'duration_s':float(t[-1]),'sample_interval_s':1,'initial_fix':'first recorded reference position','navigator_gnss_input':'none after initial fix; recorded INS may contain GNSS aiding','reference':'recorded lat/lon; independence from recorded INS is unverified','sensor':'mag_1_c: compensated tail-stinger total field; not cabin sensor','map':map_name,'map_altitude_m':float(map_alt),'flight_altitude_min_m':float(np.min(alt)),'flight_altitude_max_m':float(np.max(alt)),'navigator':stats(errors),'recorded_ins':stats(baseline),'source_counts':dict(Counter(e.source for e in estimates)),'warnings':['Recorded INS GNSS dependence is unverified; do not call this GPS-denied accuracy.','Comparison reference independence is unverified.','One segment and one seed; recorded INS independence and reference independence are unverified.','Fixed map altitude; no altitude continuation in this causal replay.','No injected jamming or spoofing; GNSS monitor is unavailable.','Magnetic sensor is a compensated tail-stinger, not a calibrated cabin installation.']}
    report['diagnostics'] = summarize_diagnostics(estimates, errors)
    Path(output).write_text(json.dumps(report,indent=2,allow_nan=False)+'\n')
    return report

if __name__ == '__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('file');p.add_argument('--output',required=True);a=p.parse_args()
    print(json.dumps(run(a.file,a.output),indent=2))
