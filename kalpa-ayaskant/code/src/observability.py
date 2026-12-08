"""Map observability / availability — "can magnetic navigation work here?"

PRE-KICKOFF BASELINE (declared). Feeds PARAKH fault isolation (GNSS fault vs map fault)
and doubles as the venture's route-planning feature.

Definition (Fisher-information flavor):
    O(t) = RMS(map gradient over look-ahead window) / sigma_noise
High O = magnetically structured terrain = trustworthy mag fixes.
Low O = smooth terrain = honest "cannot guarantee" territory.
"""
from __future__ import annotations

import numpy as np

from .config import EARTH_RADIUS_M
from .magnav import AnomalyMap


def point_observability(amap: AnomalyMap, lat: float, lon: float,
                        window_m: float = 2000.0, sigma_noise: float = 20.0) -> float:
    """RMS gradient magnitude (nT/m) within a square window, normalized by noise."""
    dlat = window_m / EARTH_RADIUS_M * 180 / np.pi
    dlon = dlat / max(np.cos(np.radians(lat)), 1e-6)
    grads = []
    for a in np.linspace(lat - dlat, lat + dlat, 5):
        for o in np.linspace(lon - dlon, lon + dlon, 5):
            g_n, g_e = amap.grad(a, o)
            grads.append(np.hypot(g_n, g_e))
    return float(np.sqrt(np.mean(np.square(grads))) / sigma_noise)


def route_observability(amap: AnomalyMap, lat: np.ndarray, lon: np.ndarray,
                        window_m: float = 2000.0, sigma_noise: float = 20.0) -> np.ndarray:
    """O(t) along a route (vectorized over points)."""
    return np.array([point_observability(amap, a, o, window_m, sigma_noise)
                     for a, o in zip(lat, lon)])


def availability_grade(O: float) -> str:
    """Coarse grade used by PARAKH thresholds and the demo HUD."""
    if O >= 1.0:
        return "HIGH"
    if O >= 0.3:
        return "MEDIUM"
    return "LOW"
