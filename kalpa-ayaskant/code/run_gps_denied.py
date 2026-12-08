#!/usr/bin/env python3
"""Run the project's GPS-denied magnetic map matcher from a 1 Hz CSV.

This is a post-initial-fix, offline estimator. It deliberately accepts no truth/GPS
reference track. See GPS_DENIED_VALIDATION.md for assumptions and evidence limits.
"""
from __future__ import annotations

import argparse
import json
from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd

from run_full_test_suite import MapGrid, continued_map, gps_denied_mag_nav
from src.config import EARTH_RADIUS_M
from src.datalib import load_map as _load_map

REQUIRED_COLUMNS = (
    "raw_total_nT", "diurnal_nT", "altitude_m", "ins_lat_deg", "ins_lon_deg"
)
MAPS = ("Eastern_395", "Eastern_drape", "Perth_800", "Renfrew_555", "Renfrew_drape")


def estimate_csv(input_path: Path, output_path: Path, map_name: str,
                 initial_lat: float, initial_lon: float, date: datetime,
                 data_dir: Path, max_core_iterations: int = 3,
                 convergence_m: float = 25.0) -> dict:
    """Estimate one track and write estimate CSV plus JSON diagnostics sidecar."""
    frame = pd.read_csv(input_path)
    missing = sorted(set(REQUIRED_COLUMNS) - set(frame.columns))
    if missing:
        raise ValueError(f"input CSV missing required columns: {', '.join(missing)}")
    if len(frame) < 180:
        raise ValueError("at least 180 one-second samples are required for map matching")
    values = frame.loc[:, REQUIRED_COLUMNS].to_numpy(dtype=float)
    if not np.isfinite(values).all():
        raise ValueError("required input columns must contain only finite values")
    if not (-90.0 <= initial_lat <= 90.0 and -180.0 <= initial_lon <= 180.0):
        raise ValueError("initial latitude/longitude are outside valid degree ranges")
    if not (values[:, 2].min() > -1000 and values[:, 2].max() < 30_000):
        raise ValueError("altitude_m values are outside supported physical bounds")
    if np.any(np.abs(values[:, 3]) > 90) or np.any(np.abs(values[:, 4]) > 180):
        raise ValueError("INS latitude/longitude values are outside valid degree ranges")

    raw, diurnal, altitude, ins_lat, ins_lon = values.T
    first_fix_error_m = np.hypot(
        np.radians(ins_lat[0] - initial_lat) * EARTH_RADIUS_M,
        np.radians(ins_lon[0] - initial_lon) * EARTH_RADIUS_M * np.cos(np.radians(initial_lat)),
    )
    if first_fix_error_m > 10.0:
        raise ValueError(
            "first INS sample must be close to the supplied initial fix "
            f"(separation is {first_fix_error_m:.1f} m; maximum is 10 m)"
        )
    # Use the supplied fix as the exact origin while preserving relative INS motion.
    ins_lat = ins_lat + (initial_lat - ins_lat[0])
    ins_lon = ins_lon + (initial_lon - ins_lon[0])
    map_values, map_lat, map_lon, map_alt = _load_map(data_dir, map_name)
    dz = float(np.median(altitude) - map_alt)
    continued = continued_map(map_values, map_lat, map_lon, dz)
    amap = MapGrid(map_lat, map_lon, continued)
    hz = np.arange(len(frame), dtype=int)

    est_lat, est_lon, matcher, anomaly, diagnostics = gps_denied_mag_nav(
        raw, diurnal, altitude, ins_lat, ins_lon,
        float(initial_lat), float(initial_lon), amap, hz, date,
        max_core_iterations=max_core_iterations,
        convergence_m=convergence_m,
    )
    est_lat, est_lon, anomaly = map(lambda x: np.asarray(x, dtype=float),
                                    (est_lat, est_lon, anomaly))
    if (est_lat.shape != (len(frame),) or est_lon.shape != (len(frame),)
            or anomaly.shape != (len(frame),)
            or not (np.isfinite(est_lat).all() and np.isfinite(est_lon).all()
                    and np.isfinite(anomaly).all())):
        raise RuntimeError("navigator returned invalid or non-finite output arrays")
    result = pd.DataFrame({
        "sample": hz,
        "elapsed_s": hz.astype(float),
        "ins_lat_deg": ins_lat,
        "ins_lon_deg": ins_lon,
        "estimated_lat_deg": est_lat,
        "estimated_lon_deg": est_lon,
        "anomaly_nT": anomaly,
    })
    output_path.parent.mkdir(parents=True, exist_ok=True)
    result.to_csv(output_path, index=False)
    report = {
        "status": "experimental_estimate",
        "navigation_mode": "ins_only_ambiguity_fallback" if diagnostics.get(
            "magnetic_aiding_fallback_to_ins", False) else "magnetic_aided_experimental",
        "gps_denied_after_initial_fix": True,
        "cold_start_supported": False,
        "input_csv": str(input_path),
        "output_csv": str(output_path),
        "sample_count": int(len(frame)),
        "sample_rate_hz": 1.0,
        "map": map_name,
        "map_altitude_m": float(map_alt),
        "median_flight_altitude_m": float(np.median(altitude)),
        "altitude_continuation_m": dz,
        "initial_fix_lat_deg": float(initial_lat),
        "initial_fix_lon_deg": float(initial_lon),
        "input_first_ins_fix_offset_m": float(first_fix_error_m),
        "date": date.isoformat(),
        "matcher": matcher,
        **diagnostics,
        "real_flight_validation": False,
        "limitations": [
            "Offline sequence matcher; not a real-time or causal navigation output.",
            "Requires one externally supplied initial position fix.",
            "Estimator quality depends on map coverage, map/sensor compatibility, INS, and magnetic conditions.",
            "A synthetic or software test is not operational flight validation.",
        ],
    }
    sidecar = output_path.with_suffix(output_path.suffix + ".diagnostics.json")
    sidecar.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    return report


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input_csv", type=Path, help="1 Hz, preprocessed magnetic/INS CSV")
    parser.add_argument("--output", type=Path, required=True, help="estimated track CSV path")
    parser.add_argument("--map", choices=MAPS, required=True, dest="map_name")
    parser.add_argument("--initial-lat", type=float, required=True, help="declared initial fix latitude, degrees")
    parser.add_argument("--initial-lon", type=float, required=True, help="declared initial fix longitude, degrees")
    parser.add_argument("--date", required=True, help="measurement date, YYYY-MM-DD")
    parser.add_argument("--data-dir", type=Path, default=Path(__file__).resolve().parent / "data")
    parser.add_argument("--max-core-iterations", type=int, default=3)
    parser.add_argument("--convergence-m", type=float, default=25.0)
    parser.add_argument("--require-convergence", action="store_true",
                        help="return exit status 2 unless IGRF iteration meets threshold")
    args = parser.parse_args(argv)
    if args.max_core_iterations < 1:
        parser.error("--max-core-iterations must be at least 1")
    if args.convergence_m <= 0:
        parser.error("--convergence-m must be positive")
    try:
        date = datetime.strptime(args.date, "%Y-%m-%d")
        report = estimate_csv(args.input_csv, args.output, args.map_name,
                              args.initial_lat, args.initial_lon, date,
                              args.data_dir, args.max_core_iterations,
                              args.convergence_m)
    except (ValueError, FileNotFoundError, OSError, RuntimeError) as exc:
        parser.error(str(exc))
    print(json.dumps(report, indent=2))
    if args.require_convergence and not report["core_iteration_converged"]:
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
