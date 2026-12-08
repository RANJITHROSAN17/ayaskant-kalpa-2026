# AYASKANT — Magnetic-Aided Navigation with Two-Way GPS-Spoofing Integrity

**Kalpa 2026 Deep Tech Hackathon · Track 1: Navigation Without GPS**

> Indian airlines reported **2,354 GPS-interference incidents** since 2023 — and no
> receiver can detect spoofing (RAIM never could). Ayaskant runs a magnetic-anomaly
> navigator beside GPS/INS and **PARAKH**, a two-way integrity layer, cross-checks them:
> when GPS lies, PARAKH names the liar, drops GPS, and holds an honest position on
> Earth's magnetic fingerprint.

## Benchmark (real USAF/MIT flight data — reproduced on two independent machines)

| Segment | Condition | INS drift | **Ayaskant** | Result |
|---|---|---|---|---|
| S1 | 557 m, rich terrain | 1.198% | **0.086%** | 13.9× better |
| S2 | 300 m, INS drifted 5,962 m | 3.543% | **0.086%** | **41.4× better** |
| S3 | 799 m, perfect-INS day | 0.014% | 0.018% | honest loss (published) |
| S4 | 3,100 m hard case | 0.449% | **0.342%** | 1.3× better |
| S5 | hold-out segment | 0.118% | **0.023%** | 5.1× better |
| **S6** | **hold-out flight (never tuned on)** | 0.009% | **0.007%** | **1.4× better, r=+0.999** |

Spoofing detection (fault-injection, 6 attack types × 6 segments): PARAKH fastest or
sole detector in 22/24 rows; realistic closed-loop GNSS/INS monitoring **misses in 8**.
% of distance convention throughout (as used by Q-CTRL's published trials).

## Quick start

```bash
cd kalpa-ayaskant/code
python -m venv .venv && source .venv/bin/activate     # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python get_data.py          # fetches real flights from Zenodo (~280 MB)
python run_full_test_suite.py   # regenerates results/TEST_REPORT.md (~15 min)
```
Windows: `setup.bat` then `run_tests.bat` do the same. No compiler needed (Python 3.10–3.15).

## Explore without installing anything

| Open | What it is |
|---|---|
| `ayaskant-flightdeck/index.html` | flight-deck simulator replaying the REAL flights + real detection times (2D + 3D terrain) |
| `ayaskant-comparison.html` | scoreboard vs published systems (Q-CTRL, INS-based detection, OSNMA, AMISS) |
| `ayaskant-poc-demo/index.html` | animated concept demo (simulated world — labeled) |
| `kalpa-ayaskant/code/results/` | shipped TEST_REPORT.md, RESULTS.json, evidence figures |

## Repository structure

```
kalpa-ayaskant/         war room: strategy, prep plan, 36-h playbook, venture case,
                        evidence bank, submission templates, declarations
  code/                 the benchmark of record: run_full_test_suite.py
ayaskant-flightdeck/    real-data simulator (visualization of the benchmark)
ayaskant-poc-demo/      synthetic concept demo (no real data — labeled)
LICENSE_COMPLIANCE.md   dataset rights: analysis + policy + clarification draft
PROVENANCE.md           which code produced which artifact + trust checklist
```

## Honesty, reproducibility & licensing

- All pre-kickoff work is declared (`kalpa-ayaskant/docs/submission/10-declaration...md`);
  the production PARAKH build is the hackathon's 36-hour deliverable.
- Fixed seeds (0/42), frozen pipeline, `RESULTS.json` machine-readable — rerun and diff.
- Held-out evaluations (S5 segment, S6 complete flight) were never used for tuning.
- Dataset: DAF-MIT AIA (Zenodo doi:10.5281/zenodo.4271803), US Gov work / public domain
  (17 U.S.C. 105), used under its Data Sharing Agreement for non-profit research —
  **raw flight files are not redistributed here** (`get_data.py` fetches from source).
  Maps: SGL via MIT-AI-Accelerator/MagNav.jl (MIT). See LICENSE_COMPLIANCE.md.

*Citation: [DataSet Name] provided by the United States Air Force pursuant to Cooperative
Agreement Number FA8750-19-2-1000.*
