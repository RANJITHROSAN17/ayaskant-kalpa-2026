"""GNSS threat-model simulation — measurement-level attacks ONLY.

PRE-KICKOFF BASELINE (declared). Follows the FAA GPS & GNSS Interference Resource
Guide taxonomy (Dec 2025): jamming, static spoof, takeover/drift spoof, time jump.

HARD RULE: this module corrupts data streams in memory. Nothing is ever transmitted
over the air. RF-level spoofing (gps-sdr-sim, SDR hardware) is deliberately out of
scope for legality + competition rules. State this in the write-up.
"""
from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np

from .config import EARTH_RADIUS_M


@dataclass
class Attack:
    kind: str                 # "jamming" | "static_offset" | "drift_ramp" | "time_jump"
    start_s: float            # seconds into flight
    end_s: float | None = None
    offset_m: tuple[float, float] = (500.0, 0.0)   # (north, east) meters
    drift_m_per_min: float = 50.0                  # for drift_ramp
    time_jump_s: float = 30.0
    label: str = ""
    meta: dict = field(default_factory=dict)

    def __post_init__(self):
        if not self.label:
            self.label = self.kind


def _m_to_deg(dn_m: float, de_m: float, lat: float) -> tuple[float, float]:
    dlat = dn_m / EARTH_RADIUS_M * 180 / np.pi
    dlon = de_m / (EARTH_RADIUS_M * np.cos(np.radians(lat))) * 180 / np.pi
    return dlat, dlon


def apply_gnss_attack(flight, attack: Attack, rng: np.random.Generator | None = None):
    """Return (attacked_dataframe, attack_mask).

    Adds/overwrites columns: gnss_lat, gnss_lon, gnss_time (= truth channels corrupted).
    attack_mask marks epochs where GNSS is untrustworthy (for detection scoring).
    """
    rng = rng or np.random.default_rng(0)
    out = flight.copy()
    t = out["time"].to_numpy()
    t0 = t[0]
    end = attack.end_s if attack.end_s is not None else (t[-1] - t0)
    mask = (t - t0 >= attack.start_s) & (t - t0 <= end)

    out["gnss_lat"] = out["lat"].to_numpy().copy()
    out["gnss_lon"] = out["lon"].to_numpy().copy()
    out["gnss_time"] = out["time"].to_numpy().copy()

    if attack.kind == "jamming":
        # denial: measurements lost -> downstream sees dropout (mask + NaN)
        out.loc[mask, "gnss_lat"] = np.nan
        out.loc[mask, "gnss_lon"] = np.nan

    elif attack.kind == "static_offset":
        dlat, dlon = _m_to_deg(*attack.offset_m, float(out["lat"].iloc[0]))
        out.loc[mask, "gnss_lat"] = out.loc[mask, "gnss_lat"] + dlat
        out.loc[mask, "gnss_lon"] = out.loc[mask, "gnss_lon"] + dlon

    elif attack.kind == "drift_ramp":
        # takeover-style slow ramp: the classic "walk the receiver away" spoof
        mins = (t - t0 - attack.start_s) / 60.0
        ramp_m = np.clip(mins, 0, None) * attack.drift_m_per_min
        dn = np.where(mask, ramp_m, 0.0)
        dlat = dn / EARTH_RADIUS_M * 180 / np.pi
        out["gnss_lat"] = out["gnss_lat"].to_numpy() + dlat

    elif attack.kind == "time_jump":
        out.loc[mask, "gnss_time"] = out.loc[mask, "gnss_time"] + attack.time_jump_s

    else:
        raise ValueError(f"unknown attack kind: {attack.kind}")

    return out, mask


def default_attack_suite(flight_duration_s: float) -> list[Attack]:
    """Canonical suite used across experiments (same start times -> comparable)."""
    return [
        Attack("jamming", start_s=0.35 * flight_duration_s,
               end_s=0.55 * flight_duration_s, label="jamming"),
        Attack("static_offset", start_s=0.35 * flight_duration_s,
               offset_m=(500.0, 0.0), label="static_spoof_500m"),
        Attack("drift_ramp", start_s=0.25 * flight_duration_s,
               drift_m_per_min=50.0, label="drift_spoof_50m_per_min"),
        Attack("time_jump", start_s=0.35 * flight_duration_s, label="time_jump"),
    ]
