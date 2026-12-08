"""INS-only dead reckoning — the baseline we must beat.

PRE-KICKOFF BASELINE (declared).

Mechanization: integrate NED velocities into geodetic position. This mirrors what a
GNSS-denied aircraft does with pure inertial/velocity aiding; error grows with distance
(Q-CTRL's comparison convention). Good enough for the control curve; swap in a full
strapdown INS later only if time permits (it is not where the novelty lives).
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from .config import EARTH_RADIUS_M


def integrate_velocity_to_position(
    lat0: float,
    lon0: float,
    vn: np.ndarray,
    ve: np.ndarray,
    vd: np.ndarray,
    dt: np.ndarray | float,
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Integrate NED velocities -> (lat, lon, alt) arrays.

    dt may be scalar or per-sample array of seconds.
    """
    n = len(vn)
    dt_arr = np.full(n - 1, dt, dtype=float) if np.isscalar(dt) else np.asarray(dt[:-1], dtype=float)

    lat = np.zeros(n)
    lon = np.zeros(n)
    alt = np.zeros(n)
    lat[0], lon[0], alt[0] = lat0, lon0, 0.0

    for k in range(n - 1):
        h = EARTH_RADIUS_M + alt[k]
        lat[k + 1] = lat[k] + np.degrees(vn[k] * dt_arr[k] / h)
        lon[k + 1] = lon[k] + np.degrees(ve[k] * dt_arr[k] / (h * np.cos(np.radians(lat[k]))))
        alt[k + 1] = alt[k] - vd[k] * dt_arr[k]   # down velocity
    return lat, lon, alt


def ins_only_solution(flight: pd.DataFrame) -> pd.DataFrame:
    """Run the INS-only baseline on one flight.

    Returns DataFrame with ins_lat, ins_lon, ins_alt columns. Initialize from the
    first (truth) fix — standard practice; the honest comparison is error GROWTH.
    """
    t = flight["time"].to_numpy()
    dt = np.median(np.diff(t))
    lat, lon, alt = integrate_velocity_to_position(
        lat0=float(flight["lat"].iloc[0]),
        lon0=float(flight["lon"].iloc[0]),
        vn=flight["vn"].to_numpy(),
        ve=flight["ve"].to_numpy(),
        vd=flight["vd"].to_numpy(),
        dt=dt,
    )
    out = flight.copy()
    out["ins_lat"], out["ins_lon"], out["ins_alt"] = lat, lon, alt
    return out
