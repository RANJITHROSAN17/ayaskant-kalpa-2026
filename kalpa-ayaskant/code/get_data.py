#!/usr/bin/env python
"""Fetch the REAL flight data directly from Zenodo (license-compliant delivery).

The release package does NOT redistribute raw flight files (the dataset's access
agreement is non-transferable — see LICENSE_COMPLIANCE.md). This script downloads
each flight from the official Zenodo record and converts it to the pipeline's
working format. Run once:

    python get_data.py            # ~280 MB download, then converts to .npz
    python run_full_test_suite.py
"""
from __future__ import annotations

import urllib.request
from pathlib import Path

import numpy as np

# HDF5 reading WITHOUT the h5py C library (h5py has no wheels for very new Python
# versions — pyfive is pure Python and works everywhere). h5py used if present.
try:
    import pyfive as _h5
    _H5_MODE = "pyfive (pure Python)"
except ImportError:
    try:
        import h5py as _h5
        _H5_MODE = "h5py"
    except ImportError:
        raise ImportError(
            "Need an HDF5 reader: `pip install pyfive` (pure Python, recommended) "
            "or `pip install h5py`.")

BASE = "https://zenodo.org/api/records/12723700/files"
FLIGHTS = ["Flt1002", "Flt1003", "Flt1007", "Flt2001"]
TRIM_KEYS = ["lat", "lon", "line", "tt", "dt", "N", "year", "doy", "msl", "baro",
             "diurnal", "mag_1_c", "mag_1_igrf", "mag_2_uc", "mag_3_uc",
             "ins_lat", "ins_lon", "ins_alt", "ins_vn", "ins_vu", "ins_vw",
             "ins_yaw", "ins_roll", "ins_pitch",
             "flux_a_x", "flux_a_y", "flux_a_z", "flux_b_x", "flux_b_y", "flux_b_z"]

ROOT = Path(__file__).resolve().parent
FLIGHT_DIR = ROOT / "data" / "flights"
FLIGHT_DIR.mkdir(parents=True, exist_ok=True)


def fetch(name: str) -> Path:
    dst = FLIGHT_DIR / f"{name}_train.h5"
    npz = FLIGHT_DIR / f"{name}_train.npz"
    if npz.exists():
        print(f"[skip] {npz.name} already converted")
        return dst
    if dst.exists() and dst.stat().st_size > 1_000_000:
        print(f"[skip] {dst.name} already present")
        return dst
    url = f"{BASE}/{name}_train.h5/content"
    print(f"[get ] {name} from Zenodo ...", flush=True)
    urllib.request.urlretrieve(url, dst)
    return dst


def convert(name: str):
    src = FLIGHT_DIR / f"{name}_train.h5"
    dst = FLIGHT_DIR / f"{name}_train.npz"
    with _h5.File(str(src), "r") as fi:
        cols = {}
        for k in TRIM_KEYS:
            if k in fi:
                arr = np.asarray(fi[k][()])
                cols[k] = arr
    np.savez_compressed(dst, **cols)
    print(f"[ok  ] {dst.name}: {len(cols)} channels ({dst.stat().st_size/1e6:.1f} MB) — conversion COMPLETE")
    try:
        src.unlink()                               # raw file stays at Zenodo only
        print(f"[del ] removed raw {src.name} (redistribution-restricted; refetch anytime)")
    except OSError:
        print(f"[note] could not delete raw {src.name} (file locked by Windows) — "
              f"the conversion already succeeded; safe to delete the .h5 manually")


if __name__ == "__main__":
    print(f"HDF5 reader: {_H5_MODE}")
    for fl in FLIGHTS:
        try:
            if (FLIGHT_DIR / f"{fl}_train.npz").exists():
                print(f"[skip] {fl}_train.npz already converted")
                continue
            fetch(fl)
            convert(fl)
        except Exception as e:
            print(f"[fail] {fl}: {e}\n       download manually from "
                  f"https://zenodo.org/records/12723700 and place in {FLIGHT_DIR}")
    print("\ndone. next: python run_full_test_suite.py")
