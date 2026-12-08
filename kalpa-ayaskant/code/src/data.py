"""Flight-data loading for the DAF-MIT AIA open dataset (Zenodo doi:10.5281/zenodo.4271803).

PRE-KICKOFF BASELINE (declared).

The HDF5 schema is documented in the dataset's datasheet PDF. We normalize known
column aliases into a canonical pandas DataFrame. If a key is missing, `load_flight`
prints the file's actual keys so the alias map can be extended in seconds.

Citation requirement (dataset terms):
    [DataSet Name] provided by the United States Air Force pursuant to Cooperative
    Agreement Number FA8750-19-2-1000 - [dates used]
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from .config import FLIGHT_DIR, EXPECTED_CHANNELS

# canonical name -> accepted aliases in the HDF5 files (extend as needed)
KEY_ALIASES: dict[str, list[str]] = {
    "time": ["time", "t", "gps_time", "time_s"],
    "lat": ["lat", "latitude", "gps_lat"],
    "lon": ["lon", "longitude", "gps_lon"],
    "alt": ["alt", "altitude", "gps_alt", "h"],
    "vn": ["vn", "vel_n", "north_velocity"],
    "ve": ["ve", "vel_e", "east_velocity"],
    "vd": ["vd", "vel_d", "down_velocity"],
    "phi": ["phi", "roll"],
    "theta": ["theta", "pitch"],
    "psi": ["psi", "yaw", "heading"],
    "mag_cabin": ["mag_1_c", "mag_cabin", "mag_c", "mag_uncal_cabin"],
    "mag_stinger": ["mag_2_c", "mag_stinger", "stinger", "mag_boom"],
    "bx": ["bx", "flux_x", "mag_x"],
    "by": ["by", "flux_y", "mag_y"],
    "bz": ["bz", "flux_z", "mag_z"],
    "baro_alt": ["baro_alt", "alt_baro", "pressure_alt"],
}


def _walk(h5) -> dict[str, np.ndarray]:
    """Flatten all datasets in the file to 1-D arrays keyed by leaf name."""
    out: dict[str, np.ndarray] = {}

    def visit(name: str, obj) -> None:
        # duck-typed dataset check keeps h5py out of module-level imports
        if hasattr(obj, "shape") and hasattr(obj, "dtype") and getattr(obj, "ndim", 3) <= 2:
            leaf = name.split("/")[-1]
            arr = np.asarray(obj)
            if arr.ndim == 2 and 1 in arr.shape:
                arr = arr.ravel()
            if arr.ndim == 1:
                out[leaf] = arr

    h5.visititems(visit)
    return out


def load_flight(flight_id: str) -> pd.DataFrame:
    """Load one flight into a canonical DataFrame.

    Parameters
    ----------
    flight_id : e.g. "Flt1002" -> looks for data/flights/Flt1002_train.h5

    Returns
    -------
    DataFrame with columns from EXPECTED_CHANNELS (subset possible; missing
    channels are reported, not silently zero-filled).
    """
    candidates = sorted(FLIGHT_DIR.glob(f"{flight_id}*.h5"))
    if not candidates:
        raise FileNotFoundError(
            f"No HDF5 for {flight_id} in {FLIGHT_DIR}. "
            "Download from Zenodo doi:10.5281/zenodo.4271803 (see code/README.md)."
        )
    path = candidates[0]
    import h5py  # lazy: only needed when real flight files are loaded
    with h5py.File(path, "r") as h5:
        raw = _walk(h5)

    df = pd.DataFrame()
    missing = []
    for canonical in EXPECTED_CHANNELS:
        for alias in KEY_ALIASES.get(canonical, [canonical]):
            if alias in raw and len(raw[alias]) > 0:
                df[canonical] = np.asarray(raw[alias], dtype=float)
                break
        else:
            missing.append(canonical)

    if "time" not in df:
        raise ValueError(f"{path.name}: no time channel found. Keys present: {sorted(raw)}")
    if missing:
        print(f"[data] {path.name}: missing channels {missing}")
        print(f"[data] keys present in file: {sorted(raw)}")
        print("[data] extend KEY_ALIASES in src/data.py if a channel is misnamed.")

    # sort by time and de-duplicate
    df = df.sort_values("time").drop_duplicates(subset="time").reset_index(drop=True)
    df.attrs["flight_id"] = flight_id
    df.attrs["path"] = str(path)
    return df


def distance_travelled_m(lat: np.ndarray, lon: np.ndarray) -> float:
    """Cumulative horizontal path length in meters (equirectangular at flight scale)."""
    from .config import EARTH_RADIUS_M
    lat_r = np.radians(lat)
    dlat = np.diff(lat_r)
    dlon = np.radians(np.diff(lon))
    dx = dlon * np.cos(lat_r[:-1]) * EARTH_RADIUS_M
    dy = dlat * EARTH_RADIUS_M
    return float(np.sum(np.hypot(dx, dy)))
