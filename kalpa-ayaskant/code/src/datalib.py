"""Data loading — zero-dependency .npz (release) with h5py fallback (originals).

The release package ships flight/map data as .npz archives (pure NumPy — works on
any Python 3.10+ without compiling anything). The original Zenodo/MagNav.jl files
are .h5; when those are present (see fetch_original_data.sh) they are used and
h5py is imported lazily — h5py is only required for the originals.

Schema facts (learned from the real data):
  - original map arrays are map[lon_idx, lat_idx]; release maps are stored
    pre-transposed to (lat, lon) with presampling already applied
  - original ins_lat / ins_lon are RADIANS -> converted to degrees here
  - mag_1_igrf is a derived map reference, not a sensor reading
"""
from __future__ import annotations

from pathlib import Path

import numpy as np

_FLIGHT_KEYS = ["lat", "lon", "line", "tt", "dt", "N", "year", "doy", "msl", "baro",
                "diurnal", "mag_1_c", "mag_1_igrf", "mag_2_uc", "mag_3_uc",
                "ins_lat", "ins_lon", "ins_alt", "ins_vn", "ins_vu", "ins_vw",
                "ins_yaw", "ins_roll", "ins_pitch",
                "flux_a_x", "flux_a_y", "flux_a_z", "flux_b_x", "flux_b_y", "flux_b_z"]


def load_flight(data_dir, flight) -> dict:
    """Load one flight into a dict of arrays. ins_lat/ins_lon returned in DEGREES."""
    data_dir = Path(data_dir)
    npz = data_dir / "flights" / f"{flight}_train.npz"
    h5p = data_dir / "flights" / f"{flight}_train.h5"

    if npz.exists():
        with np.load(npz) as z:
            d = {k: np.asarray(z[k]) for k in z.files}
    elif h5p.exists():
        import h5py                            # lazy: only for original .h5 data
        d = {}
        with h5py.File(h5p, "r") as f:
            for k in f.keys():
                arr = f[k][()]
                if getattr(arr, "ndim", 0) <= 1:
                    d[k] = np.asarray(arr)
    else:
        raise FileNotFoundError(
            f"no data for {flight} in {data_dir}/flights "
            f"(expected {npz.name} or {h5p.name})")

    d["ins_lat"] = np.degrees(d["ins_lat"])     # stored in radians
    d["ins_lon"] = np.degrees(d["ins_lon"])
    return d


def load_map(data_dir, name):
    """Return (grid, ys, xs, alt): anomaly grid in (lat, lon) orientation."""
    data_dir = Path(data_dir)
    npz = data_dir / "maps" / "ottawa_area_maps" / f"{name}.npz"
    h5p = data_dir / "maps" / "ottawa_area_maps" / f"{name}.h5"

    if npz.exists():
        with np.load(npz) as z:
            grid = np.asarray(z["map"], float)          # already (lat, lon)
            ys, xs = np.asarray(z["yy"]), np.asarray(z["xx"])
            alt = float(np.asarray(z["alt"]).ravel()[0])
        return grid, ys, xs, alt
    if h5p.exists():
        import h5py                            # lazy: only for original .h5 maps
        with h5py.File(h5p, "r") as f:
            raw, xx, yy = f["map"][:], f["xx"][:], f["yy"][:]
            alt = float(np.asarray(f["alt"][()]).ravel()[0])
            # small high-res maps (Perth mini-survey: 150 m cells) must NOT be
            # downsampled — aliasing away their resolution destroys the best data
            presamp = int(f.attrs.get("presample", 4 if max(raw.shape) >= 500 else 1))
        return raw.T[::presamp, ::presamp], yy[::presamp], xx[::presamp], alt
    raise FileNotFoundError(f"no map {name} in {data_dir}/maps/ottawa_area_maps")
