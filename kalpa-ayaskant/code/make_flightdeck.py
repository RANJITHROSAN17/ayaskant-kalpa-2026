#!/usr/bin/env python
"""Export the revised GPS-denied benchmark replay for the Flight Deck.

Uses the same estimated-position IGRF/MagNav path as run_full_test_suite.py.
The checked-in flight_data.js remains an archived legacy export until this script
is rerun with the source flight files available.

    python make_flightdeck.py           # -> ../ayaskant-flightdeck/flight_data.js
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np

from src.datalib import load_flight, load_map
from run_full_test_suite import (SEGMENTS, CAL, ATTACKS, continued_map, MapGrid,
                                 segment_mask, err_m, R_E, gps_denied_mag_nav,
                                 run_attack_matrix, kill_test_a, compensate_v2)

ROOT = Path(__file__).resolve().parent
OUT = ROOT.parent.parent / "ayaskant-flightdeck"
OUT.mkdir(parents=True, exist_ok=True)
DT1 = 1.0
DEC = 1          # decimate to ~1 Hz for the visualizer


def r5(x):
    return round(float(x), 5)


def main():
    out = {"segments": [], "attacks": ATTACKS,
           "generated": "experimental GPS-denied-after-initial-fix pipeline; real USAF/MIT flight data",
           "status": "inspect per-segment GPS-denied IGRF convergence before interpreting metrics"}
    for spec in SEGMENTS:
        print(f"exporting {spec['id']} ...", flush=True)
        d = load_flight(ROOT / "data", spec["flight"])
        mask = segment_mask(d, spec["line"], spec["tt"])
        idx = np.where(mask)[0]
        n = len(idx)
        lat_s, lon_s, alt_s = d["lat"][idx], d["lon"][idx], d["ins_alt"][idx]
        seg_dist = float(np.sum(np.hypot(
            np.radians(np.diff(lon_s)) * R_E * np.cos(np.radians(lat_s[:-1])),
            np.radians(np.diff(lat_s)) * R_E)))
        i0 = idx[0]
        initial_fix_lat, initial_fix_lon = float(lat_s[0]), float(lon_s[0])
        ins_lat_al = (d["ins_lat"] - d["ins_lat"][i0] + initial_fix_lat)[idx]
        ins_lon_al = (d["ins_lon"] - d["ins_lon"][i0] + initial_fix_lon)[idx]
        ins_err = err_m(ins_lat_al, ins_lon_al, lat_s, lon_s)

        grid, mys, mxs, malt = load_map(ROOT / "data", spec["map"])
        dz = float(alt_s.mean()) - malt
        cont = continued_map(grid, mys, mxs, dz)
        amap = MapGrid(mys, mxs, cont)

        hz = np.arange(0, n, 10)
        mag_lat, mag_lon, primary, anom_full, gps_denied = gps_denied_mag_nav(
            d["mag_1_c"][idx], d["diurnal"][idx], alt_s,
            ins_lat_al, ins_lon_al, initial_fix_lat, initial_fix_lon,
            amap, hz, spec["date"])
        anom_1hz = anom_full[hz]
        mag_err = err_m(mag_lat, mag_lon, lat_s[hz], lon_s[hz])
        ins_err_1hz = ins_err[hz]

        sub = np.arange(0, n, 5)
        a_res, _ = kill_test_a(anom_full, lat_s, lon_s, amap, sub)
        obs_series = np.array([amap.grad_norm(a, o)
                               for a, o in zip(mag_lat[::20], mag_lon[::20])])
        obs_full = np.interp(np.arange(len(hz)), np.arange(len(obs_series)) * 20, obs_series)
        atk = run_attack_matrix(lat_s, lon_s, ins_lat_al, ins_lon_al, ins_err,
                                mag_lat, mag_lon, mag_err, hz, DT1, amap, obs_full, anom_1hz)

        # ---- map (coarsened for display) ----
        step = max(1, int(np.sqrt(cont.size / 16000)))
        mvals = cont[::step, ::step]
        seg = {
            "id": spec["id"], "label": spec["label"], "alt": float(alt_s.mean()),
            "dist_km": seg_dist / 1000, "duration_s": float(len(hz) * DT1),
            "primary": primary, "gps_denied": gps_denied,
            "metrics": {
                "ins_pct": round(float(ins_err_1hz[-1]) / seg_dist * 100, 3),
                "mag_pct": round(float(mag_err[-1]) / seg_dist * 100, 3),
                "adv": round(float(ins_err_1hz[-1]) / max(float(mag_err[-1]), 1), 1),
                "cep50": round(float(np.percentile(mag_err, 50)), 0),
                "fingerprint_r": round(a_res["r_det"], 3),
            },
            "map": {
                "lat0": r5(mys[0]), "lat1": r5(mys[-1]),
                "lon0": r5(mxs[0]), "lon1": r5(mxs[-1]),
                "ny": int(mvals.shape[0]), "nx": int(mvals.shape[1]),
                "vmin": round(float(mvals.min()), 1), "vmax": round(float(mvals.max()), 1),
                "v": [round(float(x), 1) for x in mvals.ravel()],
            },
            # real tracks at ~1 Hz
            "t": [round(float(x), 1) for x in np.arange(len(hz)) * DT1],
            "truth": [[r5(a), r5(o)] for a, o in zip(lat_s[hz], lon_s[hz])],
            "ins": [[r5(a), r5(o)] for a, o in zip(ins_lat_al[hz], ins_lon_al[hz])],
            "mag": [[r5(a), r5(o)] for a, o in zip(mag_lat, mag_lon)],
            "errIns": [round(float(x), 1) for x in ins_err_1hz],
            "errMag": [round(float(x), 1) for x in mag_err],
            "obs": [round(float(x), 2) for x in obs_full],
            "attacks": {},
        }
        # per-attack: attacked GPS track + REAL detection timeline
        rng = np.random.default_rng(42)
        k0 = int(0.30 * len(hz))
        t1 = np.arange(len(hz)) * DT1
        for a in atk:
            kind = a["attack"]
            glat = lat_s[hz].copy(); glon = lon_s[hz].copy()
            if kind == "static":
                glat[k0:] += np.degrees(500.0 / R_E)
                glon[k0:] += np.degrees(500.0 / (R_E * np.cos(np.radians(lat_s[hz][k0]))))
            elif kind == "drift50":
                glat[k0:] += np.degrees((t1[k0:] - t1[k0]) / 60 * 50.0 / R_E)
            elif kind == "drift100":
                glat[k0:] += np.degrees((t1[k0:] - t1[k0]) / 60 * 100.0 / R_E)
            elif kind == "jamming":
                glat[k0:] = np.nan; glon[k0:] = np.nan
            elif kind == "time_jump":
                glat[k0:] += np.degrees(800.0 / R_E)
            # map_fault: GPS honest (the map lies instead)
            seg["attacks"][kind] = {
                "gps": ([[r5(x), r5(y)] if np.isfinite(x) and np.isfinite(y) else None
                         for x, y in zip(glat, glon)]),
                "start_s": round(float(t1[k0]), 1),
                "gps_err_end": round(a["gps_err_end"], 0),
                "detect": {k: v for k, v in
                           zip(("ins_o", "ins_c", "mag"),
                               [a["INS open-loop"][0.5], a["INS closed-loop"][0.5],
                                a["MAG (PARAKH)"][0.5]])},
                "class": a["class"], "class_ok": bool(a["class_ok"]),
                "expected": a["expected"],
            }
        out["segments"].append(seg)
        print(f"  {spec['id']} done: {seg['metrics']}", flush=True)

    js = "window.FLIGHT_DATA = " + json.dumps(out, separators=(",", ":")) + ";"
    (OUT / "flight_data.js").write_text(js)
    print(f"\n[export] {OUT/'flight_data.js'}  ({len(js)/1e6:.2f} MB)")


if __name__ == "__main__":
    main()
