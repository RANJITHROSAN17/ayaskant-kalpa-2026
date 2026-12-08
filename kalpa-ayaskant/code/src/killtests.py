"""Kill-test harness — Tests A, B, C from docs/00-worth-assessment.md.

EXPLORATORY PROTOTYPE (declared pre-kickoff; not part of the 36-h submission core).

    Test A  signal existence: does the measured anomaly correlate with the map?
    Test B  differentiation: does the map-referenced auditor detect slow-ramp spoofing
            that the INS-based auditor misses/delays? (the novelty claim)
    Test C  sensor tier: how much does the navigator degrade on the noisy in-cabin
            channel vs the clean stinger? (<3x pass / >10x fail)

Run via run_killtests.py. `--synthetic` builds a synthetic world so the harness can be
verified end-to-end without downloaded data — SMOKE TEST ONLY, never evidence.
"""
from __future__ import annotations

import numpy as np
import pandas as pd
from dataclasses import dataclass, field

from .config import EARTH_RADIUS_M, ensure_dirs, RESULTS_DIR
from .ins import ins_only_solution
from .magnav import AnomalyMap, MagNavEKF
from .metrics import horizontal_error_m, percent_of_distance, cep

# ============================================================================
# Synthetic world (smoke tests)
# ============================================================================

def make_synthetic_world(seed: int = 0, n_lines: int = 10, line_km: float = 10.0,
                         speed_mps: float = 50.0, rate_hz: float = 2.0):
    """Synthetic survey flight + anomaly map. Returns (flight_df, amap, extras)."""
    rng = np.random.default_rng(seed)
    lat0, lon0 = 45.30, -75.70

    # --- anomaly map: smoothed noise with ~1 km coherence --------------------
    cells_lat, cells_lon = 110, 110
    dlat = 0.20 / cells_lat
    dlon = 0.25 / cells_lon
    raw = rng.normal(size=(cells_lat, cells_lon))
    try:
        from scipy.ndimage import gaussian_filter
        sm = gaussian_filter(raw, sigma=3.0)
    except ImportError:                       # crude fallback smoother
        sm = raw.copy()
        for _ in range(3):
            sm = 0.25 * (np.roll(sm, 1, 0) + np.roll(sm, -1, 0) +
                         np.roll(sm, 1, 1) + np.roll(sm, -1, 1))
    amap = AnomalyMap.from_array(lat0, lon0, dlat, dlon, sm / sm.std() * 80.0)  # ±80 nT

    # --- trajectory: continuous back-and-forth survey lines with connectors ---
    pts_lat, pts_lon = [], []
    steps = int(line_km * 1000 / speed_mps * rate_hz)
    for li in range(n_lines):
        line_lat = lat0 + 0.006 + li * (0.017 / n_lines)
        lon_start, lon_end = lon0 + 0.01, lon0 + 0.24
        if li % 2:
            lon_start, lon_end = lon_end, lon_start
        if li > 0:                      # connector from previous line end (continuous path)
            pts_lat.extend(np.linspace(pts_lat[-1], line_lat, 8))
            pts_lon.extend(np.linspace(pts_lon[-1], lon_start, 8))
        pts_lat.extend(np.full(steps, line_lat))
        pts_lon.extend(np.linspace(lon_start, lon_end, steps))
    lat = np.array(pts_lat); lon = np.array(pts_lon)
    n = len(lat)
    dt = 1.0 / rate_hz

    # velocities: finite difference of the TRUE path + realistic sensor error,
    # so ins.py drift comes from sensor error (not trajectory artifacts)
    my = np.radians(lat - lat0) * EARTH_RADIUS_M
    mx = np.radians(lon - lon0) * EARTH_RADIUS_M * np.cos(np.radians(lat0))
    vn_true = np.gradient(my, dt)
    ve_true = np.gradient(mx, dt)
    bias = np.cumsum(rng.normal(0, 0.02, n))            # slow bias walk (m/s)
    vn = vn_true + bias + rng.normal(0, 0.05, n)        # MEASURED velocity
    ve = ve_true + 0.5 * bias + rng.normal(0, 0.05, n)
    psi = np.arctan2(ve_true, vn_true)                  # radians

    # --- magnetic channels ---------------------------------------------------
    z_true = np.array([amap.sample(a, o) for a, o in zip(lat, lon)])   # anomaly field
    core = 50_000.0 - 40.0 * np.linspace(0, 1, n)                      # smooth background
    stinger = core + z_true + rng.normal(0, 3.0, n)                    # clean sensor
    interference = (30.0 * np.cos(psi) + 25.0 * np.sin(psi)            # heading-correlated
                    + rng.normal(0, 12.0, n)                           # broadband
                    + 20.0 * np.linspace(0, 1, n))                     # slow drift
    cabin = core + z_true + interference                                # noisy sensor

    flight = pd.DataFrame({
        "time": np.arange(n) * dt, "lat": lat, "lon": lon,
        "alt": np.full(n, 300.0), "vn": vn, "ve": ve, "vd": np.zeros(n),
        "phi": np.zeros(n), "theta": np.zeros(n), "psi": np.degrees(psi),
        "mag_stinger": stinger, "mag_cabin": cabin,
        "baro_alt": np.full(n, 300.0),
        "synthetic_core": core, "z_true": z_true,
    })
    return flight, amap, {"interference_std": float(np.std(interference))}


# ============================================================================
# Shared helpers
# ============================================================================

def compute_anomaly(flight: pd.DataFrame, channel: str = "stinger",
                    synthetic: bool = False, compensate: bool = True) -> np.ndarray:
    """Anomaly series for a channel. Real data: subtract IGRF core (ppigrf)."""
    col = "mag_stinger" if channel == "stinger" else "mag_cabin"
    mag = flight[col].to_numpy().copy()
    if channel == "cabin" and compensate and {"bx", "by", "bz"} <= set(flight.columns):
        try:
            from .compensation import compensate_flight
            mag, _, _ = compensate_flight(flight.assign(mag_cabin=mag))
        except Exception as e:
            print(f"[killtest] compensation unavailable ({e}); using raw cabin")
    if synthetic:
        return mag - flight["synthetic_core"].to_numpy()
    from .magnav import core_field_total
    year = 2020.5 if flight.attrs.get("flight_id", "Flt1002").startswith("Flt10") else 2021.5
    return mag - core_field_total(flight["lat"].to_numpy(), flight["lon"].to_numpy(),
                                  flight["alt"].to_numpy(), year)


def _moving_average(x: np.ndarray, win: int) -> np.ndarray:
    if win < 2:
        return x.copy()
    kernel = np.ones(win) / win
    return np.convolve(x, kernel, mode="same")


def _pearson(a: np.ndarray, b: np.ndarray) -> float:
    m = np.isfinite(a) & np.isfinite(b)
    if m.sum() < 10 or np.std(a[m]) == 0 or np.std(b[m]) == 0:
        return float("nan")
    return float(np.corrcoef(a[m], b[m])[0, 1])


# ============================================================================
# TEST A — signal existence
# ============================================================================

def test_a(flight, amap=None, synthetic: bool = False, downsample: int = 2) -> dict:
    f = flight.iloc[::downsample].reset_index(drop=True)
    meas = compute_anomaly(f, "stinger", synthetic)
    lat, lon = f["lat"].to_numpy(), f["lon"].to_numpy()
    out = {"test": "A", "mode": "synthetic-smoke" if synthetic else "real", "n_samples": len(f)}

    if amap is not None:
        pred = np.array([amap.sample(a, o) for a, o in zip(lat, lon)])
        # long-wavelength mismatch (map altitude vs flight altitude) -> also report detrended
        win = max(3, int(1000 / 50))     # ~1 km moving-mean removal at 50 m/s / downsample
        r_raw = _pearson(meas, pred)
        r_det = _pearson(meas - _moving_average(meas, win * downsample),
                         pred - _moving_average(pred, win * downsample))
        out.update({"r_external_raw": r_raw, "r_external_detrended": r_det})
        primary = np.nanmax([r_raw, r_det])
    else:
        primary = float("nan")
        out["note"] = "no external map supplied"

    # self-map split-half: is the field spatially coherent at all? (map-source-free)
    lat0, lon0 = lat[0], lon[0]
    mx = np.radians(lon - lon0) * EARTH_RADIUS_M * np.cos(np.radians(lat0))
    my = np.radians(lat - lat0) * EARTH_RADIUS_M
    cell = 800.0
    ci = np.floor(mx / cell).astype(int)
    cj = np.floor(my / cell).astype(int)
    key = ci * 100003 + cj
    rng = np.random.default_rng(0)
    train = rng.random(len(f)) < 0.5
    sums = pd.Series(meas[train]).groupby(key[train]).sum()
    cnts = pd.Series(np.ones(train.sum())).groupby(key[train]).sum()
    cell_mean = (sums / cnts).to_dict()
    # predict test samples from their cell mean (fallback: nearest filled cell via mean of 4-neighborhood)
    pred_self = np.full(len(f), np.nan)
    for i in np.where(~train)[0]:
        k = key[i]
        if k in cell_mean:
            pred_self[i] = cell_mean[k]
        else:
            neigh = [key[i] + dk for dk in (-1, 1, -100003, 100003) if key[i] + dk in cell_mean]
            if neigh:
                pred_self[i] = np.mean([cell_mean[kk] for kk in neigh])
    r_self = _pearson(pred_self[~train], meas[~train])
    out.update({"r_selfmap": r_self,
                "selfmap_cells_used": int(len(cell_mean))})

    if synthetic:
        out["verdict"] = "SMOKE (synthetic — not evidence)"
        out["pass"] = None
    else:
        # criterion (00-worth-assessment): external correlation > 0.5 on >= 2 flights
        out["pass"] = bool(np.nanmax([r_raw, r_det]) > 0.5)
        out["verdict"] = ("PASS — anomaly signal correlates with the map"
                          if out["pass"] else
                          "CHECK — below 0.5: debug pipeline (altitude/continuation/map crop) "
                          "before concluding; also run A2 self-map")
    return out


# ============================================================================
# TEST B — slow-ramp spoof: INS auditor vs map-referenced auditor
# ============================================================================

def test_b(flight, amap, synthetic: bool = False, downsample: int = 2,
           ramp_m_per_min: float = 50.0, fa_per_hour: float = 0.5) -> dict:
    f = flight.iloc[::downsample].reset_index(drop=True).copy()
    f = ins_only_solution(f)
    t = f["time"].to_numpy()
    dt = float(np.median(np.diff(t)))
    n = len(f)
    out = {"test": "B", "mode": "synthetic-smoke" if synthetic else "real",
           "ramp_m_per_min": ramp_m_per_min}

    # --- attack: slow ramp starting at 25% of flight ------------------------
    k0 = int(0.25 * n)
    ramp = np.zeros(n)
    ramp[k0:] = (t[k0:] - t[k0]) / 60.0 * ramp_m_per_min          # meters north
    gnss_lat = f["lat"].to_numpy() + np.degrees(ramp / EARTH_RADIUS_M)
    gnss_lon = f["lon"].to_numpy()

    # --- reference 1: INS propagation (empirical error growth) --------------
    ins_err = horizontal_error_m(f["ins_lat"], f["ins_lon"], f["lat"], f["lon"])
    # --- reference 2: map-matched navigator --------------------------------
    anom = compute_anomaly(f, "stinger", synthetic)
    ekf = MagNavEKF(amap, float(f["lat"].iloc[0]), float(f["lon"].iloc[0]))
    est_lat, est_lon = ekf.run(f, anom)
    mag_err = horizontal_error_m(est_lat, est_lon, f["lat"], f["lon"])

    def audit(ref_lat, ref_lon, ref_err, name):
        """Equal-false-alarm-budget comparison: threshold from pre-attack quantiles."""
        d = horizontal_error_m(gnss_lat, gnss_lon, ref_lat, ref_lon)
        sigma = np.maximum(ref_err, 5.0)          # auditor's belief about its own error
        z = d / sigma
        pre = z[:k0]
        pre = pre[np.isfinite(pre)]
        # instantaneous threshold at the target false-alarm budget (pre-attack crossings)
        target_per_sample = fa_per_hour * dt / 3600.0
        k_thr = (float(np.quantile(pre, 1 - max(target_per_sample, 1.0 / max(len(pre), 1))))
                 if len(pre) else 3.0)
        if not np.isfinite(k_thr):
            k_thr = 3.0
        k_thr = max(k_thr, 3.0)
        # CUSUM on excess over k_thr/2 — catches slow ramps faster than instant test
        g, alarms, ttd = 0.0, [], None
        for i in range(n):
            if np.isfinite(z[i]):
                g = max(0.0, g + (z[i] - k_thr / 2) * (dt / 60.0))
            if (np.isfinite(z[i]) and z[i] > k_thr) or g > 6.0:
                alarms.append(i)
                if i >= k0 and ttd is None:
                    ttd = (t[i] - t[k0]) / 60.0       # minutes after attack start
        pre_alarms = sum(1 for i in alarms if i < k0)
        pre_hours = (t[k0] - t[0]) / 3600.0
        return {
            f"{name}_threshold_k": round(k_thr, 2),
            f"{name}_detect_latency_min": (round(float(ttd), 2) if ttd is not None else None),
            f"{name}_false_alarms_per_hour_pre": round(pre_alarms / pre_hours, 3) if pre_hours > 0 else None,
            f"{name}_sigma_end_m": round(float(sigma[-1]), 1),
        }

    out.update(audit(f["ins_lat"].to_numpy(), f["ins_lon"].to_numpy(), ins_err, "ins_auditor"))
    out.update(audit(est_lat, est_lon, mag_err, "mag_auditor"))
    out["ins_err_end_m"] = round(float(ins_err[-1]), 1)
    out["mag_err_end_m"] = round(float(mag_err[-1]), 1)

    ins_ttd = out["ins_auditor_detect_latency_min"]
    mag_ttd = out["mag_auditor_detect_latency_min"]
    if synthetic:
        out["verdict"] = "SMOKE (synthetic — not evidence)"
        out["pass"] = None
    else:
        mag_ok = mag_ttd is not None and mag_ttd < 5.0
        beats_ins = (ins_ttd is None) or (mag_ttd is not None and mag_ttd < ins_ttd)
        out["pass"] = bool(mag_ok and beats_ins)
        out["verdict"] = ("PASS — map-referenced auditor detects the ramp quickly; "
                          "INS auditor misses or is slower" if out["pass"] else
                          "CHECK — differentiation not demonstrated at these settings; "
                          "report honestly and consider the integrity/availability framing")
    return out


# ============================================================================
# TEST C — sensor tier: stinger vs in-cabin
# ============================================================================

def test_c(flight, amap, synthetic: bool = False, downsample: int = 2) -> dict:
    f = flight.iloc[::downsample].reset_index(drop=True)
    out = {"test": "C", "mode": "synthetic-smoke" if synthetic else "real"}
    results = {}
    for channel in ("stinger", "cabin"):
        anom = compute_anomaly(f, channel, synthetic)
        ekf = MagNavEKF(amap, float(f["lat"].iloc[0]), float(f["lon"].iloc[0]))
        est_lat, est_lon = ekf.run(f, anom)
        err = horizontal_error_m(est_lat, est_lon, f["lat"], f["lon"])
        pred = np.array([amap.sample(a, o) for a, o in zip(f["lat"], f["lon"])])
        results[channel] = {
            "pct_of_distance": percent_of_distance(err, f["lat"], f["lon"]),
            "cep50_m": cep(err, 50),
            "residual_std_nT": float(np.nanstd(anom - pred)),
        }
    for channel, metrics in results.items():
        for metric_name, value in metrics.items():
            out[f"{channel}_{metric_name}"] = value
    s = results["stinger"]["pct_of_distance"]
    c = results["cabin"]["pct_of_distance"]
    ratio = c / s if s and s > 0 else float("nan")
    out["degradation_ratio_cabin_vs_stinger"] = (round(float(ratio), 2)
                                                 if np.isfinite(ratio) else None)
    if synthetic:
        out["verdict"] = "SMOKE (synthetic — not evidence)"
        out["pass"] = None
    else:
        out["pass"] = bool(np.isfinite(ratio) and ratio < 3.0)
        out["verdict"] = ("PASS — cheap in-cabin sensor degrades <3x (sensor-tier story holds)"
                          if out["pass"] else
                          ("FAIL-LIKELY — >10x degradation => boom-mounted sensor required; "
                           "adjust venture BOM claims" if np.isfinite(ratio) and ratio > 10
                           else "BORDERLINE — 3-10x: boom sensor recommended, story stands"))
    return out


# ============================================================================
# Report
# ============================================================================

def write_report(results: list[dict], path=None) -> str:
    ensure_dirs()
    path = path or (RESULTS_DIR / "killtests_report.md")
    lines = ["# Kill-test report", ""]
    for r in results:
        lines += [f"## Test {r['test']} — {r.get('mode', '')}", "",
                  f"**Verdict: {r.get('verdict', '')}**", ""]
        lines += [f"- {k}: `{v}`" for k, v in r.items() if k not in ("test", "mode", "verdict")]
        lines.append("")
    txt = "\n".join(lines)
    with open(path, "w") as fh:
        fh.write(txt)
    print(f"\n[report] {path}")
    return txt
