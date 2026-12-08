#!/usr/bin/env python3
"""Baseline benchmark runner — INS vs MagNav on real flights.

PRE-KICKOFF BASELINE (declared). Usage:

    python run_baselines.py --flight Flt1002            # dev flight
    python run_baselines.py --flight Flt1007 --all      # held-out

Outputs: results/baselines_<flight>.csv + figures/<flight>_tracks.png
Primary metric: horizontal error as % of distance travelled.
"""
from __future__ import annotations

import argparse

import numpy as np
import pandas as pd

from src import config
from src.data import load_flight, distance_travelled_m
from src.ins import ins_only_solution
from src.compensation import compensate_flight
from src.magnav import extract_anomaly, AnomalyMap, MagNavEKF, batch_correlate
from src.metrics import horizontal_error_m, percent_of_distance, cep, results_row


def run_one(flight_id: str, map_path: str | None, quick: bool = False) -> list[dict]:
    print(f"\n=== {flight_id} ===")
    flight = load_flight(flight_id)

    # 1. compensation (declared baseline)
    compensated, resid, _ = compensate_flight(flight)
    flight["mag_compensated"] = compensated

    # 2. INS-only (the control)
    flight = ins_only_solution(flight)
    ins_err = horizontal_error_m(flight["ins_lat"], flight["ins_lon"],
                                 flight["lat"], flight["lon"])
    rows = [results_row(flight_id, "INS-only", ins_err, flight["lat"], flight["lon"])]

    # 3. anomaly extraction
    year = 2020.5 if flight_id.startswith("Flt10") else 2021.5
    try:
        anomaly = extract_anomaly(flight, year)
    except ImportError as e:
        print(f"[skip] anomaly extraction unavailable: {e}")
        return rows

    # 4. map-matching (needs an anomaly map for the region)
    if map_path:
        amap = AnomalyMap.from_csv(map_path)
        quick_res = batch_correlate(anomaly, flight, amap)
        print(f"[batch_correlate] best corr={quick_res['corr']:.3f} "
              f"offset=({quick_res['dn_m']:.0f}m N, {quick_res['de_m']:.0f}m E)")

        ekf = MagNavEKF(amap, float(flight["lat"].iloc[0]), float(flight["lon"].iloc[0]))
        est_lat, est_lon = ekf.run(flight, anomaly)
        mag_err = horizontal_error_m(est_lat, est_lon, flight["lat"], flight["lon"])
        rows.append(results_row(flight_id, "MagNav-EKF", mag_err,
                                flight["lat"], flight["lon"]))
    else:
        print("[skip] no --map provided; pass the Ottawa region map CSV (see data plan)")

    df = pd.DataFrame(rows)
    config.ensure_dirs()
    out = config.RESULTS_DIR / f"baselines_{flight_id}.csv"
    df.to_csv(out, index=False)
    print(df.to_string(index=False))
    print(f"[saved] {out}")
    return rows


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--flight", default="Flt1002")
    ap.add_argument("--map", default=None, help="anomaly map CSV (lat,lon,value)")
    ap.add_argument("--all", action="store_true", help="run dev + held-out flights")
    args = ap.parse_args()

    flights = [args.flight] if not args.all else config.DEV_FLIGHTS + config.EVAL_FLIGHTS
    all_rows = []
    for fl in flights:
        try:
            all_rows += run_one(fl, args.map)
        except FileNotFoundError as e:
            print(f"[missing data] {e}")
    if all_rows:
        print("\n--- SUMMARY (% of distance convention) ---")
        print(pd.DataFrame(all_rows).to_string(index=False))


if __name__ == "__main__":
    main()
