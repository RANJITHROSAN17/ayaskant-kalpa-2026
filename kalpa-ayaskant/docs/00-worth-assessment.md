# 00 · WORTH ASSESSMENT — is this real or a toy? (Read before committing)

> **Status (8 Dec 2026):** This is an internal, preliminary feasibility memo, not an independent audit, verified market study, complete prior-art search, or assessment of validated Ayaskant performance. Its cited URLs and claims have not been independently rechecked in this pass; consult `06-evidence-bank.md` and re-open primary sources. The revised estimator has no regenerated real-flight results. Scores below are removed because they implied precision unsupported by the available evidence.

*This memo frames questions to test and records candidate evidence. It is not an endorsement, product-readiness claim, or hackathon win prediction.*

---

## VERDICT

**Worth investigating; not yet demonstrated.** The problem appears consequential based on the cited material, but those sources need rechecking. Prior work shows that magnetic navigation has been tested by other teams; it does not validate this implementation. Whether magnetic-map matching provides useful GNSS-integrity evidence, whether the method is novel, and whether a viable buyer exists remain open questions. The revised real-flight evaluation is the immediate technical gate.

| Question | Current status | What would change the assessment |
|---|---|---|
| Is the user problem material? | Plausible; cited incident/rule claims need primary-source verification. | Confirm current primary sources and talk to affected operators. |
| Does the method work? | Unknown for the revised estimator; archived results are not valid evidence. | Pass the declared real-flight protocol on held-out data, including convergence and failure analysis. |
| Is the contribution distinct? | Unsettled; the literature review is incomplete. | Document a reproducible prior-art search and narrowly delimit the claim. |
| Is there a product/customer? | Hypothesis only; no buyer, pilot, or market demand is established here. | Conduct customer discovery and obtain evidence of a specific unmet need. |
| Is this likely to win? | Not estimable from this repository; official rubric and competition outcome are unverified. | Confirm the rubric and assess against demonstrated results, not planned features. |

---

## LAYER 1 · THE PROBLEM — source-backed hypothesis to verify

- 2,354 GPS-interference incidents reported by Indian airlines (Nov 2023–Dec 2025); 623 over Delhi in Jan–Feb 2026 alone; Ministers confirmed it in both houses; DGCA issued an emergency SoP (10 Nov 2025) asking **humans** to detect and report within 10 minutes.
- The FAA's own guide: **"RAIM does not protect against GNSS spoofing"** — and spoofed data can corrupt the INS, trigger false terrain warnings, and persist after the event.
- Defense side: Indian Army GPS-denied drone trials reportedly failed across the board post-Op Sindoor; iDEX/ADITI problem statements explicitly demand GNSS-denied navigation.
- This is a *deteriorating* threat (cheap SDR spoofers, conflict-zone spillover), and the regulatory response is currently "report it manually." Detection automation is a product-shaped hole.

## LAYER 2 · PRIOR WORK — not validation of this implementation

- Q-CTRL (2025): 22 m final accuracy = 0.006% of distance on **public** maps, 11–46× better than a strategic-grade INS. SandboxAQ: RNP-2 met 100% of 150+ flight hours on public NAMAM maps in an unmodified Beechcraft. Boeing flew quantum + AQNav without GPS for 4 hours (2024).
- Crucially for us: Q-CTRL's **ground-vehicle trial at ~50× noise-to-signal ratio still beat the INS 7×** (180 m on 17.5 km). The method degrades gracefully in noise — it does not need lab conditions.
- Open data exists for independent verification (USAF/MIT 40 h dataset) and open maps (EMAG2v3, WMM2025). We are not dependent on anyone's goodwill.

## LAYER 3 · OUR CONTRIBUTION — the sharp honest picture

**Prior-art lead, not a completed review:** the cited literature is a starting point. Its scope and the search for magnetic-map-matching work must be rechecked. Do not make a “first” claim based on this memo.

**Candidate rationale to check in the primary papers:**
1. INS-based detectors have a documented, structural weakness: INS drifts, and slow-ramp
   spoofing is *misinterpreted by the filter as INS drift* (the review's "positive feedback
   contamination trap"). One measured setup held up only ~150 s on a phone-grade IMU
   before drift ruined the auditor. Slow-ramp spoofing is exactly the FAA's takeover case.
2. The review's stated fix: an external reference that is **absolute, drift-free, and
   outside GNSS's closed-loop correction** (their example: ground-based DME beacons).
   **Magnetic-anomaly map-matching could be investigated as one candidate reference.** Its
   availability, independence, coverage, and performance under jamming/terrain conditions
   need to be established rather than assumed.
3. AMISS and GPS World are cited as potentially relevant sources in the evidence bank.
   Re-open the papers/articles and check what they actually establish before describing
   the relationship to Ayaskant or claiming a market need.

**Unverified research question (not novelty wording):**
> Can magnetic-anomaly map matching provide useful independent evidence for GNSS integrity under a clearly specified threat model and real-flight evaluation protocol?

This is a question to test, not a “first,” novelty, patentability, or superiority claim. The current prior-art scan is incomplete, and no revised real-flight results are available.

## LAYER 4 · BUSINESS HYPOTHESES — unvalidated

Potentially relevant context, all requiring verification:
- Published market reports offer top-down forecasts; these do not establish Ayaskant's addressable market, customer need, or willingness to pay.
- Grants, UAV OEMs, and aviation operators are possible discovery targets, not buyers or partners confirmed by this project.
- Product positioning versus other navigation/integrity offerings is provisional; no complete competitor scan or customer validation is recorded here.

The case AGAINST (be honest with yourself):
- **Sensor tier**: platform interference is 100–1000× the anomaly signal (Q-CTRL). Drone-magnetometry literature: ~10 nT noise at 0.5 m from the airframe vs anomalies of ~280–700 nT at low altitude — but only ~<1 nT noise at 3 m on a boom. So: **a chip inside the airframe won't do it; a boom-mounted sensor will.** Our pilot design must specify this (it's standard practice in drone magnetics, so it's a BOM detail, not a miracle — but it must be stated, not hidden).
- **Threat evolution**: OSNMA + future signal authentication shrink *forged-data* spoofing. But their own documentation says they don't prevent spoofing/meaconing or jamming; practical replay attacks have already defeated OSNMA on commercial receivers; and a receiver-clock analysis shows a cheap TCXO can hide ~18 km of replay displacement for a minute. Plus GPS itself has no authentication today. The threat shrinks but persists — and **jamming, the other half of the brief, no signal authentication addresses at all.**
- **Certification tail**: commercial aviation needs DO-178-level rigor (years, crores). Beachhead must be drones/defense/civil-security, where software can be fielded as an add-on.

## LAYER 5 · THE FOUR THINGS THAT WOULD MAKE IT USELESS (and their mitigations)

| # | Failure mode | How it kills us | Mitigation / test |
|---|---|---|---|
| F1 | Cheap internal sensors can't see the anomaly | Product impossible below ₹-class boom sensors | DAF-MIT data contains BOTH clean (stinger) and noisy (cabin) channels — we can measure the sensor-tier gap directly. **Kill-test C below.** Pilot spec uses a 2–3 m boom (proven practice). |
| F2 | Magnetically bland terrain (plains/ocean) | Navigator unavailable where needed | This is *why* the observability layer exists: honest "unavailable" + route planning. Honest degradation is a feature the brief rewards (Honesty 10%) and aviation demands. |
| F3 | Authentication (OSNMA/SAS) makes spoofing rare | Market evaporates | Partially: meaconing persists within clock bounds; GPS unauthenticated; many legacy receivers; **jamming untouched by authentication**; and the integrity layer is complementary, not competing. Re-check market in Q2-2027. |
| F4 | Slow-ramp spoofing defeats even the mag auditor | Novelty claim fails | **Kill-test B below.** If detection latency is poor, reframe as "integrity + availability layer" (still defensible, weaker story). |

## FEASIBILITY TESTS — proposed gates; revised-method results pending

> **Status (8 Dec 2026):** The checked-in report is an archived legacy run and is not valid
> evidence for the revised GPS-denied estimator. No real-flight rerun of the revised method
> has been verified. Earlier reported outcomes (including kill-test labels) must not be
> treated as current results. See `../code/GPS_DENIED_VALIDATION.md`.

The following are proposed experiments, not completed checks. Re-plan them against the current event schedule and evaluation protocol; if a gate fails, document the failure and adjust the research question.

- **Test A — does the signal exist in the data? (≈2 h, Week 0)**
  Correlate compensated anomaly vs map along the true track on Flt1002.
  **Pass:** correlation > 0.5 on at least two flights. **Fail ⇒** data/pipeline issue; if it persists after debugging, the whole premise is unverified → stop and rethink.
- **Test B — does our differentiation hold? (≈1 day, Week 1–2)**
  Inject a slow ramp spoof (≤50 m/min) and compare: INS-only auditor vs map-referenced auditor.
  **Pass:** INS auditor misses/delays >5 min or drifts unboundedly; mag auditor detects <5 min at <0.5 false alarms/h. **Fail ⇒** novelty story weakens → pivot framing to integrity/availability, or reassess.
- **Test C — sensor-tier reality check. (≈half day, Week 2)**
  Re-run the navigator on the *in-cabin noisy* channel (compensation only) vs the stinger.
  **Pass:** degradation <3× (credible cheap-sensor story). **Fail (>10×) ⇒** pilot becomes boom-sensor-only; adjust the venture's BOM claims — the project survives, the story tightens.
- **Test D — market smell test. (Weeks 2–4, opportunistic)**
  Two conversations: someone in the drone/defense ecosystem, someone in avionics/aviation ops. Not a survey — ask "who detects spoofing today, and what would you pay for the detector?" If nobody cares even hypothetically, downgrade the venture narrative (the hackathon entry still stands).

## NEXT DECISION

Treat this project as a research prototype with an interesting, unvalidated hypothesis.
The next decision gate is the revised real-data evaluation, followed by a documented prior-art
review and customer discovery. Do not infer product readiness, regulatory demand, event
compliance, or commercial viability from plans or archived metrics.
