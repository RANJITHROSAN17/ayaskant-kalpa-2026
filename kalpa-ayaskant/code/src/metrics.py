"""Metrics — the reporting conventions. PRIMARY: horizontal error as % of distance
travelled (Q-CTRL convention, arXiv:2504.08167). Report everything this way.

PRE-KICKOFF BASELINE (declared).
"""
from __future__ import annotations

import numpy as np

from .config import EARTH_RADIUS_M
from .data import distance_travelled_m


def horizontal_error_m(lat_est, lon_est, lat_true, lon_true) -> np.ndarray:
    lat_est, lon_est = np.asarray(lat_est, float), np.asarray(lon_est, float)
    lat_true, lon_true = np.asarray(lat_true, float), np.asarray(lon_true, float)
    dlat = np.radians(lat_est - lat_true) * EARTH_RADIUS_M
    dlon = np.radians(lon_est - lon_true) * EARTH_RADIUS_M * np.cos(np.radians(lat_true))
    return np.hypot(dlat, dlon)


def percent_of_distance(err_m: np.ndarray, lat_true, lon_true) -> float:
    """Final horizontal error as % of total distance travelled. NaN-safe."""
    dist = distance_travelled_m(np.asarray(lat_true, float), np.asarray(lon_true, float))
    if dist <= 0:
        return np.nan
    valid = err_m[np.isfinite(err_m)]
    return float(valid[-1] / dist * 100.0) if len(valid) else np.nan


def cep(err_m: np.ndarray, q: float = 50.0) -> float:
    valid = err_m[np.isfinite(err_m)]
    return float(np.percentile(valid, q)) if len(valid) else np.nan


def detection_metrics(alarms: np.ndarray, attack_mask: np.ndarray, dt: float):
    """Score a boolean alarm series against the ground-truth attack mask.

    Returns dict: time_to_detect_s (first alarm inside attack), detected (bool),
    false_alarms_per_hour (alarms outside attack), missed_fraction.
    """
    alarms = np.asarray(alarms, bool)
    attack_mask = np.asarray(attack_mask, bool)
    inside = np.where(attack_mask & alarms)[0]
    outside = np.where(~attack_mask & alarms)[0]
    duration_h = len(alarms) * dt / 3600.0
    detected = len(inside) > 0
    ttd = float((inside[0] - np.argmax(attack_mask)) * dt) if detected else np.nan
    return {
        "detected": detected,
        "time_to_detect_s": ttd,
        "false_alarms_per_hour": float(len(outside) / duration_h) if duration_h > 0 else np.nan,
        "missed_fraction": float(1.0 - (alarms & attack_mask).sum() / max(attack_mask.sum(), 1)),
    }


def integrity_coverage(err_m: np.ndarray, pl_m: np.ndarray) -> float:
    """Fraction of time the true error stayed under the reported protection level.
    The honesty metric: a system whose PL is not conservative is dangerous."""
    m = np.isfinite(err_m) & np.isfinite(pl_m)
    return float((err_m[m] <= pl_m[m]).mean()) if m.any() else np.nan


def results_row(flight_id, method, err_m, lat_true, lon_true, extra: dict | None = None) -> dict:
    row = {
        "flight": flight_id,
        "method": method,
        "final_error_m": float(err_m[np.isfinite(err_m)][-1]) if np.isfinite(err_m).any() else np.nan,
        "pct_of_distance": percent_of_distance(err_m, lat_true, lon_true),
        "cep50_m": cep(err_m, 50),
        "cep95_m": cep(err_m, 95),
    }
    if extra:
        row.update(extra)
    return row
