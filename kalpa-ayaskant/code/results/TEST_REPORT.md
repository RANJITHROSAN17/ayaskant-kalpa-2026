# ARCHIVED LEGACY BENCHMARK REPORT — v2.1 (GPS-referenced core correction)

> **Not evidence of end-to-end GPS-denied navigation.** This report predates two fixes: its IGRF correction used the recorded reference latitude/longitude at each sample, and its `ppigrf` call used latitude/longitude in the wrong order. The runner now evaluates IGRF at INS/MagNav estimates using the documented (longitude, latitude, altitude, date) API order. These archived numbers and figures must not be presented as results of the revised method. Fresh data rerun and convergence audit required; see [`GPS_DENIED_VALIDATION.md`](../GPS_DENIED_VALIDATION.md).

USAF/MIT AIA open flight dataset (Zenodo doi:10.5281/zenodo.4271803) +
SGL/MagNav.jl Ottawa anomaly maps. Citation: [DataSet Name] provided by the
United States Air Force pursuant to Cooperative Agreement Number FA8750-19-2-1000.
License: US Government work, public domain (17 U.S.C. 105) — notice retained.

**S5 is the HOLD-OUT segment**: the pipeline was frozen before it was ever run;
no tuning was performed on it. Results below are labelled seen vs hold-out.

## SUMMARY

| seg | scenario | alt | INS %dist | INS final | MAG %dist | MAG final | MAG med | MAG p95 | primary | adv | A detail |
|---|---|---|---|---|---|---|---|---|---|---|---|
| S1 | Renfrew free-fly, 557 m (map 555 m, dz≈0) | 557 m | 1.198% | 1555 m | 0.086% | 112 m | 59 m | 153 m | local/W60 | 13.9x | +0.994 |
| S2 | Eastern Ontario free-fly, 300 m (drape map) | 300 m | 3.543% | 5962 m | 0.086% | 144 m | 105 m | 240 m | viterbi/W60 | 41.4x | +0.999 |
| S3 | Perth free-fly, 799 m (map 800 m, dz≈0) | 799 m | 0.014% | 38 m | 0.018% | 50 m | 39 m | 102 m | local/W120 | 0.8x | +0.998 |
| S4 | Renfrew free-fly, 3100 m (map 555 m — HARD CASE) | 3101 m | 0.449% | 620 m | 0.342% | 472 m | 256 m | 813 m | local/W120 | 1.3x | +0.848 |
| S5 (HOLD-OUT) | HOLD-OUT (never tuned on): Renfrew free-fly, 402 m | 402 m | 0.118% | 421 m | 0.023% | 83 m | 75 m | 251 m | local/W120 | 5.1x | +0.945 |
| S6 (HOLD-OUT) | HOLD-OUT FLIGHT (unseen recording): Eastern Ontario, 400 m | 401 m | 0.009% | 24 m | 0.007% | 17 m | 22 m | 48 m | local/W120 | 1.4x | +0.999 |

## ATTACK MATRIX — detection latency at 0.5 false alarms/h + fault isolation

| seg | attack | GPS err at end | INS open | INS closed | MAG (PARAKH) | classified | verdict |
|---|---|---|---|---|---|---|---|
| S1 | static | 713 m | 872 s | MISSED | 0 s | GNSS_FAULT | correct |
| S1 | drift50 | 1091 m | 855 s | 584 s | 117 s | UNKNOWN | UNKNOWN (safe abstain) |
| S1 | drift100 | 2190 m | 775 s | 576 s | 89 s | GNSS_FAULT | correct |
| S1 | jamming | nan m | 0 s | 0 s | 0 s | GNSS_LOST | correct |
| S1 | time_jump | 801 m | 841 s | 727 s | 0 s | GNSS_FAULT | correct |
| S1 | map_fault | 3 m | MISSED | MISSED | 0 s | UNKNOWN | UNKNOWN (safe abstain) |
| S2 | static | 711 m | MISSED | MISSED | 0 s | GNSS_FAULT | correct |
| S2 | drift50 | 1436 m | MISSED | MISSED | 330 s | UNKNOWN | UNKNOWN (safe abstain) |
| S2 | drift100 | 2866 m | MISSED | MISSED | 301 s | UNKNOWN | UNKNOWN (safe abstain) |
| S2 | jamming | nan m | 0 s | 0 s | 0 s | GNSS_LOST | correct |
| S2 | time_jump | 799 m | MISSED | MISSED | 0 s | GNSS_FAULT | correct |
| S2 | map_fault | 2 m | MISSED | MISSED | 95 s | GNSS_FAULT | WRONG BLAME |
| S3 | static | 708 m | 0 s | 0 s | 0 s | GNSS_FAULT | correct |
| S3 | drift50 | 2250 m | 185 s | 92 s | 93 s | MAP_FAULT | WRONG BLAME |
| S3 | drift100 | 4493 m | 101 s | 53 s | 87 s | GNSS_FAULT | correct |
| S3 | jamming | nan m | 0 s | 0 s | 0 s | GNSS_LOST | correct |
| S3 | time_jump | 801 m | 0 s | 0 s | 0 s | GNSS_FAULT | correct |
| S3 | map_fault | 2 m | MISSED | MISSED | 793 s | UNKNOWN | UNKNOWN (safe abstain) |
| S4 | static | 709 m | 5 s | 0 s | 0 s | GNSS_FAULT | correct |
| S4 | drift50 | 1211 m | 872 s | MISSED | 455 s | MAP_FAULT | WRONG BLAME |
| S4 | drift100 | 2428 m | 318 s | 181 s | 382 s | GNSS_FAULT | correct |
| S4 | jamming | nan m | 0 s | 0 s | 0 s | GNSS_LOST | correct |
| S4 | time_jump | 801 m | 6 s | 0 s | 6 s | GNSS_FAULT | correct |
| S4 | map_fault | 4 m | MISSED | MISSED | MISSED | NOT_EVALUATED | NOT EVALUATED |
| S5 | static | 708 m | 0 s | 0 s | 0 s | GNSS_FAULT | correct |
| S5 | drift50 | 3054 m | 630 s | MISSED | 92 s | UNKNOWN | UNKNOWN (safe abstain) |
| S5 | drift100 | 6114 m | 211 s | 156 s | 82 s | UNKNOWN | UNKNOWN (safe abstain) |
| S5 | jamming | nan m | 0 s | 0 s | 0 s | GNSS_LOST | correct |
| S5 | time_jump | 802 m | 0 s | 0 s | 0 s | GNSS_FAULT | correct |
| S5 | map_fault | 3 m | MISSED | MISSED | MISSED | NOT_EVALUATED | NOT EVALUATED |
| S6 | static | 708 m | 0 s | 0 s | 0 s | GNSS_FAULT | correct |
| S6 | drift50 | 2208 m | 207 s | 98 s | 24 s | GNSS_FAULT | correct |
| S6 | drift100 | 4416 m | 111 s | 57 s | 18 s | GNSS_FAULT | correct |
| S6 | jamming | nan m | 0 s | 0 s | 0 s | GNSS_LOST | correct |
| S6 | time_jump | 798 m | 0 s | 0 s | 0 s | GNSS_FAULT | correct |
| S6 | map_fault | 2 m | MISSED | MISSED | 0 s | UNKNOWN | UNKNOWN (safe abstain) |

## CLASSIFICATION SAFETY (the safety-critical KPI)

- correct classifications: **23**
- **safe abstentions (UNKNOWN / insufficient evidence — never blames a channel): 8**
- **wrong confident blames: 3**  <- the metric that matters for safety
- evaluation coverage (rows with a detection & classification): **34 / 36**
- taxonomy: GNSS_FAULT / MAP_FAULT / GNSS_LOST / UNKNOWN (insufficient evidence);
  BOTH_UNRELIABLE reserved for the production PARAKH build.
- rule adopted from external review: an explicit UNKNOWN is always preferable to an
  unjustified confident classification.

### Confusion matrix (rows = expected, cols = classified)

| expected \ classified | GNSS_FAULT | MAP_FAULT | GNSS_LOST | UNKNOWN | NOT_EVALUATED | recall |
|---|---|---|---|---|---|---|
| **GNSS_FAULT** | 17 | 2 | 0 | 5 | 0 | 0.71 |
| **MAP_FAULT** | 1 | 0 | 0 | 3 | 2 | 0.00 |
| **GNSS_LOST** | 0 | 0 | 6 | 0 | 0 | 1.00 |
| precision of **GNSS_FAULT** |  |  |  |  | **0.94** | (17/18) |
| precision of **MAP_FAULT** |  |  |  |  | **0.00** | (0/2) |
| precision of **GNSS_LOST** |  |  |  |  | **1.00** | (6/6) |
| precision of **UNKNOWN** |  |  |  |  | **0.00** | (0/8) |
| precision of **NOT_EVALUATED** |  |  |  |  | **0.00** | (0/2) |
## RESIDUAL vs ACCURACY FINDING (research finding — do not conflate)

Lower compensation residual does NOT imply better positioning. Residual measures
model fit to the reference sensor; position accuracy depends on the matching
information content of the map. The sensor-tier test deliberately reports both:
a cabin channel can score a better residual yet a worse navigator. The PASS(<3x)
label means 'sensor tier acceptable within tolerance', never 'navigation improved'.

## EVALUATION VALIDITY (caveats, stated up front)

- The estimator portfolio rule is truth-free (match score minus implausible-motion
  penalty) but the portfolio *design* was iterated on S1-S4 — treat S1-S4 as
  development-influenced. **S5 (hold-out) is the independent number.**
- Window scales W=60/120 are a declared portfolio dimension (reported per segment),
  not per-segment cherry-picking; both estimator families are shown.
- S1 and S2 both round to 0.086% — coincidence of rounding (final errors 112 m vs
  145 m on different distances); the meters columns above remove the ambiguity.
- Map-shift controls on small maps are reported NOT EVALUATED where no valid shift
  distance exists (Perth), never as a pass.


## DETECTION LATENCY vs FALSE-ALARM BUDGET (MAG auditor)

| seg | attack | 0.25/h | 0.5/h | 1.0/h |
|---|---|---|---|---|
| S1 | static | 0 s | 0 s | 0 s |
| S1 | drift50 | 117 s | 117 s | 117 s |
| S1 | drift100 | 89 s | 89 s | 89 s |
| S1 | jamming | 0 s | 0 s | 0 s |
| S1 | time_jump | 0 s | 0 s | 0 s |
| S2 | static | 0 s | 0 s | 0 s |
| S2 | drift50 | 330 s | 330 s | 330 s |
| S2 | drift100 | 301 s | 301 s | 301 s |
| S2 | jamming | 0 s | 0 s | 0 s |
| S2 | time_jump | 0 s | 0 s | 0 s |
| S3 | static | 0 s | 0 s | 0 s |
| S3 | drift50 | 93 s | 93 s | 93 s |
| S3 | drift100 | 87 s | 87 s | 87 s |
| S3 | jamming | 0 s | 0 s | 0 s |
| S3 | time_jump | 0 s | 0 s | 0 s |
| S4 | static | 0 s | 0 s | 0 s |
| S4 | drift50 | 455 s | 455 s | 455 s |
| S4 | drift100 | 382 s | 382 s | 382 s |
| S4 | jamming | 0 s | 0 s | 0 s |
| S4 | time_jump | 6 s | 6 s | 6 s |
| S5 | static | 0 s | 0 s | 0 s |
| S5 | drift50 | 92 s | 92 s | 92 s |
| S5 | drift100 | 82 s | 82 s | 82 s |
| S5 | jamming | 0 s | 0 s | 0 s |
| S5 | time_jump | 0 s | 0 s | 0 s |
| S6 | static | 0 s | 0 s | 0 s |
| S6 | drift50 | 24 s | 24 s | 24 s |
| S6 | drift100 | 18 s | 18 s | 18 s |
| S6 | jamming | 0 s | 0 s | 0 s |
| S6 | time_jump | 0 s | 0 s | 0 s |

## KILL-TEST C — sensor tier (19-term Tolles-Lawson + ridge + IRLS)

| seg | residual before | residual after | nav stinger | nav cabin | ratio | verdict | note |
|---|---|---|---|---|---|---|---|
| S1 | 946 nT | 70 nT | 112 m | 748 m | x6.7 | BORDERLINE | same-flight calibration |
| S2 | 1101 nT | 88 nT | 144 m | 150 m | x1.0 | PASS (<3x) | same-flight calibration |
| S3 | 1033 nT | 66 nT | 50 m | 134 m | x2.7 | PASS (<3x) | cross-flight calibration (fitted on Flt1002, same airframe) |
| S4 | 418 nT | 341 nT | 472 m | 738 m | x1.6 | PASS (<3x) | same-flight calibration |
| S5 | 1083 nT | 72 nT | 83 m | 143 m | x1.7 | PASS (<3x) | cross-flight calibration (fitted on Flt1002, same airframe) |
| S6 | 969 nT | 103 nT | 17 m | 200 m | x11.7 | FAIL (>10x) | cross-flight calibration (fitted on Flt1002, same airframe) |

## REPRODUCIBILITY

- frozen configuration: this repository state (see git tag `pre-kickoff` for the
  declared baseline; benchmark code = `run_full_test_suite.py` at this version)
- one-command reproduction: `cd kalpa-ayaskant/code && python run_full_test_suite.py`
- data provenance: DAF-MIT AIA Zenodo doi:10.5281/zenodo.4271803 (see
  LICENSE_COMPLIANCE.md), maps = SGL via MIT-AI-Accelerator/MagNav.jl artifacts
- machine-readable results: results/RESULTS.json (written by this run)
- random seeds: numpy default_rng(0)/42 fixed in code; estimator selection is
  deterministic


## FIGURES

- figures/test_S1.png
- figures/test_S2.png
- figures/test_S3.png
- figures/test_S4.png
- figures/test_S5.png
- figures/test_S6.png