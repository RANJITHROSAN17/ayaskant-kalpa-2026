"""Global configuration and conventions.

PRE-KICKOFF BASELINE (declared). Units: nT, meters, degrees, seconds.
"""
from pathlib import Path

# --- paths -----------------------------------------------------------------
ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
FLIGHT_DIR = DATA_DIR / "flights"
MAP_DIR = DATA_DIR / "maps"
RESULTS_DIR = ROOT / "results"
FIGURES_DIR = RESULTS_DIR / "figures"

# --- conventions -----------------------------------------------------------
MAG_UNIT = "nT"
ERROR_CONVENTION = "percent_of_distance"   # Q-CTRL convention; report everywhere

# Geodesy constants (WGS-84 mean values are fine at flight scale)
EARTH_RADIUS_M = 6_371_000.0

# Dev/eval split — DO NOT tune on eval flights
DEV_FLIGHTS = ["Flt1002"]
EVAL_FLIGHTS = ["Flt1007", "Flt2001"]

# Flight data expected schema (aliases normalized in data.py — check the Zenodo
# datasheet and extend KEY_ALIASES if a field name differs).
EXPECTED_CHANNELS = [
    "time", "lat", "lon", "alt",
    "vn", "ve", "vd",            # INS NED velocities
    "phi", "theta", "psi",       # roll, pitch, yaw (rad)
    "mag_cabin",                 # in-cabin scalar magnetometer (uncompensated)
    "mag_stinger",               # tail-boom reference (clean) — exists in train files
    "bx", "by", "bz",            # fluxgate vector magnetometer
    "baro_alt",
]


def ensure_dirs() -> None:
    for d in (DATA_DIR, FLIGHT_DIR, MAP_DIR, RESULTS_DIR, FIGURES_DIR):
        d.mkdir(parents=True, exist_ok=True)
