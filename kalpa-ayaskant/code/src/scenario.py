"""Deterministic synthetic telemetry for tests, benchmarks and the live demo.

Truth is available to the scenario generator and to offline scoring only. It is
never passed to RealtimeNavigator.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
import math

import numpy as np

from .config import EARTH_RADIUS_M
from .magnav import AnomalyMap, core_field_total
from .realtime import GnssFix, NavigationInput


@dataclass(frozen=True)
class ScenarioConfig:
    duration_s: float = 240.0
    sample_rate_hz: float = 1.0
    drift_north_mps: float = 0.8
    drift_east_mps: float = -0.5
    noise_sigma_nt: float = 5.0
    attack: str = "none"
    attack_start_s: float = 30.0
    drift_attack_m_per_min: float = 60.0
    seed: int = 23
    initial_ins_offset_n_m: float = 2.0
    initial_ins_offset_e_m: float = -1.0
    diurnal_amplitude_nt: float = 2.0


class SyntheticScenario:
    """A smooth airborne route whose observations are generated from a real map."""

    def __init__(self, amap: AnomalyMap, initial_lat: float, initial_lon: float,
                 altitude_m: float, config: ScenarioConfig | None = None):
        self.map = amap
        self.initial_lat = float(initial_lat)
        self.initial_lon = float(initial_lon)
        self.altitude_m = float(altitude_m)
        self.config = config or ScenarioConfig()
        self.rng = np.random.default_rng(self.config.seed)
        self.count = int(self.config.duration_s * self.config.sample_rate_hz)
        self._cos_lat = math.cos(math.radians(initial_lat))

    def truth_local(self, index: int) -> tuple[float, float, float, float]:
        t = index / self.config.sample_rate_hz
        north = 5_500.0 * math.sin(t / 85.0) + 250.0 * math.sin(t / 17.0)
        east = 7_000.0 * math.sin(t / 125.0) + 200.0 * (math.cos(t / 23.0) - 1.0)
        vn = 5_500.0 / 85.0 * math.cos(t / 85.0) + 250.0 / 17.0 * math.cos(t / 17.0)
        ve = 7_000.0 / 125.0 * math.cos(t / 125.0) - 200.0 / 23.0 * math.sin(t / 23.0)
        return north, east, vn, ve

    def _geodetic(self, north: float, east: float) -> tuple[float, float]:
        return (
            self.initial_lat + math.degrees(north / EARTH_RADIUS_M),
            self.initial_lon + math.degrees(east / (EARTH_RADIUS_M * self._cos_lat)),
        )

    def _map_at(self, north: float, east: float) -> float:
        lat, lon = self._geodetic(north, east)
        return float(self.map.sample(lat, lon))

    def sample(self, index: int) -> tuple[NavigationInput, dict[str, float]]:
        if not 0 <= index < self.count:
            raise IndexError("scenario sample index out of range")
        cfg = self.config
        t = index / cfg.sample_rate_hz
        north, east, vn, ve = self.truth_local(index)
        truth_lat, truth_lon = self._geodetic(north, east)
        ins_lat, ins_lon = self._geodetic(
            north + cfg.initial_ins_offset_n_m + cfg.drift_north_mps * t,
            east + cfg.initial_ins_offset_e_m + cfg.drift_east_mps * t,
        )
        diurnal = cfg.diurnal_amplitude_nt * math.sin(t / 90.0)
        core = float(np.ravel(core_field_total(
            truth_lat, truth_lon, self.altitude_m, 2020.5))[0])
        anomaly = self._map_at(north, east)
        if not math.isfinite(anomaly):
            raise ValueError("synthetic route leaves the selected magnetic map")
        raw = core + anomaly + diurnal + float(self.rng.normal(0.0, cfg.noise_sigma_nt))

        gnss = None
        if cfg.attack == "jamming" and t >= cfg.attack_start_s:
            pass
        else:
            attack_north = attack_east = 0.0
            if cfg.attack in ("drift", "static") and t >= cfg.attack_start_s:
                if cfg.attack == "drift":
                    attack_north = (t - cfg.attack_start_s) / 60.0 * cfg.drift_attack_m_per_min
                else:
                    attack_north = 500.0
            gnss_lat, gnss_lon = self._geodetic(
                north + attack_north, east + attack_east)
            gnss = GnssFix(gnss_lat, gnss_lon, self.altitude_m)

        sample = NavigationInput(
            timestamp_s=t, ins_lat_deg=ins_lat, ins_lon_deg=ins_lon,
            altitude_m=self.altitude_m, velocity_north_mps=vn, velocity_east_mps=ve,
            raw_total_nt=raw, diurnal_nt=diurnal, gnss=gnss,
        )
        truth = {
            "timestamp_s": t, "latitude_deg": truth_lat, "longitude_deg": truth_lon,
            "north_m": north, "east_m": east, "anomaly_nt": anomaly,
            "core_field_nt": core,
        }
        return sample, truth


def horizontal_error_m(a_lat: float, a_lon: float, b_lat: float, b_lon: float) -> float:
    return math.hypot(
        math.radians(a_lat - b_lat) * EARTH_RADIUS_M,
        math.radians(a_lon - b_lon) * EARTH_RADIUS_M * math.cos(math.radians(b_lat)),
    )
