#!/usr/bin/env python3
"""Render a flight-like GPS-denied illustration over the checked-in Perth map.

The anomaly map is a real project asset; the trajectory, INS drift, and 20 nT
measurement noise are simulated. This is not a real flight recording.
"""
from __future__ import annotations

from datetime import datetime
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import ppigrf

from run_full_test_suite import MapGrid, continued_map, gps_denied_mag_nav
from src.config import EARTH_RADIUS_M
from src.datalib import load_map


def main() -> int:
    root = Path(__file__).resolve().parent
    values, map_lat, map_lon, map_alt = load_map(root / "data", "Perth_800")
    continued = continued_map(values, map_lat, map_lon, 0.0)
    amap = MapGrid(map_lat, map_lon, continued)
    n = 240
    t = np.arange(n, dtype=float)
    initial_lat = float(map_lat[len(map_lat) // 2])
    initial_lon = float(map_lon[len(map_lon) // 2])
    date = datetime(2020, 7, 2)

    # Smooth flight-like path across the real checked-in map; these coordinates
    # are generated, not extracted from a flight recording.
    truth_lat = initial_lat + np.degrees(
        (22 * t + 180 * np.sin(t / 28)) / EARTH_RADIUS_M
    )
    truth_lon = initial_lon + np.degrees(
        (28 * t + 220 * np.sin(t / 37)) /
        (EARTH_RADIUS_M * np.cos(np.radians(initial_lat)))
    )
    anomaly = np.array([
        amap.point(lat, lon) for lat, lon in zip(truth_lat, truth_lon)
    ])
    be, bn, bu = ppigrf.igrf(
        truth_lon, truth_lat, np.full(n, map_alt / 1000.0), date
    )
    rng = np.random.default_rng(205)  # matches moderate_drift_5nT benchmark case
    total_field = anomaly + np.sqrt(be ** 2 + bn ** 2 + bu ** 2).reshape(-1)
    total_field += rng.normal(0.0, 5.0, n)
    ins_lat = truth_lat + np.degrees(0.8 * t / EARTH_RADIUS_M)
    ins_lon = truth_lon + np.degrees(
        -0.5 * t / (EARTH_RADIUS_M * np.cos(np.radians(initial_lat)))
    )

    est_lat, est_lon, matcher, _, convergence = gps_denied_mag_nav(
        total_field, np.zeros(n), np.full(n, map_alt), ins_lat, ins_lon,
        initial_lat, initial_lon, amap, np.arange(n), date,
    )
    distance = lambda lat, lon: np.hypot(
        np.radians(np.asarray(lat) - truth_lat) * EARTH_RADIUS_M,
        np.radians(np.asarray(lon) - truth_lon) * EARTH_RADIUS_M
        * np.cos(np.radians(initial_lat)),
    )
    ins_error = distance(ins_lat, ins_lon)
    nav_error = distance(est_lat, est_lon)

    # Convert map axes to local N/E kilometers for a readable track/map overlay.
    map_n = np.radians(map_lat - initial_lat) * EARTH_RADIUS_M / 1000
    map_e = np.radians(map_lon - initial_lon) * EARTH_RADIUS_M * np.cos(np.radians(initial_lat)) / 1000
    truth_n = np.radians(truth_lat - initial_lat) * EARTH_RADIUS_M / 1000
    truth_e = np.radians(truth_lon - initial_lon) * EARTH_RADIUS_M * np.cos(np.radians(initial_lat)) / 1000
    ins_n = np.radians(ins_lat - initial_lat) * EARTH_RADIUS_M / 1000
    ins_e = np.radians(ins_lon - initial_lon) * EARTH_RADIUS_M * np.cos(np.radians(initial_lat)) / 1000
    est_n = np.radians(est_lat - initial_lat) * EARTH_RADIUS_M / 1000
    est_e = np.radians(est_lon - initial_lon) * EARTH_RADIUS_M * np.cos(np.radians(initial_lat)) / 1000

    fig, (ax_map, ax_err) = plt.subplots(1, 2, figsize=(14, 6.5), constrained_layout=True)
    lo, hi = np.nanpercentile(continued, [3, 97])
    image = ax_map.imshow(
        continued, origin="lower",
        extent=[map_e[0], map_e[-1], map_n[0], map_n[-1]],
        cmap="RdBu_r", vmin=lo, vmax=hi, interpolation="nearest", aspect="equal",
    )
    ax_map.plot(truth_e, truth_n, color="black", linewidth=2.3, label="Simulated truth (score only)")
    ax_map.plot(ins_e, ins_n, color="#f28e2b", linewidth=1.8, label="INS-only")
    ax_map.plot(est_e, est_n, color="#00a6a6", linewidth=2.0, label="Magnetic map matcher")
    ax_map.scatter([0], [0], marker="*", s=160, color="#ffe600", edgecolor="black",
                   zorder=5, label="Single initial fix")
    ax_map.set_title("Track over checked-in magnetic anomaly map")
    ax_map.set_xlabel("East from initial fix (km)")
    ax_map.set_ylabel("North from initial fix (km)")
    ax_map.legend(loc="best", fontsize=8)
    cb = fig.colorbar(image, ax=ax_map, shrink=0.8)
    cb.set_label("Map anomaly (nT; display clipped to 3rd–97th percentiles)")

    sec = np.arange(n)
    ax_err.plot(sec, ins_error, color="#f28e2b", label="INS-only error")
    ax_err.plot(sec, nav_error, color="#00a6a6", label="Magnetic matcher error")
    ax_err.set_title("Error against hidden simulated truth")
    ax_err.set_xlabel("Elapsed time after initial fix (s)")
    ax_err.set_ylabel("Horizontal position error (m)")
    ax_err.grid(True, alpha=0.25)
    ax_err.legend(loc="best")
    reduction = 100 * (1 - nav_error[-1] / ins_error[-1])
    fig.suptitle(
        "SYNTHETIC GPS-DENIED SCENARIO — REAL MAP, NOT REAL FLIGHT\n"
        f"Perth_800 | 240 s | 0.8/−0.5 m/s imposed INS drift | simulated 5 nT noise | "
        f"terminal {ins_error[-1]:.1f}→{nav_error[-1]:.1f} m ({reduction:.1f}% lower) | "
        f"IGRF converged={convergence['core_iteration_converged']} | {matcher}",
        fontsize=11,
    )
    out = root / "results" / "synthetic" / "gps_denied_scenario.png"
    out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out, dpi=170)
    print(f"Saved {out}")
    print(f"Synthetic terminal errors: INS {ins_error[-1]:.1f} m; matcher {nav_error[-1]:.1f} m")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
