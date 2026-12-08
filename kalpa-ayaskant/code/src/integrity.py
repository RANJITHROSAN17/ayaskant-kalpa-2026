"""PARAKH — two-way integrity monitoring.  ⚠️ REFERENCE SKETCH ONLY ⚠️

Status: this is a MINIMAL reference sketch written pre-kickoff (DECLARED as such).
The kickoff build (16 Jan, hours 11:00–17:30) replaces this module with the full
implementation per `specs/PARAKH_spec.md`: windowed tests, CUSUM, hysteresis,
protection levels, full fault isolation. Keep this sketch simple and correct —
the algorithmic novelty must be authored inside the 36-hour window.

Sketch contains: NIS consistency test + one-sided CUSUM + observability-gated
classification. Enough to validate the plumbing end-to-end before kickoff.
"""
from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np


@dataclass
class ParakhState:
    """Persistent monitor state across epochs."""
    g_cusum: float = 0.0
    alarm: bool = False
    last_class: str = "NOMINAL"
    cooldown: int = 0
    history: list = field(default_factory=list)


def nis_test(delta: np.ndarray, S: np.ndarray, alpha: float = 1e-3) -> tuple[bool, float]:
    """Normalized innovation squared vs chi-square(2).

    delta = x_gnss - x_magnav (2-D horizontal), S = P_g + P_m + Q_win.
    Returns (alarm?, test statistic). Threshold: chi2.ppf(1-alpha, 2).
    """
    from scipy.stats import chi2
    Sinv = np.linalg.pinv(S)
    T = float(delta.T @ Sinv @ delta)
    return T > chi2.ppf(1.0 - alpha, 2), T


def cusum_test(delta_norm: float, state: ParakhState, nu: float = 0.5, h: float = 8.0) -> bool:
    """One-sided CUSUM on normalized innovation magnitude — catches slow drift spoofing
    that instantaneous tests miss (FAA: takeover spoofing ramps in slowly)."""
    state.g_cusum = max(0.0, state.g_cusum + delta_norm - nu)
    return state.g_cusum > h


def classify_fault(observability: float, nis_alarm: bool, cusum_alarm: bool) -> str:
    """Two-way isolation, sketch version:
    - disagreement + high map observability -> GNSS is lying (spoof/jam)
    - disagreement + low observability      -> map/mag degraded (AMISS territory)
    """
    if not (nis_alarm or cusum_alarm):
        return "NOMINAL"
    if observability >= 1.0:
        return "GNSS_FAULT"
    if observability >= 0.3:
        return "GNSS_FAULT_SUSPECTED"      # ambiguous band -> tighten in spec build
    return "MAP_FAULT"


def parakh_step(
    x_gnss: np.ndarray,
    P_gnss: np.ndarray,
    x_magnav: np.ndarray,
    P_magnav: np.ndarray,
    observability: float,
    state: ParakhState | None = None,
    alpha: float = 1e-3,
) -> dict:
    """One monitoring epoch. Returns dict(decision, alarm, classification, T, pl_hint).

    decision: "FUSED" | "MAGNAV_ONLY" | "GNSS_ONLY" | "DEGRADED_INS"
    pl_hint: crude protection-level placeholder (full estimator in spec build).
    """
    state = state or ParakhState()
    delta = np.asarray(x_gnss[:2], float) - np.asarray(x_magnav[:2], float)
    S = np.asarray(P_gnss)[:2, :2] + np.asarray(P_magnav)[:2, :2]

    alarm_nis, T = nis_test(delta, S, alpha)
    delta_norm = float(np.sqrt(max(T, 0.0)))
    alarm_cusum = cusum_test(delta_norm, state)
    alarm = alarm_nis or alarm_cusum

    classification = classify_fault(observability, alarm_nis, alarm_cusum)
    if classification == "GNSS_FAULT":
        decision = "MAGNAV_ONLY"
    elif classification == "MAP_FAULT":
        decision = "GNSS_ONLY"
    elif classification == "GNSS_FAULT_SUSPECTED":
        decision = "FUSED_DEGRADED"
    else:
        decision = "FUSED"

    # crude PL placeholder: k-sigma of the trusted channel
    k = 3.0
    P_trusted = P_magnav if decision == "MAGNAV_ONLY" else P_gnss
    pl_hint = float(k * np.sqrt(max(np.trace(P_trusted), 0.0)))

    state.alarm = alarm
    state.last_class = classification
    state.history.append({"T": T, "class": classification, "decision": decision})
    return {"decision": decision, "alarm": alarm, "classification": classification,
            "T": T, "pl_hint": pl_hint, "state": state}
