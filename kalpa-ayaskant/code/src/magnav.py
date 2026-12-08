"""Magnetic-anomaly map-matching navigation.

PRE-KICKOFF BASELINE (declared; established methods — the novelty lives in integrity.py).

Pipeline: measured TMI -> remove core field (WMM/IGRF) -> anomaly observation ->
compare against anomaly map at estimated position -> EKF update with local map gradient.

Also includes `batch_correlate`, the Week-1 quick prototype (offset search that gives
the first credible "% of distance" number before the EKF is tuned).
"""
from __future__ import annotations

import numpy as np
from datetime import datetime, timedelta

from .config import EARTH_RADIUS_M


# --------------------------------------------------------------------------- map
class AnomalyMap:
    """Regular lat/lon anomaly grid (nT) with bilinear sampling + gradients."""

    def __init__(self, lat_grid: np.ndarray, lon_grid: np.ndarray, values: np.ndarray):
        self.lat = np.asarray(lat_grid, float)   # 1-D, ascending
        self.lon = np.asarray(lon_grid, float)   # 1-D, ascending
        self.val = np.asarray(values, float)     # shape (len(lat), len(lon))

    @classmethod
    def from_csv(cls, path) -> "AnomalyMap":
        """CSV with columns lat,lon,value -> pivot to grid."""
        import pandas as pd
        df = pd.read_csv(path)
        pivot = df.pivot_table(index="lat", columns="lon", values="value")
        pivot = pivot.sort_index().sort_index(axis=1)
        return cls(pivot.index.to_numpy(), pivot.columns.to_numpy(), pivot.to_numpy())

    @classmethod
    def from_array(cls, lat0, lon0, dlat, dlon, values) -> "AnomalyMap":
        values = np.asarray(values, float)
        lat = lat0 + dlat * np.arange(values.shape[0])
        lon = lon0 + dlon * np.arange(values.shape[1])
        return cls(lat, lon, values)

    def sample(self, lat: float, lon: float) -> float:
        """Bilinear sample; returns np.nan outside the grid (caller inflates R)."""
        i = np.searchsorted(self.lat, lat) - 1
        j = np.searchsorted(self.lon, lon) - 1
        if i < 0 or j < 0 or i >= len(self.lat) - 1 or j >= len(self.lon) - 1:
            return np.nan
        t = (lat - self.lat[i]) / (self.lat[i + 1] - self.lat[i])
        u = (lon - self.lon[j]) / (self.lon[j + 1] - self.lon[j])
        v = self.val
        return float(
            (1 - t) * (1 - u) * v[i, j] + t * (1 - u) * v[i + 1, j]
            + (1 - t) * u * v[i, j + 1] + t * u * v[i + 1, j + 1]
        )

    def grad(self, lat: float, lon: float) -> tuple[float, float]:
        """Spatial gradient (dT/dn, T/de) in nT/m via central differences."""
        dn = 200.0 / EARTH_RADIUS_M * 180.0 / np.pi     # ~200 m in degrees
        dlat = dn
        dlon = dn / max(np.cos(np.radians(lat)), 1e-6)
        dtdn = (self.sample(lat + dlat, lon) - self.sample(lat - dlat, lon)) / 400.0
        dtde = (self.sample(lat, lon + dlon) - self.sample(lat, lon - dlon)) / 400.0
        return dtdn, dtde


# ------------------------------------------------------------ core field removal
def core_field_total(lat, lon, alt_m, year_decimal: float | datetime) -> np.ndarray:
    """Total-field core model (nT) at positions via ppigrf.

    `ppigrf.igrf` expects a datetime (or date array), not a decimal year. A decimal
    year is converted using the actual number of seconds in that calendar year.
    """
    try:
        import ppigrf
    except ImportError as e:
        raise ImportError("pip install ppigrf — core-field removal is required") from e
    date = year_decimal
    if not isinstance(date, datetime):
        y = float(year_decimal)
        year = int(y)
        start = datetime(year, 1, 1)
        duration = (datetime(year + 1, 1, 1) - start).total_seconds()
        date = start + timedelta(seconds=(y - year) * duration)
    alt_km = np.asarray(alt_m, float) / 1000.0
    # ppigrf's public argument order is (longitude, latitude, height_km, date);
    # its component order is east, north, up. Magnitude is orientation-independent.
    be, bn, bu = ppigrf.igrf(np.asarray(lon, float), np.asarray(lat, float), alt_km, date)
    return np.sqrt(np.asarray(bn) ** 2 + np.asarray(be) ** 2 + np.asarray(bu) ** 2)


def extract_anomaly(flight, year_decimal: float = 2020.5) -> np.ndarray:
    """anomaly = measured TMI − core field. Uses compensated cabin series if present."""
    mag = flight.get("mag_compensated", flight["mag_cabin"]).to_numpy()
    core = core_field_total(flight["lat"].to_numpy(), flight["lon"].to_numpy(),
                            flight["alt"].to_numpy(), year_decimal)
    return mag - core


# ------------------------------------------------------- quick prototype matcher
def batch_correlate(anomaly_meas: np.ndarray, flight, amap: AnomalyMap,
                    max_offset_m: float = 4000.0, step_m: float = 100.0) -> dict:
    """Week-1 prototype: find the along-track/cross-track offset whose map samples
    best correlate with the measured anomaly. Returns best offset + correlation.

    Honest limitation: assumes the INS track shape is right and only biased —
    good for a first number, superseded by the EKF.
    """
    lat, lon = flight["lat"].to_numpy(), flight["lon"].to_numpy()
    offsets = np.arange(-max_offset_m, max_offset_m + 1, step_m)
    best = {"corr": -2.0, "dn_m": 0.0, "de_m": 0.0}
    psi = np.radians(flight["psi"].to_numpy())
    for dn in offsets:
        for de in offsets:
            dlat = dn / EARTH_RADIUS_M * 180 / np.pi
            dlon = de / (EARTH_RADIUS_M * np.cos(np.radians(lat[0]))) * 180 / np.pi
            samples = np.array([amap.sample(a, o) for a, o in zip(lat + dlat, lon + dlon)])
            m = np.isfinite(samples)
            if m.sum() < 10:
                continue
            c = float(np.corrcoef(samples[m], anomaly_meas[m])[0, 1])
            if c > best["corr"]:
                best = {"corr": c, "dn_m": float(dn), "de_m": float(de)}
    return best


# ----------------------------------------------------------------- EKF navigator
class MagNavEKF:
    """Terrain-referenced navigation EKF.

    State x = [n, e, vN, vE] in local NED meters around the flight origin.
    Propagation from INS velocities; measurement: anomaly vs map, linearized with
    the local map gradient. (Established TRN structure — declared baseline.)
    """

    def __init__(self, amap: AnomalyMap, lat0: float, lon0: float,
                 sigma_meas: float = 20.0, sigma_vel: float = 0.5):
        self.map = amap
        self.lat0, self.lon0 = lat0, lon0
        self.x = np.zeros(4)
        self.P = np.diag([100.0 ** 2, 100.0 ** 2, 2.0 ** 2, 2.0 ** 2])
        self.R = sigma_meas ** 2
        self.q_vel = sigma_vel ** 2

    def _to_geodetic(self):
        lat = self.lat0 + np.degrees(self.x[0] / EARTH_RADIUS_M)
        lon = self.lon0 + np.degrees(self.x[1] / (EARTH_RADIUS_M * np.cos(np.radians(self.lat0))))
        return lat, lon

    def predict(self, vn: float, ve: float, dt: float):
        F = np.eye(4)
        F[0, 2] = dt
        F[1, 3] = dt
        self.x = F @ self.x
        self.x[2], self.x[3] = vn, ve          # velocity aided by INS/AHRS
        Q = np.diag([1.0, 1.0, self.q_vel * dt, self.q_vel * dt]) * dt
        self.P = F @ self.P @ F.T + Q

    def update_mag(self, anomaly_meas: float) -> float:
        """Returns the innovation (nan if outside map or gradient too weak)."""
        lat, lon = self._to_geodetic()
        h = self.map.sample(lat, lon)
        if not np.isfinite(h):
            return np.nan
        g_n, g_e = self.map.grad(lat, lon)
        if not (np.isfinite(g_n) and np.isfinite(g_e) and np.isfinite(anomaly_meas)):
            return np.nan
        H = np.array([[g_n, g_e, 0.0, 0.0]])
        y = anomaly_meas - h
        S = float((H @ self.P @ H.T).item() + self.R)   # .item(): numpy-2 safe
        if S <= 0:
            return np.nan
        K = (self.P @ H.T) / S
        self.x = self.x + K.ravel() * y
        self.P = (np.eye(4) - K @ H) @ self.P
        return float(y)

    def run(self, flight, anomaly: np.ndarray) -> np.ndarray:
        """Full pass -> estimated (lat, lon) arrays."""
        t = flight["time"].to_numpy()
        dt = float(np.median(np.diff(t)))
        est_lat = np.zeros(len(flight))
        est_lon = np.zeros(len(flight))
        for k in range(len(flight)):
            self.predict(float(flight["vn"].iloc[k]), float(flight["ve"].iloc[k]), dt)
            self.update_mag(float(anomaly[k]))
            est_lat[k], est_lon[k] = self._to_geodetic()
        return est_lat, est_lon
