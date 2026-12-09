"""Experimental position cross-check; no control, source selection or flight claims.

A caller must supply an independently sourced external position observation;
independence cannot be inferred or verified by this software. Never use a
scoring reference as a navigation input in a recorded-flight evaluation.
"""
from __future__ import annotations
from dataclasses import dataclass
import math
from .config import EARTH_RADIUS_M


@dataclass(frozen=True)
class PositionObservation:
    lat_deg: float
    lon_deg: float
    age_s: float

    def __post_init__(self):
        if not all(math.isfinite(float(x)) for x in (self.lat_deg, self.lon_deg, self.age_s)):
            raise ValueError('position and age must be finite')
        if not -90 <= self.lat_deg <= 90 or not -180 <= self.lon_deg <= 180 or self.age_s < 0:
            raise ValueError('position or age outside supported range')


def separation_m(a: PositionObservation, b: PositionObservation) -> float:
    # Haversine handles antimeridian and polar geometry without a local-plane
    # discontinuity; this is a spherical approximation, not a surveyed geodesic.
    dlat = math.radians(b.lat_deg - a.lat_deg)
    dlon = math.radians(b.lon_deg - a.lon_deg)
    h = (math.sin(dlat / 2) ** 2 + math.cos(math.radians(a.lat_deg)) *
         math.cos(math.radians(b.lat_deg)) * math.sin(dlon / 2) ** 2)
    return 2 * EARTH_RADIUS_M * math.asin(math.sqrt(min(1.0, max(0.0, h))))


def assess(auxiliary: PositionObservation | None, gnss: PositionObservation | None,
           ins: PositionObservation | None, *, threshold_m: float = 150.,
           max_age_s: float = 2.) -> dict[str, object]:
    """Compare fresh observations only; never identify a faulty source.

    Independence, synchronization, error bounds and the choice of threshold are
    not established by this function; an unavailable reference is not a pass.
    """
    if not math.isfinite(threshold_m) or threshold_m <= 0:
        raise ValueError('threshold_m must be finite and positive')
    if not math.isfinite(max_age_s) or max_age_s < 0:
        raise ValueError('max_age_s must be finite and nonnegative')
    result = {'status': 'REFERENCE_UNAVAILABLE', 'aux_gnss_m': None,
              'aux_ins_m': None, 'gnss_conflict': None, 'ins_conflict': None,
              'threshold_m': threshold_m,
              'note': 'Experimental separation only; reference independence and fault source unverified.'}
    if auxiliary is None or auxiliary.age_s > max_age_s:
        return result
    for name, observation in (('gnss', gnss), ('ins', ins)):
        if observation is not None and observation.age_s <= max_age_s:
            distance = separation_m(auxiliary, observation)
            result['aux_'+name+'_m'] = round(distance, 2)
            result[name+'_conflict'] = distance > threshold_m
    conflicts = [result['gnss_conflict'], result['ins_conflict']]
    result['status'] = ('NOT_EVALUATED' if conflicts == [None, None] else
                        'DISAGREEMENT' if any(x is True for x in conflicts) else
                        'PARTIAL_NO_DISAGREEMENT' if None in conflicts else 'NO_DISAGREEMENT')
    return result
