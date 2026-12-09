"""Pre-flight magnetic route availability analysis (experimental).

This is a planning aid, not an approval to fly. It reports map coverage and
magnetic information along a proposed route so operators can identify corridors
where magnetic aiding is unlikely to help.
"""
from __future__ import annotations

from dataclasses import dataclass
import math
from typing import Any

import numpy as np

from .config import EARTH_RADIUS_M
from .magnav import AnomalyMap


@dataclass(frozen=True)
class RouteAnalysisConfig:
    corridor_half_width_m: float = 500.0
    cross_track_samples: int = 7
    gradient_step_m: float = 200.0
    min_gradient_nt_per_m: float = 0.00025
    min_available_fraction: float = 0.80

    def __post_init__(self) -> None:
        if self.corridor_half_width_m <= 0 or self.cross_track_samples < 3:
            raise ValueError("corridor width must be positive and cross_track_samples at least 3")
        if self.gradient_step_m <= 0 or not 0 < self.min_available_fraction <= 1:
            raise ValueError("invalid gradient or availability threshold")


def _sample(amap: AnomalyMap, lat: float, lon: float) -> float:
    return amap.sample(lat, lon)


def _gradient(amap: AnomalyMap, lat: float, lon: float, step_m: float) -> float:
    dlat = math.degrees(step_m / EARTH_RADIUS_M)
    dlon = dlat / max(math.cos(math.radians(lat)), 1e-6)
    gn = (_sample(amap, lat + dlat, lon) - _sample(amap, lat - dlat, lon)) / (2 * step_m)
    ge = (_sample(amap, lat, lon + dlon) - _sample(amap, lat, lon - dlon)) / (2 * step_m)
    if not (math.isfinite(gn) and math.isfinite(ge)):
        return 0.0
    return math.hypot(gn, ge)


def analyze_route(amap: AnomalyMap, latitudes: np.ndarray, longitudes: np.ndarray,
                  config: RouteAnalysisConfig | None = None) -> dict[str, Any]:
    """Analyze a route using only the supplied map and proposed coordinates."""
    cfg = config or RouteAnalysisConfig()
    lat = np.asarray(latitudes, dtype=float)
    lon = np.asarray(longitudes, dtype=float)
    if lat.ndim != 1 or lon.ndim != 1 or len(lat) != len(lon) or len(lat) < 2:
        raise ValueError("route requires at least two aligned latitude/longitude points")
    if not (np.isfinite(lat).all() and np.isfinite(lon).all()):
        raise ValueError("route coordinates must be finite")
    if np.any(np.abs(lat) > 80) or np.any(np.abs(lon) > 180):
        raise ValueError("route is outside the supported latitude/longitude range")

    points: list[dict[str, Any]] = []
    available_flags: list[bool] = []
    for index, (la, lo) in enumerate(zip(lat, lon)):
        if index:
            pn, pe = lat[index - 1], lon[index - 1]
            dn = math.radians(la - pn) * EARTH_RADIUS_M
            de = math.radians(lo - pe) * EARTH_RADIUS_M * math.cos(math.radians(pn))
            distance = math.hypot(dn, de)
        else:
            distance = 0.0
        if distance > 1e-9:
            right_n, right_e = -de / distance, dn / distance
        elif index:
            right_n, right_e = points[-1]["right_north"], points[-1]["right_east"]
        else:
            right_n, right_e = 0.0, 1.0
        gradients: list[float] = []
        covered = 0
        for cross in np.linspace(-1.0, 1.0, cfg.cross_track_samples):
            offset = float(cross) * cfg.corridor_half_width_m
            la2 = la + math.degrees((right_n * offset) / EARTH_RADIUS_M)
            lo2 = lo + math.degrees((right_e * offset) /
                                    (EARTH_RADIUS_M * math.cos(math.radians(la))))
            if math.isfinite(_sample(amap, la2, lo2)):
                covered += 1
            gradients.append(_gradient(amap, la2, lo2, cfg.gradient_step_m))
        finite_gradients = [g for g in gradients if math.isfinite(g)]
        rms_gradient = math.sqrt(sum(g * g for g in finite_gradients) / len(finite_gradients)) if finite_gradients else 0.0
        coverage = covered / cfg.cross_track_samples
        available = coverage >= 0.99 and rms_gradient >= cfg.min_gradient_nt_per_m
        available_flags.append(available)
        points.append({
            "index": index, "latitude_deg": float(la), "longitude_deg": float(lo),
            "distance_from_start_m": round(distance, 2),
            "map_coverage_fraction": round(coverage, 4),
            "rms_gradient_nt_per_m": round(rms_gradient, 7),
            "magnetic_aiding_available": available,
            "right_north": right_n, "right_east": right_e,
        })

    available_fraction = sum(available_flags) / len(available_flags)
    total_distance = points[-1]["distance_from_start_m"]
    # Cumulative distance rather than distance from the preceding point.
    cumulative = 0.0
    for i, point in enumerate(points):
        if i:
            p = points[i - 1]
            cumulative += math.hypot(
                math.radians(point["latitude_deg"] - p["latitude_deg"]) * EARTH_RADIUS_M,
                math.radians(point["longitude_deg"] - p["longitude_deg"]) * EARTH_RADIUS_M
                * math.cos(math.radians(p["latitude_deg"])),
            )
        point["distance_from_start_m"] = round(cumulative, 2)
    total_distance = cumulative
    available_distance = 0.0
    for index, point in enumerate(points):
        if not point["magnetic_aiding_available"]:
            continue
        if index == 0:
            continue
        previous = points[index - 1]
        if previous["magnetic_aiding_available"]:
            available_distance += point["distance_from_start_m"] - previous["distance_from_start_m"]
    status = "POTENTIALLY_AVAILABLE" if available_fraction >= cfg.min_available_fraction else "DEGRADED_CORRIDOR"
    return {
        "schema_version": "1.0",
        "status": status,
        "experimental": True,
        "operational_use": False,
        "point_count": len(points),
        "route_distance_m": round(total_distance, 2),
        "available_fraction": round(available_fraction, 4),
        "available_distance_m": round(available_distance, 2),
        "thresholds": {
            "minimum_gradient_nt_per_m": cfg.min_gradient_nt_per_m,
            "minimum_available_fraction": cfg.min_available_fraction,
            "corridor_half_width_m": cfg.corridor_half_width_m,
        },
        "limitations": [
            "Map information is necessary but not sufficient for a reliable fix.",
            "Aircraft magnetic compensation, sensor noise, aliases and INS quality are not assessed.",
            "This analysis is not a flight release, route approval or integrity guarantee.",
        ],
        "points": points,
    }


def route_geojson(analysis: dict[str, Any]) -> dict[str, Any]:
    """Convert analysis output to a portable GeoJSON FeatureCollection."""
    features = [{
        "type": "Feature",
        "properties": {
            "name": "Proposed route", "experimental": True,
            "status": analysis["status"], "available_fraction": analysis["available_fraction"],
        },
        "geometry": {
            "type": "LineString",
            "coordinates": [[p["longitude_deg"], p["latitude_deg"]] for p in analysis["points"]],
        },
    }]
    for point in analysis["points"]:
        features.append({
            "type": "Feature",
            "properties": {k: v for k, v in point.items() if k not in (
                "latitude_deg", "longitude_deg", "right_north", "right_east")},
            "geometry": {"type": "Point", "coordinates": [
                point["longitude_deg"], point["latitude_deg"]]},
        })
    return {"type": "FeatureCollection", "features": features}
