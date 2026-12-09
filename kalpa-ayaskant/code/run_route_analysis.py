#!/usr/bin/env python3
"""Analyze magnetic-map availability along a proposed route.

Input CSV must contain latitude_deg and longitude_deg columns. The output is an
experimental planning aid, never a flight approval.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import pandas as pd

from src.config import DATA_DIR
from src.datalib import load_map
from src.magnav import AnomalyMap
from src.route import RouteAnalysisConfig, analyze_route, route_geojson


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("route_csv", type=Path)
    parser.add_argument("--map", default="Perth_800")
    parser.add_argument("--data-dir", type=Path, default=DATA_DIR)
    parser.add_argument("--output", type=Path, required=True, help="JSON report path")
    parser.add_argument("--geojson", type=Path, help="optional GeoJSON output path")
    parser.add_argument("--corridor-half-width-m", type=float, default=500.0)
    args = parser.parse_args(argv)
    try:
        frame = pd.read_csv(args.route_csv)
        required = {"latitude_deg", "longitude_deg"}
        if not required.issubset(frame.columns):
            raise ValueError("route CSV must contain latitude_deg and longitude_deg")
        values = frame.loc[:, ["latitude_deg", "longitude_deg"]].to_numpy(float)
        grid, lat, lon, _ = load_map(args.data_dir, args.map)
        result = analyze_route(
            AnomalyMap(lat, lon, grid), values[:, 0], values[:, 1],
            RouteAnalysisConfig(corridor_half_width_m=args.corridor_half_width_m),
        )
        result["map"] = args.map
        result["input_csv"] = str(args.route_csv)
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
        if args.geojson:
            args.geojson.parent.mkdir(parents=True, exist_ok=True)
            args.geojson.write_text(json.dumps(route_geojson(result), indent=2) + "\n", encoding="utf-8")
    except (ValueError, OSError, FileNotFoundError) as exc:
        parser.error(str(exc))
    print(json.dumps({k: v for k, v in result.items() if k != "points"}, indent=2))
    return 0 if result["status"] == "POTENTIALLY_AVAILABLE" else 2


if __name__ == "__main__":
    raise SystemExit(main())
