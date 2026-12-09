# 03 · TECHNICAL DESIGN — Ayaskant / PARAKH

*Target architecture and design intent—not a claim that every block is implemented or validated.*

> Current implementation status (9 Dec 2026): the browser PoC is synthetic. The checked-in benchmark is an archived legacy run with reference-position IGRF preprocessing and incorrect `ppigrf` coordinate order. A revised offline GPS-denied-after-initial-fix path and a separate **causal real-time advisory service** are now implemented; fresh real-data results are still pending. See `../code/GPS_DENIED_VALIDATION.md` and `../code/REALTIME.md`. Neither path is operational or certified navigation.

---

## 1. SYSTEM OVERVIEW

```
                    ┌─────────────────────────────────────────────────┐
  GNSS (lat/lon/alt)│  Channel G: GNSS+INS KF                        │──┐
        │           └─────────────────────────────────────────────────┘  │
  IMU (acc/gyro)──► │  Channel M: MagNav+INS EKF  (map-matching)      │──┼──►  PARAKH
        │           └─────────────────────────────────────────────────┘  │    two-way integrity
  Mag (scalar TMI)─►│  Channel I: pure INS (drift reference)          │──┘    monitor
        │           └─────────────────────────────────────────────────┘
  Baro alt          ┌─────────────────────────────────────────────────┐
        └──────────►│  Reference: WMM2025 core field + EMAG2v3 map    │
                    └─────────────────────────────────────────────────┘

  PARAKH outputs: position (fused or degraded) + integrity flags + protection level PL(t)
                  ──► autopilot / FMS / drone flight controller
```

Three channels run off the same sensors; PARAKH (the novelty) continuously decides **who to believe**.

## 2. MEASUREMENT MODEL

Measured scalar field at the magnetometer is a superposition (per the DAF-MIT challenge docs):

```
T_meas = T_core(WMM2025; lat, lon, alt, t) + T_anomaly(map; lat, lon, alt) + T_aircraft + noise
```

- **T_core**: IGRF/WMM2025 spherical-harmonic model (`ppigrf`), ~±300 nT spatial smoothness; removes the 25,000–65,000 nT background.
- **T_aircraft**: platform interference, **100–1000× larger than the anomaly signal** (Q-CTRL). Removed by Tolles-Lawson compensation.
- **T_anomaly**: crustal anomaly, ~10–100 nT variations over a few km (Q-CTRL) — *this is the navigational signal*, digitized in EMAG2v3 (2-arc-min ≈ 3–4 km) and in higher-res regional maps.
- The residual `z = T_meas − T_core − T_comp` is our anomaly observation; compare against map value at estimated position.

## 3. BASELINES (pre-kickoff infrastructure, DECLARED)

| Component | Method | Purpose |
|---|---|---|
| `ins.py` | Strapdown-lite: integrate NED velocity → position; constant-bias error growth | The "control" — we must beat this |
| `compensation.py` | **Tolles-Lawson**: 16-term polynomial in fluxgate vector B and its products; least-squares fit on calibration maneuvers against stinger reference | Strip aircraft interference (MIT-2020-challenge territory — use as infra) |
| `magnav.py` | **EKF map-matching**: state x = [lat, lon, vN, vE, alt, biases]; INS propagation; anomaly innovation with local linearization `h(x) ≈ h(x̂) + ∇B·(x−x̂)` | The MagNav channel |
| `spoofing.py` | Measurement-level attack suite (§6) | Threat model |
| `metrics.py` | % of distance, CEP50/95, detection metrics, integrity coverage | Reporting convention |
| `observability.py` | Map information metric (§5) | Availability + PARAKH gating |

## 4. PARAKH — the novelty (built at kickoff, per spec in `code/specs/PARAKH_spec.md`)

**Idea**: GNSS and MagNav both estimate the same truth; their *disagreement pattern* reveals who is lying — if we know how much to trust the map locally.

### 4.1 Consistency test (fast faults: jamming takeover, jumps)
Normalized innovation squared between channels over window W:
```
δ_k = x̂_G,k − x̂_M,k          (2-D horizontal)
S_k = P_G,k + P_M,k + Q_window
T_k = δᵀ S⁻¹ δ   ~  χ²(2)     under H₀ (both honest)
alarm if T_k > T_thresh(W, α)   α ≈ 1e-3 … 1e-4
```

### 4.2 Change detection (slow faults: drift/takeover spoofing)
Instantaneous tests miss slow ramps. CUSUM on the innovation mean:
```
g_k = max(0, g_{k−1} + |S⁻¹/² δ_k| − ν)      (drift-detection slack ν)
alarm if g_k > h_CUSUM
```

### 4.3 Fault isolation (who lies?) — the two-way part
When channels disagree, use (a) INS as the common short-term referee (it drifts slowly, not suddenly) and (b) the **observability score O(t)** of the mag channel:
- `|δ| grows, O high` → **GNSS fault** (spoof/jam). Action: exclude GNSS → MagNav+INS carries the solution.
- `|δ| grows, O low` → **map/mag fault** (survey gap, anomaly-poor region — AMISS territory). Action: exclude MagNav, inflate INS uncertainty, announce degraded mode.
- GNSS internally inconsistent with *its own* geometry residuals while mag+INS agree → spoofing signature (matches FAA description of spoofed receivers "appearing to function normally").
- Both drift together → INS/velocity-aiding problem → announce "navigation unreliable" honestly.

### 4.4 Protection levels (honest uncertainty)
```
PL_mag(t) = k · sqrt( σ_map²(O(t)) + σ_meas² + σ_model² )   accumulated over window
PL_fused(t) = f(PL_mag, PL_G, gating state)
alert if PL(t) > RNP requirement or |δ| > threshold
```
This is what makes the system *aviation-shaped*: RNP/ARAIM vocabulary, honestly scoped (we do NOT claim certification).

### 4.5 Graceful degradation (the demo behavior)
On spoof alarm: GNSS excluded → MagNav+INS continues → position error stays bounded (show % of distance) while **GPS-only-diverged baseline flies away**. On recovery: reinstate GNSS only after M consecutive consistent epochs (hysteresis — no flapping).

## 5. OBSERVABILITY / AVAILABILITY ("can mag-nav work here?")

Precomputed from the anomaly map along the route/window:
```
O(t) = RMS(∇B) along look-ahead window / σ_noise      (Fisher-information flavor)
```
- High O (rough magnetic terrain) → tight thresholds, trust mag, detect spoofing aggressively.
- Low O (magnetically smooth region) → loosen thresholds (avoid false spoof alarms), inflate PL.
- **Also a product feature**: pre-flight route availability map ("fly this corridor, not that one"). Venture doc uses this.

## 6. THREAT MODEL (measurement-level simulation — never RF)

Per FAA GNSS Interference Resource Guide taxonomy, simulated by corrupting the GNSS *solution/measurement stream*:

| Attack | Simulation | Expected failure without Ayaskant | PARAKH behavior |
|---|---|---|---|
| **Jamming** | GNSS dropout (noise floor) | INS drift grows unbounded | MagNav carries on; availability message |
| **Static spoof** | Constant position offset injected | Aircraft believes false position (FAA: "hazardously misleading") | δ jumps → alarm in < W epochs |
| **Takeover/drift spoof** | Slow ramp offset (m/min) | Slowly walked off course; RAIM silent | CUSUM catches the ramp; alarm with time-to-detect metric |
| **Time jump** | Clock step | PVT corruption downstream | Timestamp consistency check |
| **Map fault** (mag-side) | Corrupt map region / survey gap | Overconfident mag position | O(t) low → classified as map fault (AMISS-style), not spoofing |

⚠️ **Hard rule**: nothing is ever transmitted over the air. `gps-sdr-sim` exists (MIT license) but RF radiators are out of scope, out of the rules, and legally fraught — spoofing is emulated at the data level only. State this in the write-up.

## 7. DATA PLAN

| Asset | Source | Size | Use |
|---|---|---|---|
| Flight data (Flt1002/1007/2001 …2017) | DAF-MIT AIA open dataset, Zenodo doi:10.5281/zenodo.4271803 (v3: 12723700) | ~280 MB core | Dev/eval split; real evidence |
| Anomaly map (Ottawa region) | Included with flight data (survey map tiles) | small | Map-matching reference |
| EMAG2v3 global anomaly grid | NOAA NCEI doi:10.7289/V5H70CVX | 4.5 GB | Global context / alt routes / India region crop |
| Core field WMM2025 / WMMHR2025 | NOAA NCEI doi:10.25921/aqfd-sd83 / qb1c-vn52 | tiny | T_core removal |
| India aeromagnetic data (stretch) | GSI Bhukosh / geodataindia (public for non-restricted areas, 5 nT) | varies | India-rooted demo map layer |

**Dev/eval discipline**: Flt1002 = development (tuning allowed). Flt1007 + Flt2001 = held-out evaluation (never tune). Report both, including the ugly flights.

## 8. METRICS & REPORTING CONVENTIONS

- **Primary**: horizontal error as **% of distance travelled** (Q-CTRL convention; they report 0.006% best case, 0.14–0.6% typical at flight end). Also CEP50/95 in meters.
- **Integrity**: time-to-detect (s), detection rate, false alarms/hour, missed detections; **coverage** = fraction of time true error < PL (must be ≫ 99% — if it's not, say so).
- **Honest comparison table** (all on held-out flights):

| Method | Final error (% dist) | Detects static spoof | Detects drift spoof | Reports PL |
|---|---|---|---|---|
| GPS-only (under spoof) | — (misled) | ✗ | ✗ | ✗ |
| INS-only | drift | n/a | n/a | ✗ |
| MagNav-only | bounded | n/a | n/a | partial |
| GNSS/INS (RAIM-style) | good until spoof | ✗ (FAA) | ✗ | ✓ |
| **Ayaskant (PARAKH)** | bounded | ✓ | ✓ | ✓ |

## 9. HONEST LIMITATIONS (put these in the write-up verbatim-ish)

1. Results are on Canadian survey flights (Ottawa) with survey-grade sensors; transfer to a UAV with MEMS sensors is a **hypothesis**, not a result.
2. EMAG2v3 resolution (~3–4 km) sets an accuracy floor in anomaly-poor regions; high-res local maps are where the performance is (Q-CTRL says the same).
3. Tolles-Lawson compensation is imperfect in-cabin; algorithm science uses the clean stinger channel, in-cabin results reported as robustness.
4. Magnetic storms/diurnal variation add error; modeled coarsely (daily mean), not eliminated.
5. Protection levels are research-grade estimates, **not** certified RNP/ARAIM compliance. Certification is a multi-year path (this is honestly what the Venture Lab money funds).
6. Spoofing is emulated at the data level; real spoofer behavior (meaconing dynamics, receiver tracking loops) can differ.
7. Pre-kickoff work (data, baselines, specs) is declared; the PARAKH implementation + evaluation is the 36-h build.

## 10. KICKOFF IMPLEMENTATION TICKETS (order of work in the 36 h)

1. **T1** (3 h): PARAKH core — windowed NIS test + χ² thresholds. Unit tests on synthetic δ.
2. **T2** (3 h): CUSUM slow-drift detector + fault-isolation logic (O-gated).
3 **T3** (2 h): Protection-level estimator + coverage metric wiring.
4. **T4** (4 h): Experiment campaign — attacks × flights × methods → `results/*.csv` + figures. This block is sacred; no feature work during it.
5. **T5** (2 h): Demo capture (scenario: spoof at t=…, alarm at t=…, hold) → video footage.
6. **T6** (3 h): Write-up + deck + declaration refresh + repo packaging.

(Remainder = buffer, sleep, and the unexpected. See `04-36h-playbook.md`.)
