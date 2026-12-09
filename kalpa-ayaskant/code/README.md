# Ayaskant — Code Infrastructure (PRE-KICKOFF, DECLARED)

> **GPS-denied validation status:** the checked-in `results/` report is an archived legacy run whose IGRF correction used recorded reference positions and passed coordinates to `ppigrf` in the wrong order. `run_full_test_suite.py` now has an experimental reference-track-free estimator after a single initial fix, with iterative IGRF at INS/MagNav positions. The revised real-data results have **not yet been regenerated or verified**. Read [`GPS_DENIED_VALIDATION.md`](GPS_DENIED_VALIDATION.md) and do not present the archived metrics as end-to-end GPS-denied proof.

This directory is the **pre-kickoff baseline infrastructure** declared under the rules:
public data acquisition, established baselines (INS, Tolles-Lawson, EKF map-matching),
the spoofing threat-model harness, and metrics. The **PARAKH integrity algorithm's final
implementation is built at kickoff** (see `specs/PARAKH_spec.md` — that spec is the blueprint).

## Live experimental advisory service

A causal real-time navigator and pilot console are now available:

```bash
python -m pip install -r requirements.txt
python service.py --host 0.0.0.0 --port 8000 --map Perth_800
```

Open `http://localhost:8000`. The service includes authenticated telemetry/SSE endpoints, a synthetic live replay, magnetic-route analysis, and explicit GNSS/MAGNETIC/INS degradation states. Read [`REALTIME.md`](REALTIME.md) and [`../../pilot-console/README.md`](../../pilot-console/README.md) before use. This is **not operational or certified aircraft navigation**.

Run the complete regression suite and optional synthetic real-time benchmark:

```bash
python -m unittest discover -s tests -v
python run_realtime_benchmark.py
python run_route_analysis.py route.csv --map Perth_800 --output results/route.json
```

## ⚡ KILL-TESTS — run these FIRST (they gate the go/no-go decision)

Per `docs/00-worth-assessment.md`: Tests A/B/C decide whether the project is real
before you spend the full 120 prep hours. **Smoke-test the harness today (no data needed):**

```bash
python run_killtests.py --test all --synthetic     # verifies harness logic — NOT evidence
```

Then, as data lands (real gates — exit code 0 = all pass):

```bash
# Test A — signal existence (works even before maps arrive, via self-map mode)
python run_killtests.py --test a --flight Flt1002
python run_killtests.py --test a --flight Flt1002 --map data/maps/ottawa.csv   # external map

# Test B — slow-ramp spoof: does the mag auditor beat the INS auditor?
python run_killtests.py --test b --flight Flt1002 --map data/maps/ottawa.csv

# Test C — sensor tier: stinger vs in-cabin degradation (<3x pass / >10x boom-only)
python run_killtests.py --test c --flight Flt1002 --map data/maps/ottawa.csv
```

Pass criteria live in `docs/00-worth-assessment.md`. Reports land in `results/killtests_report.md`.
Map sources: the MagNav.jl Ottawa region map (if included with the challenge artifacts) or an
EMAG2v3 crop saved as CSV with columns `lat,lon,value`.

## GPS-denied estimator tests

After installing the requirements, run the regression suite:

```bash
python -m unittest discover -s tests -v
```

The tests check that the estimator API does not accept a reference trajectory, IGRF is recomputed at the estimated track, `ppigrf` is called in longitude/latitude order, and non-convergence is surfaced. They are unit tests—not a substitute for rerunning the real-flight data. See [`GPS_DENIED_VALIDATION.md`](GPS_DENIED_VALIDATION.md).

## Setup (Week 0)

```bash
cd code
python3.11 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python run_baselines.py --help     # sanity check
```

## Data acquisition (start tonight — 4.5 GB runs long)

1. **DAF-MIT AIA open flight data** (required):
   - Zenodo record: https://zenodo.org/records/12723700 (v3) — DOI 10.5281/zenodo.4271803
   - Download `Flt1002_train.h5`, `Flt1007_train.h5`, `Flt2001_train.h5` (+ readmes + datasheet PDF)
   - Accept the Data Sharing Agreement (non-profit research use). Save files under `data/flights/`
   - Required citation when used: `[DataSet Name] provided by the United States Air Force pursuant
     to Cooperative Agreement Number FA8750-19-2-1000 – [dates used]`
2. **EMAG2v3** anomaly grid (global, 2-arc-min): https://www.ngdc.noaa.gov/geomag/emag2_download.html
   (doi:10.7289/V5H70CVX, ~4.5 GB CSV) → `data/maps/emag2v3/`. A region crop is enough to run.
3. **WMM2025**: coefficients via NOAA NCEI (doi:10.25921/aqfd-sd83) or just `pip install ppigrf`
   (uses IGRF — equivalent for our core-field removal purpose; note the choice in the write-up).

```
code/
├── requirements.txt
├── specs/PARAKH_spec.md       ← THE kickoff blueprint (algorithm design)
├── src/
│   ├── config.py              paths + conventions
│   ├── data.py                flight .h5 loading + schema normalization
│   ├── ins.py                 INS-only propagation (the baseline we must beat)
│   ├── compensation.py        Tolles-Lawson aircraft-interference removal
│   ├── magnav.py              anomaly extraction + EKF map-matching
│   ├── observability.py       map information metric O(t) + route availability
│   ├── spoofing.py            measurement-level attack suite (NO RF, ever)
│   ├── metrics.py             % of distance, CEP, detection, coverage
│   └── integrity.py           PARAKH reference sketch (kickoff build replaces this)
├── service.py                 live experimental JSON/SSE service + pilot console
├── make_hosted_replays.py     static Pages replays from the Python navigator
├── run_realtime_benchmark.py  causal synthetic real-time benchmark
├── run_route_analysis.py      pre-flight magnetic availability report
├── run_baselines.py           dev/eval benchmark runner
└── run_experiments.py         attack-campaign runner
```

## Conventions

- Positions: geodetic degrees (WGS-84), altitudes meters. Local NED meters via equirectangular
  approximation at flight scale (documented in `config.py`).
- Magnetic values: nanotesla (nT) throughout.
- **Primary metric**: horizontal error as % of distance travelled (Q-CTRL convention).
- Dev/eval split: **Flt1002 = development** (tuning allowed). **Flt1007 + Flt2001 = held-out** (never tune).

## Ethics / legality note

`spoofing.py` corrupts measurement *data streams* to model attacks. Nothing is transmitted over
the air at any point. RF spoofing hardware/simulation (e.g. gps-sdr-sim) is deliberately NOT used.
