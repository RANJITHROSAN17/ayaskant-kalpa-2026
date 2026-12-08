# PARAKH — ALGORITHM SPECIFICATION (kickoff blueprint)

**This document is the design. The 36-hour build implements it.** Written pre-kickoff
as *design* (organizers explicitly encourage planning "what you will make and the IP it
could create"). The shipped implementation is authored inside the window and declared.

Name: **PARAKH** (परख — "to assay, to test") — two-way integrity monitoring between
GNSS and magnetic-anomaly navigation.

---

## 1. PROBLEM STATEMENT

Given GNSS/INS solution `x_G(t), P_G(t)` and MagNav/INS solution `x_M(t), P_M(t)` of the
same platform, and a map-observability score `O(t)`, decide continuously:
1. Are the channels mutually consistent? (fault detection)
2. If not, which channel is faulty? (fault isolation — **the novelty**)
3. What position does the pilot/autopilot use, and what error bound can we honestly claim?
(protection level + degradation)

Threats (FAA taxonomy): jamming (GNSS dropout), static spoof (constant offset),
takeover/drift spoof (slow ramp — defeats instantaneous tests), time jump,
plus map-side faults (survey gaps / anomaly-poor terrain — AMISS territory).

## 2. INPUTS / OUTPUTS

**Inputs per epoch k**: `x_G (2-D), P_G (2×2), x_M, P_M, O(t), dt`
**Outputs**: `decision ∈ {FUSED, MAGNAV_ONLY, GNSS_ONLY, FUSED_DEGRADED, INS_ONLY}`,
`alarm: bool`, `classification ∈ {NOMINAL, GNSS_FAULT, GNSS_FAULT_SUSPECTED, MAP_FAULT, INS_FAULT}`,
`PL(t)` (meters), `alarm_log` (timestamps + types for metrics).

## 3. DETECTORS

### 3.1 Windowed NIS (fast faults)
```
δ_k = x_G,k − x_M,k                     # 2-D
S_k = P_G,k + P_M,k + Q_window          # Q_window: correlation over window, calibrate on dev flight
T_k = δᵀ S⁻¹ δ  ~  χ²(2) under H0
alarm_fast if T_k > χ²_{1−α}(2),  α = 1e-3 … 1e-4 (tune on dev ONLY)
```
- Use **windowed** test: also compute T̄ over last W epochs (W ≈ 10–30 s) — AMISS showed
windowing helps; keep both instantaneous and windowed, OR them.

### 3.2 CUSUM (slow drift / takeover spoof)
```
z_k = S_k^{−1/2} δ_k                     # whitened innovation
g_k = max(0, g_{k−1} + ‖z_k‖ − ν)        # ν = drift slack ≈ 0.5
alarm_slow if g_k > h                    # h ≈ 8–12; tune on dev ONLY
```
Reset `g_k` after confirmed recovery (see 3.4).

### 3.3 Internal GNSS consistency (spoofing signature)
If raw GNSS residuals (pseudorange-level) exist: RAIM-style residual test. If only
solution-level: test GNSS velocity vs INS velocity consistency (spoofed position
jumps don't track dynamics). Log as supporting evidence, not primary alarm.

## 4. FAULT ISOLATION — the two-way contribution (§4 is the IP)

Inputs: alarms from §3 + `O(t)` + INS short-term referee + GNSS residual evidence.

```
if no alarm:                                    -> NOMINAL
elif ‖δ‖ growing & O(t) ≥ O_high:               -> GNSS_FAULT        # mag trustworthy
elif ‖δ‖ growing & O(t) < O_low:                -> MAP_FAULT         # mag-side fault (AMISS-style)
elif GNSS internal residual test fails & mag+INS agree:
                                                 -> GNSS_FAULT
elif both x_G, x_M drift from INS at same rate:  -> INS_FAULT         # honest "I don't know"
else:                                            -> GNSS_FAULT_SUSPECTED (ambiguous band)
```
Design points:
- **Direction of δ is NOT used as evidence of fault identity** (any statement like "δ points
away from spoof" is unjustified); identity comes from *trust evidence* (O(t), GNSS internals).
- O_high ≈ 1.0, O_low ≈ 0.3 (initial; from `observability.availability_grade`).
- INS referee: short-horizon INS drift is smooth; a *sudden* δ is never INS. Use drift-rate
compatibility (compare dδ/dt against INS error growth model) to adjudicate ambiguous cases.

## 5. DECISION & DEGRADATION (with hysteresis)

```
GNSS_FAULT        -> MAGNAV_ONLY      (exclude GNSS from the filter; keep serving)
MAP_FAULT         -> GNSS_ONLY        (exclude mag update; inflate P; announce degraded)
GNSS_FAULT_SUSPECTED -> FUSED_DEGRADED (inflate both; throttle GNSS weight 0.1)
INS_FAULT         -> INS_ONLY         (announce "navigation unreliable" — honesty)
```
- **Recovery hysteresis**: reinstate a channel only after M consecutive consistent epochs
(M ≈ 20–60 s equivalent) — no flapping.
- Output a human/autopilot-readable state + timestamped alarm log (feeds `metrics.detection_metrics`).

## 6. PROTECTION LEVEL (honest bound)

```
PL_mag(t)  = k · sqrt( σ_map²(O(t)) + σ_meas² + σ_model² )   accumulated over window W
PL_G(t)    = k · sqrt( trace(P_G) )                          (or receiver-provided)
PL(t)      = PL_trusted per decision;  alert if PL(t) > RNP_req or |δ| > threshold
```
- `σ_map(O)` calibrated on the dev flight: regress map-model residual vs O(bins).
- **Acceptance test (honesty)**: `integrity_coverage(err, PL) ≥ 99%` on held-out flights.
If coverage fails, widen k honestly — never report an unbounded claim as bounded.

## 7. TESTS TO WRITE AT KICKOFF (TDD — they make the 36 h fast)

1. Synthetic δ = 0 stream → zero alarms in 1 h (false-alarm sanity).
2. Step δ = 500 m at t → `GNSS_FAULT` within W, decision `MAGNAV_ONLY`.
3. Ramp δ = 50 m/min for 10 min → CUSUM alarm; classified `GNSS_FAULT` (O high).
4. Same ramp but O = 0.1 → classified `MAP_FAULT`, not spoofing.
5. GNSS NaN (jamming) → MAGNAV_ONLY, no false "spoofing" claim (jamming ≠ spoofing).
6. Hysteresis: fault clears → decision returns to FUSED only after M epochs.
7. Coverage: simulated truth vs PL over 100 runs ≥ 99%.

## 8. ACCEPTANCE CRITERIA (what "done" means on Sun 17 Jan)

- [ ] All §7 tests green.
- [ ] On held-out flights × attack suite: detection numbers in `results/campaign.csv`.
- [ ] Static spoof detected < 60 s; drift (50 m/min) detected < 5 min (targets — if missed, report honestly).
- [ ] False alarms < 0.5/h in nominal flight.
- [ ] Coverage ≥ 99% or PL widened accordingly (and say so).
- [ ] Demo scenario reproduces from `run_experiments.py` with one command.

## 9. NOVELTY STATEMENT (for write-up — hedge honestly)

> "To our knowledge (literature scan through Nov 2026), this is the first evaluation of
> two-way integrity monitoring between GNSS and magnetic-anomaly navigation on real flight
> data under a GNSS-spoofing threat model. AMISS (Shankar et al., 2026) establishes
> integrity for the MagNav channel itself on synthetic data; we address the complementary
> direction — using MagNav to audit GNSS — and the fault-isolation problem between them."

## 10. WHAT NOT TO BUILD (scope guardrails)

- No learned/neural detector (36 h + unverifiable claims risk). Classical stats = explainable = rigor score.
- No RF anything. No multi-constellation simulation. No vertical protection level (cite AMISS: baro supplies it).
- No GUI polish beyond what the demo script needs.
