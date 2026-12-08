#!/usr/bin/env python3
"""Repeatable synthetic comparison: INS dead reckoning vs the magnetic matcher.

Truth is created only to synthesize magnetic observations and score outputs. It is
never passed to gps_denied_mag_nav. This is a software simulation, not flight data.
"""
from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path

import numpy as np
import ppigrf

from run_full_test_suite import MapGrid, continued_map, gps_denied_mag_nav
from src.config import EARTH_RADIUS_M
from src.datalib import load_map

CASES = [
    {"name": "low_drift_clean", "drift_n_mps": 0.4, "drift_e_mps": -0.2, "noise_sigma_nT": 0.0},
    {"name": "moderate_drift_clean", "drift_n_mps": 0.8, "drift_e_mps": -0.5, "noise_sigma_nT": 0.0},
    {"name": "higher_drift_clean", "drift_n_mps": 1.5, "drift_e_mps": 0.8, "noise_sigma_nT": 0.0},
    {"name": "moderate_drift_5nT", "drift_n_mps": 0.8, "drift_e_mps": -0.5, "noise_sigma_nT": 5.0},
    {"name": "moderate_drift_20nT", "drift_n_mps": 0.8, "drift_e_mps": -0.5, "noise_sigma_nT": 20.0},
    {"name": "fast_drift_10nT", "drift_n_mps": 2.0, "drift_e_mps": -1.0, "noise_sigma_nT": 10.0},
]
N_SAMPLES = 240
DATE = datetime(2020, 7, 2)
SEED = 202


def distance_m(lat, lon, truth_lat, truth_lon, ref_lat):
    north = np.radians(np.asarray(lat) - truth_lat) * EARTH_RADIUS_M
    east = np.radians(np.asarray(lon) - truth_lon) * EARTH_RADIUS_M * np.cos(np.radians(ref_lat))
    return np.hypot(north, east)


def _map_trial(data_dir: Path, truth_map: str, nav_map: str, seed: int) -> dict:
    """Run one controlled same-map or wrong-map case with fixed drift/noise."""
    truth_values, truth_y, truth_x, flight_alt = load_map(data_dir, truth_map)
    nav_values, nav_y, nav_x, nav_alt = load_map(data_dir, nav_map)
    truth_grid = MapGrid(truth_y, truth_x,
                         continued_map(truth_values, truth_y, truth_x, 0.0))
    nav_grid = MapGrid(nav_y, nav_x,
                       continued_map(nav_values, nav_y, nav_x, flight_alt - nav_alt))
    initial_lat = float(truth_y[len(truth_y) // 2])
    initial_lon = float(truth_x[len(truth_x) // 2])
    t = np.arange(N_SAMPLES, dtype=float)
    truth_lat = initial_lat + np.degrees(
        (22 * t + 180 * np.sin(t / 28)) / EARTH_RADIUS_M
    )
    truth_lon = initial_lon + np.degrees(
        (28 * t + 220 * np.sin(t / 37)) /
        (EARTH_RADIUS_M * np.cos(np.radians(initial_lat)))
    )
    anomaly = np.array([
        truth_grid.point(lat, lon) for lat, lon in zip(truth_lat, truth_lon)
    ])
    if not np.isfinite(anomaly).all():
        raise ValueError(f"synthetic trajectory leaves {truth_map}")
    be, bn, bu = ppigrf.igrf(
        truth_lon, truth_lat, np.full(N_SAMPLES, flight_alt / 1000.0), DATE
    )
    raw_total = (anomaly + np.sqrt(be ** 2 + bn ** 2 + bu ** 2).reshape(-1)
                 + np.random.default_rng(seed).normal(0.0, 10.0, N_SAMPLES))
    ins_lat = truth_lat + np.degrees(0.8 * t / EARTH_RADIUS_M)
    ins_lon = truth_lon + np.degrees(
        -0.5 * t / (EARTH_RADIUS_M * np.cos(np.radians(initial_lat)))
    )
    est_lat, est_lon, matcher, _, convergence = gps_denied_mag_nav(
        raw_total, np.zeros(N_SAMPLES), np.full(N_SAMPLES, flight_alt),
        ins_lat, ins_lon, initial_lat, initial_lon, nav_grid,
        np.arange(N_SAMPLES), DATE,
    )
    ins_error = distance_m(ins_lat, ins_lon, truth_lat, truth_lon, initial_lat)
    nav_error = distance_m(est_lat, est_lon, truth_lat, truth_lon, initial_lat)
    return {
        "truth_map": truth_map,
        "navigation_map": nav_map,
        "flight_altitude_m": float(flight_alt),
        "noise_sigma_nT": 10.0,
        "ins_terminal_error_m": float(ins_error[-1]),
        "matcher_terminal_error_m": float(nav_error[-1]),
        "ins_cep95_m": float(np.percentile(ins_error, 95)),
        "matcher_cep95_m": float(np.percentile(nav_error, 95)),
        "terminal_error_reduction_percent": float(
            100.0 * (1.0 - nav_error[-1] / max(ins_error[-1], 1e-9))
        ),
        "matcher": matcher,
        "candidate_track_max_disagreement_m": convergence["candidate_track_max_disagreement_m"],
        "near_best_candidate_count": convergence["near_best_candidate_count"],
        "magnetic_aiding_fallback_to_ins": convergence["magnetic_aiding_fallback_to_ins"],
        "core_iteration_converged": bool(convergence["core_iteration_converged"]),
        "core_position_update_max_m": convergence["core_position_update_max_m"],
    }


def run_benchmark(data_dir: Path | None = None) -> dict:
    data_dir = data_dir or Path(__file__).resolve().parent / "data"
    grid, map_lat, map_lon, map_alt = load_map(data_dir, "Perth_800")
    map_grid = MapGrid(map_lat, map_lon, continued_map(grid, map_lat, map_lon, 0.0))
    initial_lat = float(map_lat[len(map_lat) // 2])
    initial_lon = float(map_lon[len(map_lon) // 2])
    t = np.arange(N_SAMPLES, dtype=float)
    truth_lat = initial_lat + np.degrees(
        (22 * t + 180 * np.sin(t / 28)) / EARTH_RADIUS_M
    )
    truth_lon = initial_lon + np.degrees(
        (28 * t + 220 * np.sin(t / 37)) /
        (EARTH_RADIUS_M * np.cos(np.radians(initial_lat)))
    )
    anomaly = np.array([
        map_grid.point(lat, lon) for lat, lon in zip(truth_lat, truth_lon)
    ])
    if not np.isfinite(anomaly).all():
        raise ValueError("synthetic trajectory leaves the checked-in magnetic map")

    be, bn, bu = ppigrf.igrf(
        truth_lon, truth_lat, np.full(N_SAMPLES, map_alt / 1000.0), DATE
    )
    core_total = np.sqrt(be ** 2 + bn ** 2 + bu ** 2).reshape(-1)
    rows = []
    for i, case in enumerate(CASES):
        ins_lat = truth_lat + np.degrees(
            case["drift_n_mps"] * t / EARTH_RADIUS_M
        )
        ins_lon = truth_lon + np.degrees(
            case["drift_e_mps"] * t /
            (EARTH_RADIUS_M * np.cos(np.radians(initial_lat)))
        )
        noise = np.random.default_rng(SEED + i).normal(
            0.0, case["noise_sigma_nT"], N_SAMPLES
        )
        raw_total = anomaly + core_total + noise
        # The only absolute position given to the navigator is the initial fix.
        est_lat, est_lon, matcher, _, convergence = gps_denied_mag_nav(
            raw_total, np.zeros(N_SAMPLES), np.full(N_SAMPLES, map_alt),
            ins_lat, ins_lon, initial_lat, initial_lon, map_grid,
            np.arange(N_SAMPLES), DATE,
        )
        ins_error = distance_m(ins_lat, ins_lon, truth_lat, truth_lon, initial_lat)
        nav_error = distance_m(est_lat, est_lon, truth_lat, truth_lon, initial_lat)
        end_gain = 100.0 * (1.0 - nav_error[-1] / max(ins_error[-1], 1e-9))
        rows.append({
            **case,
            "samples": N_SAMPLES,
            "duration_s": N_SAMPLES - 1,
            "ins_terminal_error_m": float(ins_error[-1]),
            "matcher_terminal_error_m": float(nav_error[-1]),
            "ins_cep50_m": float(np.percentile(ins_error, 50)),
            "matcher_cep50_m": float(np.percentile(nav_error, 50)),
            "ins_cep95_m": float(np.percentile(ins_error, 95)),
            "matcher_cep95_m": float(np.percentile(nav_error, 95)),
            "terminal_error_reduction_percent": float(end_gain),
            "matcher": matcher,
            "candidate_track_max_disagreement_m": convergence["candidate_track_max_disagreement_m"],
            "near_best_candidate_count": convergence["near_best_candidate_count"],
            "magnetic_aiding_fallback_to_ins": convergence["magnetic_aiding_fallback_to_ins"],
            "core_iteration_converged": bool(convergence["core_iteration_converged"]),
            "core_position_update_max_m": convergence["core_position_update_max_m"],
        })

    map_sweep = [
        _map_trial(data_dir, name, name, SEED + 500 + i)
        for i, name in enumerate(("Eastern_395", "Eastern_drape", "Perth_800",
                                  "Renfrew_555", "Renfrew_drape"))
    ]
    map_mismatch = [
        _map_trial(data_dir, truth_name, nav_name, SEED + 600 + i)
        for i, (truth_name, nav_name) in enumerate((
            ("Eastern_395", "Eastern_drape"),
            ("Eastern_drape", "Eastern_395"),
            ("Renfrew_555", "Renfrew_drape"),
            ("Renfrew_drape", "Renfrew_555"),
        ))
    ]
    return {
        "title": "Synthetic GPS-denied map-matching comparison",
        "status": "synthetic_only_not_flight_validation",
        "map": "Perth_800",
        "sample_rate_hz": 1.0,
        "initialization": "one exact initial position fix; no subsequent GPS input",
        "date": DATE.date().isoformat(),
        "samples_per_case": N_SAMPLES,
        "cases": rows,
        "same_map_sweep": map_sweep,
        "wrong_map_stress": map_mismatch,
        "methodology": {
            "baseline": "INS-only dead-reckoned position track",
            "candidate": "repository magnetic-map sequence matcher with iterative IGRF",
            "synthetic_observation": "map anomaly at hidden truth + IGRF total field + seeded zero-mean Gaussian noise",
            "truth_usage": "test harness synthesizes observations and scores output; never passed to estimator",
            "limitations": [
                "one route geometry per map asset; these are not independent real-flight paths",
                "most cases sample the same map used by the estimator; wrong-map stress is limited to four paired assets",
                "no aircraft compensation residuals, real magnetometer noise, or measured INS error process",
                "offline batch estimator; not real-time",
                "cannot establish real-flight accuracy or compare directly to another project's flight metrics",
            ],
        },
    }


def main() -> int:
    report = run_benchmark()
    out_dir = Path(__file__).resolve().parent / "results" / "synthetic"
    out_dir.mkdir(parents=True, exist_ok=True)
    path = out_dir / "gps_denied_benchmark.json"
    path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    markdown = [
        "# Synthetic GPS-denied benchmark (not flight validation)", "",
        "Reproduce with `python run_synthetic_gps_denied_benchmark.py` from `kalpa-ayaskant/code`.",
        "One 240-second synthetic route on Perth_800; one exact initial fix; no subsequent GPS is passed to the estimator.",
        "The truth track is used only in this harness to synthesize observations and score outputs.",
        "The six drift/noise cases use Perth_800 as both measurement source and estimator map, ideal IGRF, and seeded Gaussian noise.",
        "INS-only is the no-magnetic-aiding baseline. Percent reduction is the terminal error reduction relative to that baseline.", "",
        "| Case | Noise sigma (nT) | INS end (m) | Output end (m) | CEP95 INS / output (m) | Terminal reduction | Mode |",
        "|---|---:|---:|---:|---:|---:|---|",
    ]
    for row in report["cases"]:
        markdown.append(
            f"| {row['name']} | {row['noise_sigma_nT']:.0f} | "
            f"{row['ins_terminal_error_m']:.1f} | {row['matcher_terminal_error_m']:.1f} | "
            f"{row['ins_cep95_m']:.1f} / {row['matcher_cep95_m']:.1f} | "
            f"{row['terminal_error_reduction_percent']:.1f}% | "
            f"{'INS fallback' if row['magnetic_aiding_fallback_to_ins'] else 'magnetic aided'} |"
        )
    markdown += [
        "", "## Same-map sweep across packaged maps",
        "Each trial uses the same synthetic route shape, 0.8/-0.5 m/s INS drift, and 10 nT noise; the listed map supplies both the synthetic measurement and estimator map.",
        "| Map | INS end (m) | Output end (m) | CEP95 INS / output (m) | Terminal reduction | Mode |",
        "|---|---:|---:|---:|---:|---|",
    ]
    for row in report["same_map_sweep"]:
        markdown.append(
            f"| {row['truth_map']} | {row['ins_terminal_error_m']:.1f} | "
            f"{row['matcher_terminal_error_m']:.1f} | "
            f"{row['ins_cep95_m']:.1f} / {row['matcher_cep95_m']:.1f} | "
            f"{row['terminal_error_reduction_percent']:.1f}% | "
            f"{'INS fallback' if row['magnetic_aiding_fallback_to_ins'] else 'magnetic aided'} |"
        )
    markdown += [
        "", "## Wrong-map stress (simulated)",
        "The measurement field is generated from the truth map but navigation uses the paired wrong map, continued to the simulated flight altitude.",
        "| Truth map → nav map | INS end (m) | Output end (m) | CEP95 INS / output (m) | Terminal reduction | Mode |",
        "|---|---:|---:|---:|---:|---|",
    ]
    for row in report["wrong_map_stress"]:
        markdown.append(
            f"| {row['truth_map']} → {row['navigation_map']} | "
            f"{row['ins_terminal_error_m']:.1f} | {row['matcher_terminal_error_m']:.1f} | "
            f"{row['ins_cep95_m']:.1f} / {row['matcher_cep95_m']:.1f} | "
            f"{row['terminal_error_reduction_percent']:.1f}% | "
            f"{'INS fallback' if row['magnetic_aiding_fallback_to_ins'] else 'magnetic aided'} |"
        )
    markdown += ["", "Synthetic-only: this limited benchmark is not measured aircraft performance or a prediction of real-flight accuracy. The heuristic gate rejected one wrong-map case here, but it is not a certified protection level and cannot detect every shared wrong-map hypothesis."]
    (out_dir / "GPS_DENIED_BENCHMARK.md").write_text("\n".join(markdown) + "\n", encoding="utf-8")
    print("case                       noise   INS end   MagNav end   CEP95 INS/MagNav   end reduction")
    for row in report["cases"]:
        print(f"{row['name']:<26s} {row['noise_sigma_nT']:>5.0f} nT "
              f"{row['ins_terminal_error_m']:>8.1f} m {row['matcher_terminal_error_m']:>9.1f} m "
              f"{row['ins_cep95_m']:>6.1f}/{row['matcher_cep95_m']:<6.1f} m "
              f"{row['terminal_error_reduction_percent']:>8.1f}%")
    print("\nSame-map asset sweep (10 nT):")
    for row in report["same_map_sweep"]:
        print(f"  {row['truth_map']:<16s} INS {row['ins_terminal_error_m']:>7.1f} m "
              f"matcher {row['matcher_terminal_error_m']:>7.1f} m "
              f"CEP95 {row['ins_cep95_m']:>6.1f}/{row['matcher_cep95_m']:<6.1f} m")
    print("\nWrong-map stress:")
    for row in report["wrong_map_stress"]:
        print(f"  {row['truth_map']} -> {row['navigation_map']}: "
              f"INS {row['ins_terminal_error_m']:.1f} m, "
              f"matcher {row['matcher_terminal_error_m']:.1f} m, "
              f"reduction {row['terminal_error_reduction_percent']:.1f}%")
    print(f"\nSynthetic-only report: {path.relative_to(Path(__file__).resolve().parent)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
