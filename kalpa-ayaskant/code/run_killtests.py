#!/usr/bin/env python3
"""Kill-test runner — gates the go/no-go decision (docs/00-worth-assessment.md).

    # smoke-test the whole harness TODAY, no data needed:
    python run_killtests.py --test all --synthetic

    # the real gates (after data download):
    python run_killtests.py --test a --flight Flt1002                  # Test A (self-map mode)
    python run_killtests.py --test a --flight Flt1002 --map data/maps/ottawa.csv
    python run_killtests.py --test b --flight Flt1002 --map data/maps/ottawa.csv
    python run_killtests.py --test c --flight Flt1002 --map data/maps/ottawa.csv

Exit code 0 = all evaluated tests PASS; 1 = a real-data test failed its gate.
"""
from __future__ import annotations

import argparse
import sys

import numpy as np

from src.config import FLIGHT_DIR, MAP_DIR
from src.killtests import make_synthetic_world, test_a, test_b, test_c, write_report
from src.magnav import AnomalyMap


def load_map(path: str | None):
    if path:
        return AnomalyMap.from_csv(path)
    # convenience: look for any map CSV in data/maps
    if MAP_DIR.exists():
        cands = sorted(MAP_DIR.glob("*.csv"))
        if cands:
            print(f"[map] using {cands[0]}")
            return AnomalyMap.from_csv(cands[0])
    return None


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--test", choices=["a", "b", "c", "all"], default="all")
    ap.add_argument("--flight", default="Flt1002")
    ap.add_argument("--map", default=None, help="anomaly map CSV (lat,lon,value)")
    ap.add_argument("--synthetic", action="store_true",
                    help="synthetic world — SMOKE TEST ONLY, not evidence")
    ap.add_argument("--seed", type=int, default=0)
    args = ap.parse_args()

    tests = {"a": ["a"], "b": ["b"], "c": ["c"], "all": ["a", "b", "c"]}[args.test]

    if args.synthetic:
        print("⚠️  SYNTHETIC SMOKE TEST — verifies harness logic only. NOT evidence.\n")
        flight, amap, extras = make_synthetic_world(seed=args.seed)
        print(f"[synthetic] {len(flight)} samples, interference std "
              f"{extras['interference_std']:.1f} nT")
    else:
        from src.data import load_flight
        try:
            flight = load_flight(args.flight)
        except FileNotFoundError as e:
            print(f"[missing data] {e}\nRun with --synthetic to smoke-test the harness first.")
            sys.exit(2)
        amap = load_map(args.map)
        if amap is None and {"a", "b", "c"} & set(tests) != {"a"}:
            print("[map] none supplied/found — Test A will use self-map mode; "
                  "Tests B/C need --map (MagNav.jl region map or EMAG2v3 crop).")
            if args.test in ("b", "c"):
                sys.exit(2)

    results = []
    if "a" in tests:
        print("=== TEST A — signal existence ===")
        r = test_a(flight, amap, synthetic=args.synthetic)
        results.append(r)
        for k, v in r.items():
            print(f"  {k}: {v}")
    if "b" in tests:
        print("\n=== TEST B — slow-ramp spoof: INS auditor vs mag auditor ===")
        r = test_b(flight, amap, synthetic=args.synthetic)
        results.append(r)
        for k, v in r.items():
            print(f"  {k}: {v}")
    if "c" in tests:
        print("\n=== TEST C — sensor tier (stinger vs in-cabin) ===")
        r = test_c(flight, amap, synthetic=args.synthetic)
        results.append(r)
        for k, v in r.items():
            print(f"  {k}: {v}")

    write_report(results)

    real = [r for r in results if r.get("pass") is not None]
    if real:
        failed = [r["test"] for r in real if not r["pass"]]
        print("\n=== GATE RESULT ===")
        print("ALL PASS ✅" if not failed else f"FAILED: {failed} — see report")
        sys.exit(1 if failed else 0)
    print("\n(smoke test complete — rerun without --synthetic for real gates)")


if __name__ == "__main__":
    main()
