> **Status (8 Dec 2026):** This is a proposed strategy, not a report of competition results. Rubric weights, organizer rules, market sizing, novelty, partner/pilot access, and any 36-hour build claims must be checked against primary sources and actual dated work before external use. The current revised real-flight evaluation is pending; see `code/GPS_DENIED_VALIDATION.md`.

# 01 · WINNING STRATEGY — Kalpa 2026 Deep Tech Hackathon

*Read time: 15 min. This is the "why" behind every task in the prep plan.*

---

## 1. WIN CONDITION: DECOMPOSE THE RUBRIC

Judging = 6 lines. We design an answer to each *before* we write code.

| Rubric line | Weight | Our designed answer | Where it lands |
|---|---|---|---|
| **Unique value proposition** — what's new, why it matters | 25% | Not "mag-nav works" (Q-CTRL/SandboxAQ proved that). New: **two-way integrity between GNSS and magnetic navigation** — detects spoofing/jamming, isolates which channel lies, degrades gracefully, and *reports honest protection levels*. Motivated by a live Indian aviation crisis. | Deck slides 2–5, write-up §2–3 |
| **Technical depth & research rigor** | 25% | Real flight data (USAF/MIT open dataset, 40 h); established baselines reproduced (Tolles-Lawson compensation, EKF map-matching); innovation on top (PARAKH: windowed NIS + CUSUM + observability-gated thresholds); evaluation protocol stated up-front (held-out flights, attack sweep, ROC/coverage); we cite and extend the newest prior art (AMISS, Nov 2026). | Write-up §4, slides 6–7 |
| **Commercial potential** — pilot & Venture Lab plan | 25% | Research hypotheses only: verify market estimates, identify a specific buyer and test willingness to pilot; no partner, funding, or field trial is committed. | Slide 9, `docs/05-venture-case.md` |
| **Honesty of claims** | 10% | Pre-kickoff declaration, AI-usage disclosure, limitations slide, no claim without a number and a citation, simulation vs real data labeled explicitly. | Slide 10 + declaration |
| **Build window / pilot proximity** | 10% | No build-window or pilot-readiness claim until supported by dated work records, official rules, and evidence of partner interest. | Timeline in write-up §1 |
| **Clarity** | 5% | One diagram, one demo, one metric convention (% of distance), ≤1000 words, 3-min video storyboarded. | Everywhere |

**Points math**: the two heaviest lines (UVP + tech depth = 50%) are won by *the novelty + the evidence*. Do not let venture polish steal time from experiments. Do not let extra features steal time from the demo.

## 2. TRACK BRIEF → OUR INTERPRETATION

> "Build a navigation method that keeps working when satellite signals are **jammed or spoofed**, using **public magnetic-field flight data**."

Three contract terms:
1. **"keeps working"** → must show *continuity of a bounded position solution*, not just detection.
2. **"jammed or spoofed"** → must handle *both* denial (dropout) and deception (false position). Deception is the hard, differentiated half — most teams will only show jamming.
3. **"public magnetic-field flight data"** → the DAF-MIT AIA open flight dataset is exactly this. Use it. Quote it.

**Likely challenge-statement variants (Jan 16) and our adaptation plan:**
- *V1: "Demonstrate navigation under GNSS denial"* → our baseline demo is already this; add integrity layer.
- *V2: "Detect/withstand spoofing specifically"* → this is our core; we are pre-adapted.
- *V3: "Show your method on a provided dataset"* → our data pipeline accepts any HDF5 with standard channels; port in 2–3 h.
- *V4: "Include a vehicle/altitude/regime constraint"* → our metrics harness is regime-agnostic; re-run experiments.
- *Plan*: kickoff hour 1 is spent matching our harness to their exact wording; everything else stands.

## 3. THE PRODUCT CONCEPT

**Ayaskant** — navigation supervisor (software layer between sensors and autopilot/FMS):
- Runs three channels: GNSS/INS, MagNav/INS, and pure INS.
- **PARAKH** cross-checks the channels continuously (statistical consistency tests + change detection).
- On spoof alarm: excludes poisoned GNSS, continues on MagNav/INS (bounded error), announces **protection level** ("position is within X m with Y confidence").
- On magnetic-map degradation (flat terrain, survey gaps): admits it, inflates uncertainty, leans on INS — *an honest navigator*.
- Bonus layer: **route availability map** — where mag-nav will/won't work, computed from public maps before takeoff (planning product for drone corridors).

**UVP sentence (use verbatim):**
> "Ayaskant is the first navigation supervisor to cross-check GNSS against magnetic-anomaly navigation in both directions — detecting spoofing and jamming in seconds on real flight data, holding a bounded position when GPS lies, and reporting honest protection levels when it cannot guarantee one."

## 4. THE MOAT — WHY US, WHY NOW

1. **Prior art is mapped** (see `06-evidence-bank.md` §G): Q-CTRL/SandboxAQ = hardware-forward mag-nav accuracy; AMISS = integrity *for MagNav itself* (map faults, synthetic data). Multi-source GNSS-spoof detection is an active field (67 papers, 2021–26: INS/vision/odom/DME/carrier-phase fusion) — **but magnetic-anomaly map-matching is absent from the mainstream fusion sources**, and INS-based detectors have a documented structural weakness against slow-ramp spoofing ("positive feedback contamination trap" — the filter mistakes spoof drift for INS drift; phone-grade IMU auditor valid only ~150 s). The field's own prescription — "an external reference that is absolute, drift-free, and outside GNSS's closed loop" (their example: DME beacons) — *is* magnetic map-matching. We cite the frontier and stand in the gap it names. **Unverified novelty hypothesis (do not present as fact):** a focused evaluation of magnetic-anomaly map-matching as independent evidence for GNSS integrity may be a useful research question. The literature scan is incomplete, and the revised real-flight evaluation is pending. Avoid all "first", "only", and superiority language until a documented search and valid results support a narrowly scoped claim.
2. **Data moat**: DAF-MIT open dataset is the field's benchmark; we run it end-to-end. Cheap credibility, unarguable.
3. **India moat**: DGCA incident data (2,354 incidents), DGCA SoP (Nov 2025) *demanding real-time spoof detection* — we are literally building the detector that SoP asks humans to do manually. Plus GSI aeromagnetic data + NavIC-resilience framing + iDEX alignment. "Most India-Rooted IP" is designed, not hoped for.
4. **Honesty moat**: most teams will overclaim. Our limitation list + declaration + coverage metrics will *feel* like a research lab. (10% of score, plus it inflates the 25% "technical depth" perception.)
5. **36-h moat**: solo + pre-frozen infrastructure means the build window is spent on exactly one new thing, deeply, instead of five things badly.

## 5. COMPETITIVE LANDSCAPE (what other teams will do → our counter)

| Their likely build | Their weakness | Our counter |
|---|---|---|
| "Particle filter mag-nav in simulation" | No real data; no threat model | Real flights + real attack taxonomy + honest baselines |
| "Neural network maps magnetometer → position" | Opaque, unverifiable claims; needs training data | Explainable filters + coverage metrics + cite-the-frontier |
| "INS + magnetometer fusion demo on phone/drone" | Toy scale; no integrity story | Same physics at benchmark rigor + the integrity layer they lack |
| "Use ML to compensate aircraft noise" | That's MIT's 2020 challenge, solved territory | We use compensation as *infrastructure*, innovate one layer up |
| Track 2/3 crowd (bigger) | — | Track 1 needs geomag + estimation fluency = built-in filter against casual entrants |

## 6. SCORING PLAYBOOK (tactical)

- **Open with the Indian number** (2,354 incidents / 623 in Delhi), not with magnetism. Context before science.
- **One metric convention** everywhere: horizontal error as % of distance travelled (Q-CTRL convention). Convert everything.
- **Show the failure of GPS first** in the demo (spoof → drift), then the fix. Story = contrast.
- **Name-check AMISS + Q-CTRL** in the write-up: "state of the art says X; we add Y". Judges reward literate teams.
- **Never say "military-grade", "unbreakable", "perfect"**. Say "bounded", "detected in N s", "% of distance", "we cannot guarantee X when Y".
- **End every artifact with the honest limitation + the pilot next step.**

## 7. RISK REGISTER

| Risk | Likelihood | Impact | Mitigation |
|---|---|---|---|
| Data download fails / huge (EMAG2v3 4.5 GB) | Med | High | Download in Week 0; mirror region crop; simulator fallback on synthetic anomalies |
| MagNav accuracy worse than hoped on some flights | Med | Med | Pre-select flights/segments with clear anomaly signal in Week 2; report all, highlight representative — never cherry-pick silently |
| Compensation quality limits results | Med | Med | Use stinger (clean) channel for algorithm science; in-cabin results as robustness appendix |
| Challenge statement differs sharply (V3/V4) | Med | High | Harness is data-format-agnostic; hour-1 adaptation step in playbook |
| Solo burnout in 36 h | High | High | Sleep block in playbook (honesty & clarity scores depend on video quality); pre-made meals; no all-nighter before video |
| Jury skepticism on "36 h" novelty | Low | Med | Declaration + honest timeline diagram; novelty is *design* (weeks of prior art work) + implementation in-window |
| Last-minute submission failure | Low | High | Submit 22:00 → target 20:00; full package dry-run on 9–10 Jan |

## 8. ADAPT TRIGGERS (watch items)

- **Jan 11** — track briefs published: re-read this file's §2, adjust V-variant odds, update playbook hour 1.
- **Jan 12** — jury announced on the Unstop page: if it includes aviation/defense names → lean venture/operational framing; if academic → lean methods/evaluation framing.
- **Kickoff** — challenge statement: select V1–V4 path in 15 minutes, commit, don't relitigate.
