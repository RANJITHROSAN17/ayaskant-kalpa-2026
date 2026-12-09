# PROVENANCE MAP — which code produced which artifact

*Written after the external audit noted the package contains "multiple generations
of the project" and warned that reviewers may not know which code produced which
claims. This file is the answer.*

## THE RESULT-PRODUCING CHAIN (read the status column)

| Artifact | Produced by | Status |
|---|---|---|
| `code/results/TEST_REPORT.md` | `code/run_full_test_suite.py` before the GPS-denied correction | ⚠️ **ARCHIVED LEGACY RUN** — IGRF used recorded reference positions and the old call passed `ppigrf` coordinates in the wrong order; not GPS-denied evidence |
| `code/results/RESULTS.json` | same legacy run | ⚠️ machine-readable archived results; marked `gps_denied_evidence: false` |
| Revised GPS-denied evaluation | current `code/run_full_test_suite.py` | 🧪 experimental iterative IGRF at INS/MagNav estimates; **rerun and convergence audit required before quoting results** (see `code/GPS_DENIED_VALIDATION.md`) |
| `code/results/figures/test_S*.png` | same legacy run | ⚠️ archived figures; regenerate after the revised pipeline runs |
| `ayaskant-flightdeck/flight_data.js` | `code/make_flightdeck.py` from the legacy result set | ⚠️ visualization of archived results; regenerate after the GPS-denied benchmark rerun |
| `ayaskant-flightdeck/index.html` | hand-written viewer for the above | display only |
| `ayaskant-poc-demo/` (sim.js etc.) | synthetic concept demo | ⚠️ **illustration only — no real data** (labeled in its UI) |
| `ayaskant-comparison.html` | historical scoreboard from the legacy report + selected literature | ⚠️ rankings explicitly marked unverified; revise after rerun |
| `code/results/realtime/realtime_benchmark.json` and `.md` | `code/run_realtime_benchmark.py` using `src/realtime.py` and `src/scenario.py` | 🧪 **synthetic-only causal benchmark**; not flight validation; uncertainty uncalibrated |
| `pilot-console/` live display | hand-written static UI served by `code/service.py`; estimates come from `src/realtime.py` | experimental advisory interface; demo truth is shown only for synthetic replay |
| `pilot-console/assets/replay-*.json` | `code/make_hosted_replays.py` running `src/realtime.py` on `src/scenario.py` | hosted Pages replay of actual Python outputs; synthetic, not live telemetry or flight validation |
| Route analysis JSON/GeoJSON | `code/run_route_analysis.py` using `src/route.py` | planning aid only; not a route approval |

## SUPPORTING / SUPERSEDED (kept for the debugging record)

| Artifact | Status |
|---|---|
| `code/run_real_evidence.py` | **superseded** single-segment deep dive (Flt2001) — kept as the v1 debugging record; do not cite its numbers (use TEST_REPORT) |
| `code/run_killtests.py` | synthetic smoke-test harness for the kill-tests (declared exploratory) |
| `code/src/integrity.py` | minimal PARAKH *sketch* — the production PARAKH is the 36-h build |
| `code/run_baselines.py`, `code/run_experiments.py` | early scaffolding (Week-0 plan); superseded by run_full_test_suite |

## TRUST CHECKLIST (what a reviewer should verify)

1. `cd kalpa-ayaskant/code && python get_data.py` → fetches flights from Zenodo directly.
2. `python run_full_test_suite.py` → runs the revised estimated-position IGRF pipeline and writes the report + JSON.
3. Do not expect the new JSON to match the archived baseline. Audit the initial-fix assumption,
   each segment's IGRF convergence flag, held-out results, and repeatability before quoting it.
4. The estimator selection rule is truth-free (match score − implausible-motion penalty),
   but S1-S4 were development-influenced; S5/S6 are hold-outs. Read the generated validity
   and GPS-denied protocol sections alongside every reported metric.

## Terminology (per the external audit — use these words)

- The system is **magnetic-aided INS navigation research under GNSS-denied/degraded
  conditions** — not a standalone GPS replacement (INS provides the drift-prone
  reference; the magnetic map provides bounded corrections).
- The attack experiments are **fault-injection simulations** demonstrating resilience
  behavior — not testing against real-world satellite interference.
