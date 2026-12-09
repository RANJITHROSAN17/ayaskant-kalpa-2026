"""Causal magnetic-aided navigation and GNSS integrity monitoring.

EXPERIMENTAL ADVISORY SOFTWARE -- NOT FOR OPERATIONAL AIRCRAFT NAVIGATION.

The navigator is deliberately recursive: ``update`` uses only the current and
past samples. It combines an INS displacement prediction with a robust particle
filter over a local magnetic anomaly map. A separate conservative monitor compares
GNSS with the magnetic estimate. Uncertain magnetic solutions fall back to INS;
a rejected GNSS solution is never relabelled as a proven spoof.

Uncertainty values are engineering heuristics, not calibrated protection levels.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass, field, fields
import math
import numbers
from typing import Any

import numpy as np

from .config import EARTH_RADIUS_M
from .magnav import AnomalyMap, core_field_total


@dataclass(frozen=True)
class GnssFix:
    lat_deg: float
    lon_deg: float
    altitude_m: float | None = None
    age_s: float = 0.0


@dataclass(frozen=True)
class NavigationInput:
    """One timestamp-aligned, aircraft-compensated telemetry sample."""

    timestamp_s: float
    ins_lat_deg: float
    ins_lon_deg: float
    altitude_m: float
    velocity_north_mps: float
    velocity_east_mps: float
    raw_total_nt: float
    diurnal_nt: float = 0.0
    gnss: GnssFix | None = None

    def __post_init__(self) -> None:
        values = (
            self.timestamp_s, self.ins_lat_deg, self.ins_lon_deg, self.altitude_m,
            self.velocity_north_mps, self.velocity_east_mps, self.raw_total_nt,
            self.diurnal_nt,
        )
        if not all(math.isfinite(float(v)) for v in values):
            raise ValueError("all navigation input fields must be finite")
        if self.timestamp_s < 0:
            raise ValueError("timestamp_s must be non-negative")
        if not (-90 <= self.ins_lat_deg <= 90 and -180 <= self.ins_lon_deg <= 180):
            raise ValueError("INS latitude/longitude is outside valid degree ranges")
        if not (-1_500 <= self.altitude_m <= 30_000):
            raise ValueError("altitude_m is outside the supported range")
        if not 20_000 <= self.raw_total_nt <= 100_000:
            raise ValueError("raw_total_nt is outside the plausible compensated field range")
        if abs(self.diurnal_nt) > 5_000:
            raise ValueError("diurnal_nt is outside the supported correction range")
        if self.gnss is not None:
            g = self.gnss
            if not all(math.isfinite(float(v)) for v in (g.lat_deg, g.lon_deg, g.age_s)):
                raise ValueError("GNSS fields must be finite")
            if g.altitude_m is not None and not math.isfinite(float(g.altitude_m)):
                raise ValueError("GNSS altitude must be finite when supplied")
            if not (-90 <= g.lat_deg <= 90 and -180 <= g.lon_deg <= 180):
                raise ValueError("GNSS latitude/longitude is outside valid degree ranges")
            if g.age_s < 0:
                raise ValueError("GNSS age_s must be non-negative")


@dataclass(frozen=True)
class RealtimeConfig:
    particle_count: int = 512
    seed: int = 17
    initial_radius_m: float = 120.0
    rejuvenation_sigma_m: float = 300.0
    rejuvenation_fraction: float = 0.01
    process_sigma_mps: float = 0.20
    measurement_sigma_nt: float = 8.0
    robust_degrees_of_freedom: float = 5.0
    warmup_samples: int = 8
    min_ess_fraction: float = 0.15
    min_map_coverage: float = 0.65
    min_gradient_nt_per_m: float = 0.00025
    max_gap_s: float = 3.0
    max_sample_step_s: float = 10.0
    max_initial_offset_m: float = 250.0
    max_speed_mps: float = 180.0
    uncertainty_floor_m: float = 35.0
    max_magnetic_uncertainty_m: float = 750.0
    ins_drift_rate_mps: float = 0.5
    max_ins_uncertainty_m: float = 10_000.0
    reference_year_decimal: float = 2020.5
    gnss_sigma_m: float = 5.0
    gnss_max_age_s: float = 2.0
    nis_threshold: float = 13.82
    cusum_slack: float = 1.5
    cusum_threshold: float = 12.0
    # Recovery is checked against both MagNav and the short-term INS reference;
    # a broad MagNav covariance alone must not reinstate a rejected channel.
    recovery_max_disagreement_m: float = 150.0
    recovery_samples: int = 10
    # Provisional disagreement guard, not a calibrated integrity threshold.
    magnetic_ins_limit_m: float = 300.0
    magnetic_disagreement_samples: int = 3
    # Experimental display-only corridor; not an integrity bound or fault isolation.
    gnss_ins_advisory_base_m: float = 150.0
    gnss_ins_advisory_growth_mps: float = 0.5

    def __post_init__(self) -> None:
        # Reject NaNs, infinities, strings and booleans before threshold tests:
        # comparisons such as NaN <= 0 are false and can silently bypass them.
        for spec in fields(self):
            value = getattr(self, spec.name)
            if isinstance(value, bool) or not isinstance(value, numbers.Real) or not math.isfinite(value):
                raise ValueError(f"{spec.name} must be a finite number")
        for name in ("particle_count", "seed", "warmup_samples", "recovery_samples", "magnetic_disagreement_samples"):
            if not isinstance(getattr(self, name), numbers.Integral):
                raise ValueError(f"{name} must be an integer")
        if self.seed < 0:
            raise ValueError("seed must be nonnegative")
        if self.robust_degrees_of_freedom <= 0:
            raise ValueError("robust_degrees_of_freedom must be positive")
        if self.cusum_slack < 0:
            raise ValueError("cusum_slack must be nonnegative")
        if self.particle_count < 32:
            raise ValueError("particle_count must be at least 32")
        for name in ("initial_radius_m", "rejuvenation_sigma_m", "process_sigma_mps",
                     "measurement_sigma_nt", "max_gap_s", "max_sample_step_s",
                     "max_initial_offset_m", "uncertainty_floor_m"):
            if getattr(self, name) <= 0:
                raise ValueError(f"{name} must be positive")
        if not 0 <= self.rejuvenation_fraction <= 0.25:
            raise ValueError("rejuvenation_fraction must be between 0 and 0.25")
        if not 0 < self.min_ess_fraction <= 1 or not 0 < self.min_map_coverage <= 1:
            raise ValueError("ESS and coverage fractions must be in (0, 1]")
        if self.warmup_samples < 1 or self.recovery_samples < 1 or self.magnetic_disagreement_samples < 1:
            raise ValueError("warmup_samples and recovery_samples must be positive")
        if (not math.isfinite(self.gnss_ins_advisory_base_m) or self.gnss_ins_advisory_base_m <= 0
                or not math.isfinite(self.gnss_ins_advisory_growth_mps) or self.gnss_ins_advisory_growth_mps < 0):
            raise ValueError("GNSS/INS advisory corridor must be finite, with positive base and nonnegative growth")
        if not 1900 <= self.reference_year_decimal <= 2035:
            raise ValueError("reference_year_decimal must be between 1900 and 2035")
        for name in ("min_gradient_nt_per_m", "max_magnetic_uncertainty_m",
                     "ins_drift_rate_mps", "max_ins_uncertainty_m", "gnss_sigma_m",
                     "gnss_max_age_s", "nis_threshold", "cusum_threshold",
                     "recovery_max_disagreement_m", "magnetic_ins_limit_m"):
            if getattr(self, name) <= 0:
                raise ValueError(f"{name} must be positive")


@dataclass
class IntegrityState:
    status: str = "UNAVAILABLE"
    alarm: bool = False
    nis: float = 0.0
    cusum_positive: float = 0.0
    cusum_negative: float = 0.0
    recovery_streak: int = 0
    reason: str = "No GNSS observation received"


class IntegrityMonitor:
    """Conservative GNSS consistency monitor; never claims to identify an attacker."""

    def __init__(self, config: RealtimeConfig):
        self.config = config
        self.state = IntegrityState()

    def update(self, sample: NavigationInput, magnetic_position: tuple[float, float],
               magnetic_covariance: np.ndarray | None) -> dict[str, Any]:
        cfg = self.config
        gnss = sample.gnss
        if gnss is None or gnss.age_s > cfg.gnss_max_age_s:
            self.state.status = "UNAVAILABLE"
            self.state.reason = "GNSS unavailable or stale"
            self.state.recovery_streak = 0
            return asdict(self.state)

        dn = math.radians(gnss.lat_deg - magnetic_position[0]) * EARTH_RADIUS_M
        de = (math.radians(gnss.lon_deg - magnetic_position[1]) * EARTH_RADIUS_M
              * math.cos(math.radians(magnetic_position[0])))
        delta = np.array([dn, de], dtype=float)
        p_mag = (np.asarray(magnetic_covariance, float) if magnetic_covariance is not None
                 else np.eye(2) * cfg.max_magnetic_uncertainty_m ** 2)
        s = p_mag[:2, :2] + np.eye(2) * cfg.gnss_sigma_m ** 2
        try:
            eigenvalues, eigenvectors = np.linalg.eigh(s)
            eigenvalues = np.maximum(eigenvalues, 1e-6)
            inv_sqrt = (eigenvectors / np.sqrt(eigenvalues)) @ eigenvectors.T
        except np.linalg.LinAlgError:
            self.state = IntegrityState(alarm=True, reason="Invalid covariance; GNSS withheld")
            return asdict(self.state)
        z = inv_sqrt @ delta
        nis = float(delta @ (np.linalg.pinv(s) @ delta))
        self.state.cusum_positive = max(
            0.0, self.state.cusum_positive + float(np.max(z)) - cfg.cusum_slack)
        self.state.cusum_negative = max(
            0.0, self.state.cusum_negative + float(np.max(-z)) - cfg.cusum_slack)
        cusum = max(self.state.cusum_positive, self.state.cusum_negative)
        disagreement_m = float(np.linalg.norm(delta))
        ins_n = math.radians(gnss.lat_deg - sample.ins_lat_deg) * EARTH_RADIUS_M
        ins_e = (math.radians(gnss.lon_deg - sample.ins_lon_deg) * EARTH_RADIUS_M
                 * math.cos(math.radians(sample.ins_lat_deg)))
        gnss_to_ins_m = math.hypot(ins_n, ins_e)
        inconsistent = (nis > cfg.nis_threshold or cusum > cfg.cusum_threshold or
                        (self.state.alarm and
                         (disagreement_m > cfg.recovery_max_disagreement_m or
                          gnss_to_ins_m > cfg.recovery_max_disagreement_m)))

        if inconsistent:
            self.state.alarm = True
            self.state.status = "REJECTED_SUSPECT"
            self.state.recovery_streak = 0
            self.state.reason = "GNSS/magnetic disagreement; source not proven faulty"
        elif self.state.alarm:
            self.state.recovery_streak += 1
            if self.state.recovery_streak >= cfg.recovery_samples:
                self.state.alarm = False
                self.state.status = "ACCEPTED"
                self.state.recovery_streak = 0
                self.state.cusum_positive = self.state.cusum_negative = 0.0
                self.state.reason = "Consistent with magnetic estimate after recovery window"
            else:
                self.state.reason = "Awaiting sustained agreement before GNSS recovery"
        else:
            self.state.status = "ACCEPTED"
            self.state.reason = "No inconsistency detected"
        self.state.nis = nis
        return asdict(self.state)


@dataclass
class NavigationEstimate:
    schema_version: str
    status: str
    timestamp_s: float
    sample_count: int
    latitude_deg: float
    longitude_deg: float
    altitude_m: float
    source: str
    quality: str
    horizontal_uncertainty_m: float
    uncertainty_basis: str
    reasons: list[str]
    magnetic_available: bool
    magnetic_confidence: float
    map_coverage: float
    observability_nt_per_m: float
    effective_sample_size: float
    innovation_rms_nt: float
    pre_resampling_effective_sample_size: float | None = None
    particles_resampled: bool = False
    gnss_ins_separation_m: float | None = None
    gnss_ins_advisory_limit_m: float | None = None
    gnss_ins_advisory_conflict: bool | None = None
    magnetic_ins_disagreement_m: float | None = None
    magnetic_disagreement_alarm: bool = False
    magnetic_disagreement_pending: bool = False
    core_iteration: str = "current-sample estimated position"
    # Sensor provenance is unknown: missing explicit GNSS does not prove that
    # the supplied INS was unaided. Never assert GPS denial from this interface.
    gps_denied_after_initial_fix: bool | None = None
    explicit_gnss_received_after_initial_update: bool = False
    cold_start_supported: bool = False
    real_time: bool = True
    operational_use: bool = False
    integrity: dict[str, Any] = field(default_factory=dict)
    ins_latitude_deg: float = 0.0
    ins_longitude_deg: float = 0.0
    gnss_latitude_deg: float | None = None
    gnss_longitude_deg: float | None = None
    gnss_age_s: float | None = None

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


class RealtimeNavigator:
    """Recursive INS + robust particle-filter magnetic navigator.

    The only absolute position input is the declared initial fix. Subsequent
    position estimates use INS displacement, scalar magnetic observations, map
    samples, altitude and time. Ground truth is neither accepted nor required.
    """

    def __init__(self, amap: AnomalyMap, initial_lat: float, initial_lon: float,
                 map_name: str = "custom", config: RealtimeConfig | None = None):
        if not (-90 <= initial_lat <= 90 and -180 <= initial_lon <= 180):
            raise ValueError("initial fix is outside valid degree ranges")
        if abs(initial_lat) > 80:
            raise ValueError("the local equirectangular model supports latitudes below 80 degrees")
        if (amap.lat.ndim != 1 or amap.lon.ndim != 1 or len(amap.lat) < 2 or
                len(amap.lon) < 2 or amap.val.shape != (len(amap.lat), len(amap.lon))):
            raise ValueError("magnetic map must be a non-empty regular 2-D grid")
        if (not np.isfinite(amap.lat).all() or not np.isfinite(amap.lon).all() or
                not np.isfinite(amap.val).all() or
                np.any(np.diff(amap.lat) <= 0) or np.any(np.diff(amap.lon) <= 0)):
            raise ValueError("magnetic map axes must be finite, ascending and values finite")
        self.map = amap
        self.map_name = map_name
        self.initial_lat = float(initial_lat)
        self.initial_lon = float(initial_lon)
        self.config = config or RealtimeConfig()
        self.monitor = IntegrityMonitor(self.config)
        self.rng = np.random.default_rng(self.config.seed)
        self.sample_count = 0
        self._previous_ins: tuple[float, float] | None = None
        self._previous_time: float | None = None
        self._start_time: float | None = None
        self._gnss_seen_after_initial = False
        self._particles: np.ndarray | None = None
        self._last_estimate: NavigationEstimate | None = None
        self._last_magnetic_position: tuple[float, float] | None = None
        self._last_magnetic_covariance: np.ndarray | None = None
        self._magnetic_disagreement_streak = 0
        self._magnetic_disagreement_alarm = False

    def reset(self) -> None:
        self.rng = np.random.default_rng(self.config.seed)
        self.monitor = IntegrityMonitor(self.config)
        self.sample_count = 0
        self._previous_ins = None
        self._previous_time = None
        self._start_time = None
        self._gnss_seen_after_initial = False
        self._particles = None
        self._last_estimate = None
        self._last_magnetic_position = None
        self._last_magnetic_covariance = None
        self._magnetic_disagreement_streak = 0
        self._magnetic_disagreement_alarm = False

    def _to_geodetic(self, north_m: float, east_m: float) -> tuple[float, float]:
        lat = self.initial_lat + math.degrees(north_m / EARTH_RADIUS_M)
        lon = self.initial_lon + math.degrees(
            east_m / (EARTH_RADIUS_M * math.cos(math.radians(self.initial_lat))))
        return lat, lon

    def _to_local(self, lat: float, lon: float) -> tuple[float, float]:
        north = math.radians(lat - self.initial_lat) * EARTH_RADIUS_M
        east = (math.radians(lon - self.initial_lon) * EARTH_RADIUS_M
                * math.cos(math.radians(self.initial_lat)))
        return north, east

    def _map_samples(self, north: np.ndarray, east: np.ndarray) -> np.ndarray:
        lat = self.initial_lat + np.degrees(north / EARTH_RADIUS_M)
        lon = self.initial_lon + np.degrees(
            east / (EARTH_RADIUS_M * math.cos(math.radians(self.initial_lat))))
        i = np.searchsorted(self.map.lat, lat) - 1
        j = np.searchsorted(self.map.lon, lon) - 1
        valid = ((i >= 0) & (i < len(self.map.lat) - 1) &
                 (j >= 0) & (j < len(self.map.lon) - 1))
        i = np.clip(i, 0, len(self.map.lat) - 2)
        j = np.clip(j, 0, len(self.map.lon) - 2)
        t = (lat - self.map.lat[i]) / (self.map.lat[i + 1] - self.map.lat[i])
        u = (lon - self.map.lon[j]) / (self.map.lon[j + 1] - self.map.lon[j])
        v = self.map.val
        sampled = ((1 - t) * (1 - u) * v[i, j] + t * (1 - u) * v[i + 1, j] +
                   (1 - t) * u * v[i, j + 1] + t * u * v[i + 1, j + 1])
        return np.where(valid, sampled, np.nan)

    def _gradient(self, north: float, east: float) -> float:
        step = 200.0
        dn = (self._map_samples(np.array([north + step]), np.array([east]))[0] -
              self._map_samples(np.array([north - step]), np.array([east]))[0]) / (2 * step)
        de = (self._map_samples(np.array([north]), np.array([east + step]))[0] -
              self._map_samples(np.array([north]), np.array([east - step]))[0]) / (2 * step)
        if not (np.isfinite(dn) and np.isfinite(de)):
            return 0.0
        return float(math.hypot(dn, de))

    @staticmethod
    def _resample(particles: np.ndarray, weights: np.ndarray, count: int) -> np.ndarray:
        positions = (np.arange(count) + 0.5) / count
        cumulative = np.cumsum(weights)
        cumulative[-1] = 1.0
        indices = np.searchsorted(cumulative, positions)
        return particles[indices].copy()

    def _ess_gate_rejects(self, post_ess: float, pre_ess: float | None) -> bool:
        """Legacy post-resampling gate; isolated for controlled research comparisons."""
        return post_ess < self.config.min_ess_fraction * self.config.particle_count

    def _disagreement_candidate_usable(self, magnetic_available: bool, reasons: list[str]) -> bool:
        """Production behavior: only available magnetic estimates count toward the guard."""
        return magnetic_available

    def update(self, sample: NavigationInput) -> NavigationEstimate:
        cfg = self.config
        ins_n, ins_e = self._to_local(sample.ins_lat_deg, sample.ins_lon_deg)
        dt = 1.0 if self._previous_time is None else sample.timestamp_s - self._previous_time
        reasons: list[str] = []

        if self._previous_time is not None and dt <= 0:
            raise ValueError("timestamps must be strictly increasing")
        if dt > cfg.max_sample_step_s:
            raise ValueError(f"sample gap {dt:.3f}s exceeds maximum {cfg.max_sample_step_s}s")

        if self._previous_ins is None:
            initial_offset = math.hypot(ins_n, ins_e)
            if initial_offset > cfg.max_initial_offset_m:
                raise ValueError(
                    f"first INS sample is {initial_offset:.1f} m from the declared fix; "
                    f"maximum is {cfg.max_initial_offset_m:.1f} m")
            self._particles = self.rng.normal(
                0.0, cfg.initial_radius_m / 2.0, (cfg.particle_count, 2))
        else:
            dn = ins_n - self._previous_ins[0]
            de = ins_e - self._previous_ins[1]
            displacement = math.hypot(dn, de)
            max_displacement = cfg.max_speed_mps * dt
            if displacement > max_displacement:
                raise ValueError(
                    f"INS displacement implies {displacement / dt:.1f} m/s; "
                    f"maximum supported speed is {cfg.max_speed_mps:.1f} m/s")
            assert self._particles is not None
            self._particles += np.array([dn, de])
            self._particles += self.rng.normal(
                0.0, cfg.process_sigma_mps * math.sqrt(dt), self._particles.shape)
            rejuvenate_count = max(1, int(cfg.particle_count * cfg.rejuvenation_fraction))
            indices = self.rng.choice(cfg.particle_count, rejuvenate_count, replace=False)
            self._particles[indices] = np.column_stack((
                ins_n + self.rng.normal(0, cfg.rejuvenation_sigma_m, rejuvenate_count),
                ins_e + self.rng.normal(0, cfg.rejuvenation_sigma_m, rejuvenate_count)))

        assert self._particles is not None
        self.sample_count += 1
        map_values = self._map_samples(self._particles[:, 0], self._particles[:, 1])
        valid_map = np.isfinite(map_values)

        # IGRF is smooth on the scale of the local particle cloud. Evaluating it
        # at the current INS position once per sample keeps the update causal and
        # inexpensive; the residual map gradient still provides position content.
        core = float(np.ravel(core_field_total(
            sample.ins_lat_deg, sample.ins_lon_deg, sample.altitude_m,
            cfg.reference_year_decimal))[0])
        residual = sample.raw_total_nt - sample.diurnal_nt - core - map_values
        dof = cfg.robust_degrees_of_freedom
        variance = dof * cfg.measurement_sigma_nt ** 2
        log_weights = -0.5 * (dof + 1.0) * np.log1p(np.square(residual) / variance)
        log_weights[~valid_map] = -np.inf
        pre_resampling_ess: float | None = None
        particles_resampled = False
        if not np.isfinite(log_weights).any():
            weights = np.zeros(cfg.particle_count)
            weights[:] = 1.0 / cfg.particle_count
            coverage = 0.0
            innovation_rms = float("nan")
            magnetic_available = False
            reasons.append("No magnetic map coverage around the predicted track")
        else:
            log_weights -= np.max(log_weights)
            weights = np.exp(log_weights)
            weights /= weights.sum()
            # Normalized in-map weights sum to one even when most particles
            # lie outside coverage; count particles before resampling.
            coverage = float(np.mean(valid_map))
            finite_residual = residual[valid_map & np.isfinite(residual)]
            innovation_rms = (float(np.sqrt(np.sum(
                weights[valid_map] * np.square(finite_residual))))
                if len(finite_residual) else float("nan"))
            ess = float(1.0 / max(np.square(weights).sum(), 1e-15))
            pre_resampling_ess = ess
            if ess < cfg.min_ess_fraction * cfg.particle_count:
                particles_resampled = True
                self._particles = self._resample(self._particles, weights, cfg.particle_count)
                self._particles += self.rng.normal(0.0, 2.0, self._particles.shape)
                weights = np.full(cfg.particle_count, 1.0 / cfg.particle_count)
            magnetic_available = True

        weighted = weights @ self._particles
        centered = self._particles - weighted
        covariance = (centered * weights[:, None]).T @ centered
        covariance += np.eye(2) * 1e-6
        magnetic_position = self._to_geodetic(float(weighted[0]), float(weighted[1]))
        self._last_magnetic_position = magnetic_position
        self._last_magnetic_covariance = covariance
        gradient = self._gradient(float(weighted[0]), float(weighted[1]))
        max_variance = float(np.linalg.eigvalsh(covariance)[-1])
        uncertainty = max(cfg.uncertainty_floor_m, 3.0 * math.sqrt(max(max_variance, 0.0)))
        ess = float(1.0 / max(np.square(weights).sum(), 1e-15))
        confidence_terms = (
            ess / cfg.particle_count / cfg.min_ess_fraction,
            coverage / cfg.min_map_coverage,
            gradient / cfg.min_gradient_nt_per_m,
            cfg.max_magnetic_uncertainty_m / max(uncertainty, 1e-6),
        )
        confidence = float(100.0 * np.clip(min(confidence_terms), 0.0, 1.0))

        if self.sample_count <= cfg.warmup_samples:
            magnetic_available = False
            reasons.append("Magnetic filter warm-up; INS position shown")
        if coverage < cfg.min_map_coverage:
            magnetic_available = False
            reasons.append("Insufficient magnetic map coverage")
        if self._ess_gate_rejects(ess, pre_resampling_ess):
            magnetic_available = False
            reasons.append("Magnetic hypotheses are too dispersed")
        if gradient < cfg.min_gradient_nt_per_m:
            magnetic_available = False
            reasons.append("Magnetic terrain lacks position information")
        if uncertainty > cfg.max_magnetic_uncertainty_m:
            magnetic_available = False
            reasons.append("Magnetic position uncertainty exceeds advisory limit")

        if dt > cfg.max_gap_s:
            magnetic_available = False
            reasons.append("Telemetry gap exceeded magnetic update limit")

        # A separate INS comparison can identify some large inconsistencies,
        # but cannot say which source is wrong. Only count usable magnetic
        # solutions, latch after sustained disagreement, and require reset.
        disagreement = (math.hypot(float(weighted[0]) - ins_n, float(weighted[1]) - ins_e)
                        if np.isfinite(weighted).all() and np.any(valid_map) else None)
        disagreement_pending = (self._disagreement_candidate_usable(magnetic_available, reasons)
                                and disagreement is not None
                                and disagreement > cfg.magnetic_ins_limit_m)
        if disagreement_pending:
            self._magnetic_disagreement_streak += 1
            # Do not expose an inconsistent magnetic estimate while awaiting
            # the latch. This does not imply that INS is the correct source.
            magnetic_available = False
            reasons.append("Magnetic/INS disagreement; source of error unknown")
            if self._magnetic_disagreement_streak >= cfg.magnetic_disagreement_samples:
                self._magnetic_disagreement_alarm = True
        else:
            self._magnetic_disagreement_streak = 0
        if self._magnetic_disagreement_alarm:
            magnetic_available = False
            reasons.append("Magnetic/INS disagreement latched; source of error unknown; reset required")
        if not magnetic_available:
            confidence = 0.0

        elapsed = sample.timestamp_s - (self._start_time if self._start_time is not None else sample.timestamp_s)
        ins_uncertainty = min(cfg.max_ins_uncertainty_m,
                              cfg.uncertainty_floor_m + cfg.ins_drift_rate_mps * elapsed)
        gnss_fresh = sample.gnss is not None and sample.gnss.age_s <= cfg.gnss_max_age_s
        gnss_ins_separation = None
        gnss_ins_limit = None
        gnss_ins_conflict = None
        if gnss_fresh:
            gnss_n, gnss_e = self._to_local(sample.gnss.lat_deg, sample.gnss.lon_deg)
            gnss_ins_separation = math.hypot(gnss_n - ins_n, gnss_e - ins_e)
            # This corridor is only a provisional warning threshold. It cannot
            # determine which input is wrong, or detect a shared GNSS/INS fault.
            since_start = sample.timestamp_s - (self._start_time if self._start_time is not None else sample.timestamp_s)
            gnss_ins_limit = cfg.gnss_ins_advisory_base_m + cfg.gnss_ins_advisory_growth_mps * since_start
            gnss_ins_conflict = gnss_ins_separation > gnss_ins_limit

        if magnetic_available:
            integrity = self.monitor.update(sample, magnetic_position, covariance)
        else:
            if not gnss_fresh:
                # Keep any rejection latched, but never present a missing or stale fix
                # as an available position just because MagNav is unavailable.
                integrity = asdict(self.monitor.state)
                integrity["status"] = "UNAVAILABLE"
                integrity["reason"] = "GNSS unavailable or stale; magnetic reference unavailable"
            elif self.monitor.state.alarm:
                # Loss of the magnetic reference must not erase an outstanding
                # rejection or accidentally reinstate the rejected GNSS channel.
                integrity = asdict(self.monitor.state)
                integrity["reason"] = "GNSS remains withheld; magnetic reference unavailable"
            else:
                integrity = asdict(IntegrityState(
                    status="NOT_EVALUATED",
                    reason="Magnetic reference unavailable; GNSS not cross-checked",
                ))
                self.monitor.state = IntegrityState(**integrity)
        gnss_accepted = gnss_fresh and (integrity["status"] == "ACCEPTED" or
                         (integrity["status"] == "NOT_EVALUATED" and not integrity["alarm"]))

        if gnss_accepted and sample.gnss is not None:
            lat, lon = sample.gnss.lat_deg, sample.gnss.lon_deg
            source = "GNSS"
            uncertainty = max(cfg.gnss_sigma_m * 3.0, 15.0)
            uncertainty_basis = "heuristic GNSS floor; not receiver-integrity certified"
            quality = "CAUTION" if integrity["status"] == "NOT_EVALUATED" else "EXPERIMENTAL"
            if quality == "CAUTION":
                uncertainty_basis = "heuristic GNSS floor only; position not cross-checked, not an error bound"
                reasons.append(integrity["reason"])
        elif magnetic_available:
            lat, lon = magnetic_position
            source = "MAGNETIC"
            uncertainty_basis = "3-sigma particle dispersion with engineering floor; uncalibrated"
            quality = "EXPERIMENTAL"
            if not gnss_accepted:
                quality = "CAUTION"
                reasons.append(integrity["reason"])
        else:
            lat, lon = sample.ins_lat_deg, sample.ins_lon_deg
            source = "INS"
            uncertainty = ins_uncertainty
            uncertainty_basis = "configured drift heuristic since initial fix; uncalibrated"
            quality = "CAUTION"
            reasons.append("INS-only dead reckoning; magnetic aiding unavailable")

        if gnss_ins_conflict:
            quality = "CAUTION"
            uncertainty_basis = "uncalibrated heuristic; source disagreement, not an error bound"
            reasons.append("GNSS/INS separation exceeds uncalibrated advisory corridor; source of error unknown")

        if (gnss_ins_conflict or self._magnetic_disagreement_alarm or disagreement_pending or
                (source == "INS" and (not gnss_accepted or not magnetic_available))):
            status = "DEGRADED"
        else:
            status = "EXPERIMENTAL_ADVISORY"

        estimate = NavigationEstimate(
            schema_version="1.0", status=status, timestamp_s=sample.timestamp_s,
            sample_count=self.sample_count, latitude_deg=lat, longitude_deg=lon,
            altitude_m=sample.altitude_m, source=source, quality=quality,
            horizontal_uncertainty_m=round(float(uncertainty), 2),
            uncertainty_basis=uncertainty_basis, reasons=list(dict.fromkeys(reasons)),
            magnetic_available=magnetic_available,
            gnss_ins_separation_m=(round(gnss_ins_separation, 2) if gnss_ins_separation is not None else None),
            gnss_ins_advisory_limit_m=(round(gnss_ins_limit, 2) if gnss_ins_limit is not None else None),
            gnss_ins_advisory_conflict=gnss_ins_conflict,
            magnetic_ins_disagreement_m=(round(disagreement, 2) if disagreement is not None else None),
            magnetic_disagreement_alarm=self._magnetic_disagreement_alarm,
            magnetic_disagreement_pending=disagreement_pending,
            magnetic_confidence=round(float(confidence), 1), map_coverage=round(coverage, 4),
            observability_nt_per_m=round(gradient, 7), effective_sample_size=round(ess, 1),
            pre_resampling_effective_sample_size=(round(pre_resampling_ess, 1) if pre_resampling_ess is not None else None),
            particles_resampled=particles_resampled,
            innovation_rms_nt=(round(innovation_rms, 3) if math.isfinite(innovation_rms) else None),
            integrity=integrity,
            explicit_gnss_received_after_initial_update=(
                self._gnss_seen_after_initial or (self.sample_count > 1 and sample.gnss is not None)),
            ins_latitude_deg=sample.ins_lat_deg, ins_longitude_deg=sample.ins_lon_deg,
            gnss_latitude_deg=(sample.gnss.lat_deg if sample.gnss is not None else None),
            gnss_longitude_deg=(sample.gnss.lon_deg if sample.gnss is not None else None),
            gnss_age_s=(sample.gnss.age_s if sample.gnss is not None else None),
        )
        self._previous_ins = (ins_n, ins_e)
        self._previous_time = sample.timestamp_s
        if self._start_time is None:
            self._start_time = sample.timestamp_s
        if self.sample_count > 1 and sample.gnss is not None:
            self._gnss_seen_after_initial = True
        self._last_estimate = estimate
        return estimate

    @property
    def last_estimate(self) -> NavigationEstimate | None:
        return self._last_estimate
