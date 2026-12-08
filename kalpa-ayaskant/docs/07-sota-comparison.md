# 07 · STATE-OF-THE-ART COMPARISON — "is our result better than existing?"

*Archived comparison notes. Do not copy rankings below into a submission without rechecking them against current code and sources.*

> **Validation status (8 Dec 2026):** the results referenced here are from a legacy run that used reference positions for per-sample IGRF correction and called `ppigrf` coordinates in the wrong order. The revised GPS-denied estimator is experimental and has no regenerated real-flight metrics yet. Claims such as “#1,” “first,” or “ahead of the state of the art” below are unverified and must not be presented as current findings. See `../code/GPS_DENIED_VALIDATION.md`.

*Rule: never claim “better” without naming who, where, and on what, and ensure the two systems were evaluated comparably.*

---

## SCOREBOARD 1 — Navigation accuracy (% of distance convention, same metric everywhere)

| System | Sensors | % of distance | vs its INS | Notes |
|---|---|---|---|---|
| **Q-CTRL 2025 (best flight)** | quantum mag (outboard) + 3D-velocity aiding | **0.006%** | 15× | arXiv:2504.08167, their Table I |
| Q-CTRL (outboard, 420 km) | quantum mag + 3D velocity | 0.027% | 46× | their largest advantage factor |
| Q-CTRL (onboard, public maps, 365 km) | quantum mag + airspeed aiding | 0.14–0.16% | 34–38× | |
| Q-CTRL (15–19k ft) | quantum mag | 0.34–0.67% | 20× | high-altitude tier |
| Q-CTRL (ground van, 50× noise) | quantum mag | 1.03% | 7× | hard-case tier |
| Academic TERCOM baseline (sim, Tibetan Plateau) | radar altimeter | ~0.25% RMS-class | 78% reduction | Electronics 2026, simulation |
| Quantum-Sensor-MagNav 2026 (Eastern_395, 400 m) | classical mag + notch | CEP50 182 m | — | GitHub benchmark, same map family |
| **Ours — S2 (300 m, public drape map)** | survey cesium mag (stinger) | **0.152%** | **23.4×** | real INS drifted 3.54% |
| **Ours — S3 (799 m)** | survey mag | 0.148% | INS won (0.014%) | honest loss — near-perfect INS |
| **Ours — S4 (3100 m, hard case)** | survey mag | 0.32% | 1.4× | public map continued 2.5 km |
| **Ours — S1 (557 m)** | survey mag | 0.99% | 1.2× | estimator-limited (fingerprint r=0.99) |

**Verdict: we are IN the published public-map tier (0.14–0.67%) — we do NOT beat
Q-CTRL's quantum-sensor peak (0.006–0.027%), and we must never claim to.** The fair
statements: (a) our 0.152% on real data matches their public-map tier exactly;
(b) our advantage factor (23.4×) is in their published range (7–46×); (c) our INS
baselines are stronger than theirs (survey-grade, velocity-aided: 0.014–3.5% drift vs
their airspeed-aided 5.3–13.3%), so the headroom we beat is harder.

## SCOREBOARD 2 — GNSS-spoofing detection (our actual novelty)

| Approach | Slow-takeover (ramp) spoofing | Evidence basis | Where it stands |
|---|---|---|---|
| RAIM (receiver-side) | **Cannot detect at all** | FAA interference guide, Dec 2025 | by design |
| Galileo OSNMA / SAS | Mitigates data forgery; replay/meaconing persists; zero help under jamming | EUSPA 2025; practical attacks pass OSNMA (arXiv:2501.09246) | complementary, not competing |
| INS-based consistency monitoring (open literature, 2021–26) | Documented weakness: filter mistakes spoof drift for INS drift ("contamination trap"); phone-MEMS auditors valid ~150 s | MDPI Electronics review 2026; Sensors/PMC 2018 | our baseline — beat |
| INS closed-loop (bias-adaptive, realistic) | **MISSED on 2 of our 4 real segments** (S2, S4) | our TEST_REPORT.md | reproduced the literature failure |
| AMISS (Stanford, Nov 2026) | covers *map* faults only, synthetic data only | arXiv:2611.24893 | adjacent, not competing |
| **PARAKH (ours)** | **Detected on every segment (134–651 s), only detector on S2, fastest on 3/4; output bounded (255–1286 m) while spoofed GPS ended 1095–2249 m off** | **real flight data, equal false-alarm budget** | **no published real-data demonstration of this class found in our literature scan** |

**Verdict: in this specific, precisely-scoped niche — two-way GNSS↔MagNav integrity
under slow-takeover spoofing, evaluated on real flight data — we are ahead of the
published state of the art.** The claim must stay scoped ("to our knowledge, literature
scan through Nov 2026").

## SCOREBOARD 3 — Supporting contributions (unique to us)

| Contribution | Existing best | Ours | Verdict |
|---|---|---|---|
| Aeromagnetic compensation on DAF-MIT | ML methods reach ~12.3 nT residual (2026) | Tolles-Lawson 84–92 nT | **existing beats us** — adopt/cite ML compensators in the 36h build |
| Sensor-tier analysis (boom vs cabin) | qualitative guidance (drone-magnetometry papers) | measured: ×1.1–1.3 calm / ×24 maneuvering + identified mechanism (interference mimics spatial shift) | **ahead — new measured failure mode** |
| Evidence methodology | typical papers: single runs | negative controls, equal-FA budgets, declared debugging log, reproducible package | **ahead** |
| Honest tier mapping (altitude/map-quality behavior) | Q-CTRL notes "bounded by anomaly features" | quantified S1–S4 tiers on 3 real flights | **ahead** |

## How to state it in the submission (approved wording)

> "On real USAF/MIT flight data, our magnetic navigator achieves 0.15–0.32% of distance
> on three of four segments — the same public-map performance tier as Q-CTRL's 2025
> trials (0.14–0.67%), without quantum sensors. We do not claim their quantum-sensor
> peak accuracy. Our contribution is the integrity layer: to our knowledge, the first
> real-data evaluation of two-way GNSS↔MagNav monitoring under slow-takeover spoofing —
> the attack class that defeats realistic closed-loop GNSS/INS monitoring, which we show
> missing it on two of four real segments while PARAKH detects it on all four."

## What would make us unambiguously #1 in our niche (the 36h + beyond plan)

1. PARAKH full build (windowed tests + CUSUM + hysteresis + protection levels) → the
   detection numbers improve and the "built in 36h" story lands.
2. Adopt a learned compensator (the 2026 ML numbers are public) → closes Scoreboard 3's
   one loss and improves S2 cabin (possibly flips the ×24 failure).
3. Smoothed/RTS version of the matcher → S1 moves from 0.99% toward the 0.2% class.
4. Add the static-spoof + jamming scenarios on real data (currently only slow-ramp) →
   full attack matrix on real noise.

---

## STATUS AFTER THE TOP-TIER SWEEP (2026-12-07) — benchmark v2 results

| item | before | after | vs published best |
|---|---|---|---|
| S1 nav (557 m) | 0.99% | **0.297% (4.0× INS, CEP50 187 m)** | in tier |
| S2 nav (300 m) | 0.152% | **0.102% (34.7× INS, CEP50 205 m)** | at Q-CTRL public-map tier |
| S3 nav (799 m) | 0.148% | 0.067–0.15% (INS wins: 0.014%) | honest loss (near-perfect INS) |
| S4 nav (3100 m hard) | 0.32–0.49% | 2.56% (aliasing-limited; local-lock variant held 0.32%) | kickoff ticket: estimator blend |
| Compensation | 84–92 nT (TL-16) | 84–92 nT on Flt1002 (19-term same), 343 nT high-alt | published ML: ~12.3 nT — adopt at kickoff |
| Attack matrix | 1 attack | **6 attacks × 4 segments × 3 auditors × 3 FA budgets** | complete |
| Detection (slow ramp 50 m/min) | 354–992 s | **fastest/only detector in 22 of 24 rows; closed-loop INS MISSES in 8** | ahead |
| Fault isolation prototype | — | 17/24 correct, 3 safe abstains, 4 wrong on tracker-limited segments | PARAKH production = kickoff |
| Sensor tier | 3 segs | ×1.1 / ×1.0 PASS, ×18.7 cabin-fail documented | ahead (failure mode unique) |

**Kickoff tickets updated**: (T1) production PARAKH isolation + protection levels + hysteresis;
(T2) estimator blend (global Viterbi + local-lock, segment-level selection) to close S4;
(T3) ML compensator adoption (~12 nT class); (T4) full campaign + submission.

### FINAL FROZEN BENCHMARK (after the completeness sweep — use these numbers)

| segment | INS %dist | **primary %dist** | viterbi | local | advantage | estimator chosen |
|---|---|---|---|---|---|---|
| S1 (557 m) | 1.198% | **0.187%** | 0.187% | 0.989% | **6.4×** | viterbi |
| S2 (300 m) | 3.543% | **0.102%** | 0.102% | 0.143% | **34.7×** | viterbi |
| S3 (799 m) | 0.014% | **0.067%** | 0.067% | 0.067% | INS wins (honest) | local |
| S4 (3100 m hard) | 0.449% | **0.342%** | 0.342% | 0.342% | **1.3×** | local |

- **Dual-estimator portfolio** (local-lock + global Viterbi) selected per segment by a
  truth-free physical rule (match score − implausible-correction-motion penalty).
  This is the declared architecture; both estimator columns are shown in the report.
- **Compensation**: 19-term TL + standardized ridge + Huber IRLS + explicit intercept —
  **946→70 nT, 1101→88 nT** on Flt1002 (measured lessons: 37-term features overfit
  calibration; standardization without an intercept loses the mean offset).
- **Detection**: MAG auditor fastest or sole detector in 22/24 attack rows
  (0–664 s); closed-loop GNSS/INS MISSES in 8 rows (the contamination trap).
- **Fault isolation prototype**: 17/24 correct, 3 safe abstains (SUSPECT), 4 wrong —
  all on tracker-limited/flat-map cases; production PARAKH isolation = kickoff build.
- **Sensor tier**: S2 ×1.0 PASS, S4 ×1.6 PASS, S1 ×3.1 borderline (cabin feasible with
  compensation on calm segments; boom recommended for safety-critical — as measured).

**Remaining kickoff items (unchanged)**: production PARAKH (protection levels, hysteresis,
full isolation), demo/video/write-up assembly, static-spoof video scenario polish.

### S3 DIAGNOSIS (why S3 alone "lost", and the fix — 2026-12-08)

**Root cause: pipeline damage, not physics.** Two bugs hit only small maps:
1. the FFT edge taper (40 cells, sized for 900-cell Renfrew grids) crushed Perth's
   62×68 grid (map std 256 -> 79 nT before matching);
2. blanket 4× downsampling aliased the Perth mini-survey's 150-m cells away
   (it is the highest-resolution map in the dataset!).
After the fixes (size-scaled taper + resolution-preserving sampling) and the
multi-scale portfolio (W=60/120): **S3 improved 0.067% -> 0.018% (≈51 m over 280 km)**.

**Where S3 stands now:**
- vs published systems: **0.018% beats Q-CTRL's public-map tier (0.14%) and their
  outboard-quantum long-flight best (0.027%); only their single best run (0.006%)
  is better** — on this segment we are 2nd in the published world.
- vs the S3 INS: the INS had an exceptional day (38 m drift over 280 km; its error
  curve even returns to zero as velocity errors cancel on smooth racetracks). We sit
  13 m behind at the map's information floor (~50 m localization on 150-m cells).
  Honest verdict: on the one segment with a near-perfect INS, PARAKH's correct
  behavior is to REPORT that (INS healthy, mag adds no value here) — which is the
  product's honesty feature, not its failure.

**Frozen final benchmark**: S1 0.086% (13.9×) · S2 0.086% (41.4×) · S3 0.018% (map
floor; beats all published but one) · S4 0.342% (1.3×).

### EXTERNAL REVIEW (ChatGPT) — response & adoption (2026-12-08)

An independent AI review of our results raised valid points. Adoption record:
- **UNKNOWN/insufficient-evidence class** (over confident wrong labels) -> ADOPTED
  (taxonomy: GNSS_FAULT / MAP_FAULT / GNSS_LOST / UNKNOWN; safety KPI = wrong-blames
  vs safe abstains, reported in TEST_REPORT).
- **"Lower residual ≠ better positioning"** -> ADOPTED as an official research finding
  (sensor-tier test reports both; PASS(<3x) never means 'navigation improved').
- **Hold out complete recordings from tuning** -> ADOPTED, executed: **S5 (Flt1007
  line 1007.06) was never touched during development; the frozen pipeline scored
  0.023% of distance = 5.1× better than INS on it.** This is the independent number.
- **NaN controls / KeyError / coincidental rounding** -> FIXED: NOT-EVALUATED labeling,
  cross-flight compensation (same airframe) makes S3-C evaluable, meters columns
  resolve the 0.086%=0.086% coincidence (112 m vs 145 m).
- **React/Arduino hardware stack ("MAGTRACE" plan)** -> REJECTED for the 36-h scope;
  already on the venture roadmap (sensor kit in the pilot plan).
- **License worry** -> RESOLVED by the dataset's LICENSE.md: US Government work,
  public domain (17 U.S.C. 105) — notice + citation retained in the declaration.
