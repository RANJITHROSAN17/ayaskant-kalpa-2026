#!/usr/bin/env python3
"""Reproducible synthetic benchmark for the causal real-time navigator.

This is not flight validation. Observations are synthesized from the checked-in
Perth_800 map; the navigator receives no truth or future samples.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import time

import numpy as np

from src.config import DATA_DIR, RESULTS_DIR
from src.datalib import load_map
from src.magnav import AnomalyMap
from src.realtime import RealtimeConfig, RealtimeNavigator
from src.scenario import ScenarioConfig, SyntheticScenario, horizontal_error_m

CASES = (
    {"name": "nominal_5nt", "attack": "none", "noise_sigma_nt": 5.0},
    {"name": "jamming_5nt", "attack": "jamming", "noise_sigma_nt": 5.0},
    {"name": "jamming_20nt", "attack": "jamming", "noise_sigma_nt": 20.0},
    {"name": "static_spoof_5nt", "attack": "static", "noise_sigma_nt": 5.0},
)


def run_case(amap, initial_lat, initial_lon, altitude, case, duration_s):
    scenario = SyntheticScenario(
        amap, initial_lat, initial_lon, altitude,
        ScenarioConfig(
            duration_s=duration_s, noise_sigma_nt=case["noise_sigma_nt"],
            attack=case["attack"], attack_start_s=30.0,
        ),
    )
    navigator = RealtimeNavigator(
        amap, initial_lat, initial_lon, "Perth_800",
        RealtimeConfig(
            rejuvenation_fraction=0.01, rejuvenation_sigma_m=300.0,
            measurement_sigma_nt=max(2.0, case["noise_sigma_nt"]),
        ),
    )
    output_errors, ins_errors, uncertainty, covered, update_ms = [], [], [], [], []
    sources: dict[str, int] = {}
    first_rejection_s = None
    for index in range(scenario.count):
        sample, truth = scenario.sample(index)
        started = time.perf_counter()
        estimate = navigator.update(sample)
        update_ms.append((time.perf_counter() - started) * 1000.0)
        error = horizontal_error_m(
            estimate.latitude_deg, estimate.longitude_deg,
            truth["latitude_deg"], truth["longitude_deg"],
        )
        ins_error = horizontal_error_m(
            sample.ins_lat_deg, sample.ins_lon_deg,
            truth["latitude_deg"], truth["longitude_deg"],
        )
        output_errors.append(error)
        ins_errors.append(ins_error)
        uncertainty.append(estimate.horizontal_uncertainty_m)
        covered.append(error <= estimate.horizontal_uncertainty_m)
        sources[estimate.source] = sources.get(estimate.source, 0) + 1
        if first_rejection_s is None and estimate.integrity["status"] == "REJECTED_SUSPECT":
            first_rejection_s = estimate.timestamp_s
    errors = np.asarray(output_errors)
    baseline = np.asarray(ins_errors)
    post_warmup = errors[30:]
    baseline_post = baseline[30:]
    endpoint_reduction = 100.0 * (baseline[-1] - errors[-1]) / max(baseline[-1], 1e-9)
    return {
        "name": case["name"], "attack": case["attack"],
        "noise_sigma_nt": case["noise_sigma_nt"], "samples": scenario.count,
        "ins_terminal_error_m": round(float(baseline[-1]), 3),
        "output_terminal_error_m": round(float(errors[-1]), 3),
        "terminal_error_reduction_percent": round(float(endpoint_reduction), 3),
        "output_cep50_m": round(float(np.percentile(post_warmup, 50)), 3),
        "output_cep95_m": round(float(np.percentile(post_warmup, 95)), 3),
        "ins_cep95_m": round(float(np.percentile(baseline_post, 95)), 3),
        "mean_update_ms": round(float(np.mean(update_ms)), 3),
        "p95_update_ms": round(float(np.percentile(update_ms, 95)), 3),
        "source_sample_counts": sources,
        "heuristic_uncertainty_coverage_fraction": round(float(np.mean(covered[30:])), 4),
        "first_gnss_rejection_s": first_rejection_s,
        "static_spoof_detection_latency_s": (
            round(first_rejection_s - 30.0, 3)
            if case["attack"] == "static" and first_rejection_s is not None else None
        ),
    }


def write_report(results, output_dir: Path, duration_s: float) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    payload = {
        "title": "Ayaskant causal real-time synthetic benchmark",
        "status": "synthetic_only_not_flight_validation",
        "map": "Perth_800",
        "initialization": "one exact initial fix; no subsequent GPS passed to magnetic navigator",
        "duration_s": duration_s,
        "sample_rate_hz": 1.0,
        "cases": results,
        "limitations": [
            "Synthetic route, INS drift and sensor noise; not measured aircraft data.",
            "Heuristic uncertainty coverage is not calibrated integrity coverage.",
            "The current implementation is experimental advisory software, not certified navigation.",
        ],
    }
    (output_dir / "realtime_benchmark.json").write_text(
        json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    lines = [
        "# Causal real-time synthetic benchmark", "",
        "**Not flight validation.** Observations are generated from `Perth_800`; truth is used only by the scenario generator and scorer.",
        "The navigator receives one initial fix and then current/past INS, magnetic, altitude and optional GNSS samples.", "",
        "| Case | INS end (m) | Output end (m) | Reduction | Output CEP95 (m) | Mean update (ms) | Sources |",
        "|---|---:|---:|---:|---:|---:|---|",
    ]
    for result in results:
        lines.append(
            f"| {result['name']} | {result['ins_terminal_error_m']:.1f} | "
            f"{result['output_terminal_error_m']:.1f} | {result['terminal_error_reduction_percent']:.1f}% | "
            f"{result['output_cep95_m']:.1f} | {result['mean_update_ms']:.1f} | "
            f"{', '.join(f'{k}:{v}' for k, v in result['source_sample_counts'].items())} |")
    lines += [
        "", "Uncertainty values and their empirical coverage are uncalibrated engineering heuristics. "
        "A lower endpoint error does not establish operational integrity or general aircraft performance.", "",
        "Reproduce with `python run_realtime_benchmark.py` from `kalpa-ayaskant/code`.",
    ]
    (output_dir / "REALTIME_BENCHMARK.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--duration", type=float, default=240.0)
    parser.add_argument("--output-dir", type=Path, default=RESULTS_DIR / "realtime")
    args = parser.parse_args()
    if args.duration < 60:
        parser.error("duration must be at least 60 seconds")
    grid, lat, lon, altitude = load_map(DATA_DIR, "Perth_800")
    amap = AnomalyMap(lat, lon, grid)
    initial_lat = float((lat[0] + lat[-1]) / 2)
    initial_lon = float((lon[0] + lon[-1]) / 2)
    results = []
    for case in CASES:
        print(f"Running {case['name']}...", flush=True)
        results.append(run_case(amap, initial_lat, initial_lon, altitude, case, args.duration))
    write_report(results, args.output_dir, args.duration)
    print(json.dumps(results, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
