"""Tolles-Lawson aeromagnetic compensation — remove aircraft interference.

PRE-KICKOFF BASELINE (declared; established published method — MIT MagNav challenge
territory. We use it as infrastructure; the novelty lives in integrity.py).

Platform interference is 100-1000x larger than the ~10-100 nT anomaly signal
(Q-CTRL arXiv:2504.08167), so compensation quality gates everything downstream.

Tolles-Lawson model (classic 16-term form):
    T_interference = A·Bx + B·By + C·Bz
                   + D·Bx² + E·By² + F·Bz²
                   + G·BxBy + H·ByBz + I·BxBz
                   + J·dBx/dt + K·dBy/dt + L·dBz/dt
                   + (quadratic derivative terms if enabled)
Coefficients fit by least squares on calibration maneuvers where cabin and stinger
measurements can be differenced. Compensated = cabin − predicted interference.
"""
from __future__ import annotations

import numpy as np


def design_matrix(bx, by, bz, with_derivatives: bool = False, dt: float = 1.0):
    """Build the Tolles-Lawson regressor. Columns: 13 classic terms (+3 derivative)."""
    cols = [bx, by, bz,
            bx * bx, by * by, bz * bz,
            bx * by, by * bz, bx * bz]
    if with_derivatives:
        dbx = np.gradient(bx, dt)
        dby = np.gradient(by, dt)
        dbz = np.gradient(bz, dt)
        cols += [dbx, dby, dbz]
    return np.column_stack(cols)


def fit_tolles_lawson(
    bx, by, bz, interference_target, with_derivatives: bool = False, dt: float = 1.0
) -> np.ndarray:
    """Fit coefficients so that design_matrix @ coeffs ≈ interference_target.

    interference_target = (uncompensated cabin TMI) − (stinger reference TMI) on
    calibration segments. Returns coefficient vector.
    """
    X = design_matrix(bx, by, bz, with_derivatives, dt)
    y = np.asarray(interference_target, dtype=float)
    # ridge-ish guard against collinearity in real data
    lam = 1e-6 * np.trace(X.T @ X) / X.shape[1]
    coeffs, *_ = np.linalg.lstsq(X.T @ X + lam * np.eye(X.shape[1]), X.T @ y, rcond=None)
    return coeffs


def apply_compensation(bx, by, bz, coeffs, with_derivatives: bool = False, dt: float = 1.0):
    """Predicted interference series."""
    return design_matrix(bx, by, bz, with_derivatives, dt) @ coeffs


def compensate_flight(flight, cal_slice: slice | None = None, with_derivatives: bool = False):
    """Return (compensated_cabin_series, residual_std_vs_stinger, coeffs).

    Uses stinger as reference when available; if not, returns cabin unchanged with a
    warning (compensation impossible without a reference — report it honestly).
    """
    bx, by, bz = flight["bx"].to_numpy(), flight["by"].to_numpy(), flight["bz"].to_numpy()
    cabin = flight["mag_cabin"].to_numpy()

    if "mag_stinger" not in flight or flight["mag_stinger"].isna().all():
        print("[compensation] no stinger reference — skipping compensation (report as limitation)")
        return cabin, np.nan, None

    stinger = flight["mag_stinger"].to_numpy()
    t = flight["time"].to_numpy()
    dt = float(np.median(np.diff(t))) if len(t) > 1 else 1.0

    if cal_slice is None:
        cal_slice = slice(0, len(flight) // 4)   # first quarter as calibration segment

    interference_target = cabin - stinger
    coeffs = fit_tolles_lawson(
        bx[cal_slice], by[cal_slice], bz[cal_slice],
        interference_target[cal_slice], with_derivatives, dt,
    )
    predicted = apply_compensation(bx, by, bz, coeffs, with_derivatives, dt)
    compensated = cabin - predicted
    residual_std = float(np.std(compensated[cal_slice] - stinger[cal_slice]))
    print(f"[compensation] calibration residual std vs stinger: {residual_std:.1f} nT")
    return compensated, residual_std, coeffs
