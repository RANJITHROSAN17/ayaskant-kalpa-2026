# PROVENANCE MAP — which code produced which artifact

*Written after the external audit noted the package contains "multiple generations
of the project" and warned that reviewers may not know which code produced which
claims. This file is the answer.*

## THE RESULT-PRODUCING CHAIN (trust this one)

| Artifact | Produced by | Status |
|---|---|---|
| `code/results/TEST_REPORT.md` | **`code/run_full_test_suite.py`** (single command) | ✅ the benchmark of record |
| `code/results/RESULTS.json` | same run | ✅ machine-readable twin |
| `code/results/figures/test_S*.png` | same run | ✅ evidence sheets |
| `ayaskant-flightdeck/flight_data.js` | **`code/make_flightdeck.py`** (runs the same pipeline functions) | ✅ visualization of the benchmark |
| `ayaskant-flightdeck/index.html` | hand-written viewer for the above | display only |
| `ayaskant-poc-demo/` (sim.js etc.) | synthetic concept demo | ⚠️ **illustration only — no real data** (labeled in its UI) |
| `ayaskant-comparison.html` | curated scoreboard from TEST_REPORT + published literature | display only |

## SUPPORTING / SUPERSEDED (kept for the debugging record)

| Artifact | Status |
|---|---|
| `code/run_real_evidence.py` | **superseded** single-segment deep dive (Flt2001) — kept as the v1 debugging record; do not cite its numbers (use TEST_REPORT) |
| `code/run_killtests.py` | synthetic smoke-test harness for the kill-tests (declared exploratory) |
| `code/src/integrity.py` | minimal PARAKH *sketch* — the production PARAKH is the 36-h build |
| `code/run_baselines.py`, `code/run_experiments.py` | early scaffolding (Week-0 plan); superseded by run_full_test_suite |

## TRUST CHECKLIST (what a reviewer should verify)

1. `cd kalpa-ayaskant/code && python get_data.py` → fetches flights from Zenodo directly.
2. `python run_full_test_suite.py` → regenerates TEST_REPORT.md + RESULTS.json (~15 min).
3. Diff the regenerated RESULTS.json against the shipped one — seeds are fixed (0/42),
   the pipeline is deterministic; numbers must match.
4. The estimator portfolio selects by a truth-free rule (match score − implausible-motion
   penalty); both estimator families are reported per segment — see EVALUATION VALIDITY
   in TEST_REPORT.md for the honest caveats (S1-S4 development-influenced; S5/S6 hold-outs).

## Terminology (per the external audit — use these words)

- The system is **magnetic-aided INS navigation research under GNSS-denied/degraded
  conditions** — not a standalone GPS replacement (INS provides the drift-prone
  reference; the magnetic map provides bounded corrections).
- The attack experiments are **fault-injection simulations** demonstrating resilience
  behavior — not testing against real-world satellite interference.
