#!/usr/bin/env python3
"""Attack-campaign runner — the evidence machine.

PRE-KICKOFF HARNESS (declared). The kickoff build wires the final PARAKH module in
place of the sketch and runs this unattended during the T4 experiment block.

    python run_experiments.py --flight Flt1002 --map <region_map.csv>

For every flight × attack × method: produce a results row
(final error % of distance, detection metrics, coverage) -> results/campaign.csv
"""
from __future__ import annotations

import argparse

import numpy as np
import pandas as pd

from src import config
from src.data import load_flight
from src.ins import ins_only_solution
from src.compensation import compensate_flight
from src.magnav import extract_anomaly, AnomalyMap, MagNavEKF
from src.spoofing import apply_gnss_attack, default_attack_suite
from src.metrics import (horizontal_error_m, results_row, detection_metrics,
                         integrity_coverage)
from src.observability import route_observability
# KICKOFF: replace with the full PARAKH build
from src.integrity import parakh_step, ParakhState


def run_campaign(flight_id: str, map_path: str | None) -> list[dict]:
    flight = load_flight(flight_id)
    compensated, _, _ = compensate_flight(flight)
    flight["mag_compensated"] = compensated
    flight = ins_only_solution(flight)

    t = flight["time"].to_numpy()
    duration = float(t[-1] - t[0])
    dt = float(np.median(np.diff(t)))
    year = 2020.5 if flight_id.startswith("Flt10") else 2021.5
    anomaly = extract_anomaly(flight, year)
    amap = AnomalyMap.from_csv(map_path) if map_path else None
    O = (route_observability(amap, flight["lat"].to_numpy(), flight["lon"].to_numpy())
         if amap else np.ones(len(flight)))

    rows: list[dict] = []
    for attack in default_attack_suite(duration):
        attacked, attack_mask = apply_gnss_attack(flight, attack, rng=np.random.default_rng(42))

        # --- Channel G: GNSS+INS (loosely-coupled): trust GNSS fixes when present ---
        g_lat = attacked["gnss_lat"].to_numpy().copy()
        g_lon = attacked["gnss_lon"].to_numpy().copy()
        # (kickoff: proper GNSS/INS KF; sketch uses GNSS solution directly when finite)
        gps_err = horizontal_error_m(g_lat, g_lon, flight["lat"], flight["lon"])

        # --- Channel M: MagNav+INS ---
        est_lat = np.zeros(len(flight)); est_lon = np.zeros(len(flight))
        alarms = np.zeros(len(flight), bool)
        pl_series = np.full(len(flight), np.nan)
        if amap is not None:
            ekf = MagNavEKF(amap, float(flight["lat"].iloc[0]), float(flight["lon"].iloc[0]))
            state = ParakhState()
            for k in range(len(flight)):
                ekf.predict(float(flight["vn"].iloc[k]), float(flight["ve"].iloc[k]), dt)
                ekf.update_mag(float(anomaly[k]))
                est_lat[k], est_lon[k] = ekf._to_geodetic()
                if np.isfinite(g_lat[k]):
                    out = parakh_step(
                        x_gnss=np.array([g_lat[k], g_lon[k]]),
                        P_gnss=np.diag([50.0 ** 2, 50.0 ** 2]),      # spoofed GNSS looks confident!
                        x_magnav=np.array([est_lat[k], est_lon[k]]),
                        P_magnav=ekf.P[:2, :2],
                        observability=float(O[k]),
                        state=state,
                    )
                    alarms[k] = out["alarm"]
                    pl_series[k] = out["pl_hint"]

        mag_err = horizontal_error_m(est_lat, est_lon, flight["lat"], flight["lon"]) if amap is not None else gps_err
        det = detection_metrics(alarms, attack_mask, dt) if amap is not None else {}

        for method, err in (("GPS-only (under attack)", gps_err),
                            ("Ayaskant (PARAKH sketch)", mag_err if amap is not None else gps_err)):
            row = results_row(flight_id, method, err, flight["lat"], flight["lon"],
                              extra={"attack": attack.label})
            if method.startswith("Ayaskant"):
                row.update(det)
                row["coverage"] = integrity_coverage(err, pl_series)
            rows.append(row)
    return rows


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--flight", default="Flt1002")
    ap.add_argument("--map", default=None)
    args = ap.parse_args()

    rows = run_campaign(args.flight, args.map)
    config.ensure_dirs()
    df = pd.DataFrame(rows)
    out = config.RESULTS_DIR / f"campaign_{args.flight}.csv"
    df.to_csv(out, index=False)
    print(df.to_string(index=False))
    print(f"[saved] {out}")


if __name__ == "__main__":
    main()
