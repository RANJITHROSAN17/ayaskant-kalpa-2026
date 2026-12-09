#!/usr/bin/env python3
"""Replay recorded aircraft telemetry causally; score separately held-out reference.

Research only. Inputs must be calibrated, aligned, and independently verified.
No GNSS samples or reference positions are passed to the navigator.
"""
from __future__ import annotations

import argparse
from collections import Counter
import csv
from dataclasses import asdict
import json
from pathlib import Path
import math
import numpy as np

from src.config import DATA_DIR
from src.datalib import load_map
from src.magnav import AnomalyMap
from src.realtime import NavigationInput, RealtimeConfig, RealtimeNavigator
from src.scenario import horizontal_error_m

COLUMNS = ('timestamp_s', 'ins_lat_deg', 'ins_lon_deg', 'altitude_m',
           'velocity_north_mps', 'velocity_east_mps', 'raw_total_nt', 'diurnal_nt')
TRUTH = ('timestamp_s', 'latitude_deg', 'longitude_deg')
MAPS = ('Eastern_395', 'Eastern_drape', 'Perth_800', 'Renfrew_555', 'Renfrew_drape')


def read_rows(path, columns):
    with open(path, newline='', encoding='utf-8-sig') as handle:
        reader = csv.DictReader(handle)
        if not reader.fieldnames or not set(columns).issubset(reader.fieldnames):
            raise ValueError(f'{path}: required columns: {", ".join(columns)}')
        rows = []
        for line, raw in enumerate(reader, 2):
            try:
                row = {key: float(raw[key]) for key in columns}
            except (ValueError, TypeError) as exc:
                raise ValueError(f'{path}:{line}: invalid numeric value') from exc
            if not all(math.isfinite(v) for v in row.values()):
                raise ValueError(f'{path}:{line}: non-finite value')
            if rows and row['timestamp_s'] <= rows[-1]['timestamp_s']:
                raise ValueError(f'{path}:{line}: timestamps must strictly increase')
            rows.append(row)
    if not rows:
        raise ValueError(f'{path}: no samples')
    return rows


def evaluate(telemetry_path, truth_path, output_path, map_name, initial_lat, initial_lon, year):
    if not (-90 <= initial_lat <= 90 and -180 <= initial_lon <= 180):
        raise ValueError('invalid initial fix')
    if Path(output_path).resolve() in (Path(telemetry_path).resolve(), Path(truth_path).resolve()):
        raise ValueError('output must not overwrite input files')
    samples = read_rows(telemetry_path, COLUMNS)
    grid, lat, lon, map_altitude = load_map(DATA_DIR, map_name)
    amap = AnomalyMap(lat, lon, grid)
    navigator = RealtimeNavigator(amap, initial_lat, initial_lon, map_name,
                                  RealtimeConfig(reference_year_decimal=year))
    estimates = []
    for row in samples:
        # Explicit allowlist: no GNSS or reference columns can enter this boundary.
        estimates.append(asdict(navigator.update(NavigationInput(**row, gnss=None))))

    # Load ground truth only after the estimator has finished.
    reference = read_rows(truth_path, TRUTH)
    if len(reference) != len(samples) or any(a['timestamp_s'] != b['timestamp_s'] for a, b in zip(samples, reference)):
        raise ValueError('reference timestamps must exactly match telemetry; align externally before running')
    output_errors, ins_errors, covered = [], [], []
    for row, estimate, truth in zip(samples, estimates, reference):
        if not (-90 <= truth['latitude_deg'] <= 90 and -180 <= truth['longitude_deg'] <= 180):
            raise ValueError('invalid reference coordinates')
        args = (truth['latitude_deg'], truth['longitude_deg'])
        error = horizontal_error_m(estimate['latitude_deg'], estimate['longitude_deg'], *args)
        baseline = horizontal_error_m(row['ins_lat_deg'], row['ins_lon_deg'], *args)
        output_errors.append(error); ins_errors.append(baseline)
        covered.append(error <= estimate['horizontal_uncertainty_m'])
    def stats(values):
        return {'terminal_m': float(values[-1]), 'median_m': float(np.percentile(values, 50)),
                'p95_m': float(np.percentile(values, 95)), 'max_m': float(max(values))}
    report = {'status': 'experimental_unverified_input_not_operational',
              'warning': 'Not evidence of flight performance without independent verified flight data and protocol.',
              'input_files': {'telemetry': str(telemetry_path), 'reference': str(truth_path)},
              'map': map_name, 'map_reference_altitude_m': float(map_altitude),
              'reference_year_decimal': year, 'initial_fix': {'latitude_deg': initial_lat, 'longitude_deg': initial_lon},
              'samples': len(samples), 'duration_s': samples[-1]['timestamp_s'] - samples[0]['timestamp_s'],
              'navigator_gnss_input': 'withheld for all samples',
              'navigator': stats(output_errors), 'ins_baseline': stats(ins_errors),
              'heuristic_uncertainty_coverage_fraction': float(np.mean(covered)),
              'uncertainty_note': 'Heuristic; coverage is descriptive only, not a calibrated protection level.',
              'source_counts': dict(Counter(e['source'] for e in estimates)),
              'estimates': estimates}
    Path(output_path).write_text(json.dumps(report, indent=2, allow_nan=False) + '\n', encoding='utf-8')
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('telemetry', type=Path); parser.add_argument('reference', type=Path)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--map', choices=MAPS, required=True)
    parser.add_argument('--initial-lat', type=float, required=True)
    parser.add_argument('--initial-lon', type=float, required=True)
    parser.add_argument('--year', type=float, required=True, help='Decimal acquisition year used for IGRF')
    args = parser.parse_args()
    try:
        result = evaluate(args.telemetry, args.reference, args.output, args.map,
                          args.initial_lat, args.initial_lon, args.year)
    except (ValueError, OSError) as exc:
        parser.exit(2, f'error: {exc}\n')
    print(f"Scored {result['samples']} samples; report: {args.output}. Research only.")

if __name__ == '__main__':
    main()
