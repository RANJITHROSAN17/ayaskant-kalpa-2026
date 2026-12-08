# 00 · WORTH ASSESSMENT — is this real or a toy? (Read before committing)

*An independent, adversarial audit of Project Ayaskant — written because the question
"is this worth doing?" deserves a falsifiable answer, not enthusiasm. Updated after
prior-art stress-testing (multi-source spoof-detection literature, OSNMA authentication,
drone-magnetometry feasibility). Every claim is sourced in `06-evidence-bank.md` §G.*

---

## VERDICT

**Worth doing — with two honest asterisks.** The problem is unambiguously real, the
underlying science is proven at industry level, and the specific gap we target is
confirmed by the field's own literature. This is not a hackathon toy dressed up as a
product. But: (1) our contribution is a *differentiated piece of an active field*, not a
category-of-one invention — the claim must be phrased precisely; (2) real-world viability
is **tier-dependent**: it works with a boom-mounted sensor on a drone/aircraft, not with a
phone-grade chip inside the airframe. Both asterisks are manageable — and one of them is
tested in Week 1 for ~10 hours before you invest the rest.

| Layer | Grade | One-line |
|---|---|---|
| Problem is real | **10/10** | Regulators are issuing emergency procedures; Parliament is briefed; the FAA documents the receiver gap |
| Science works | **9/10** | Q-CTRL 22 m, SandboxAQ RNP-2 on 150+ flight hours, Boeing flight tests — on public maps |
| Our contribution is meaningful | **8/10** | Confirmed gap (below) — but phrase the novelty precisely or a literate jury will |
| Product viability | **7/10** | Real market, real buyers (defense/UAV), but sensor-tier dependent + long aviation certification tail |
| Hackathon win potential | **8.5/10** | Rubric-shaped, evidence-heavy, differentiated, honest |
| **Overall** | **DO IT** | With the kill-tests below gating the deep commitment |

---

## LAYER 1 · THE PROBLEM — 10/10, unarguable

- 2,354 GPS-interference incidents reported by Indian airlines (Nov 2023–Dec 2025); 623 over Delhi in Jan–Feb 2026 alone; Ministers confirmed it in both houses; DGCA issued an emergency SoP (10 Nov 2025) asking **humans** to detect and report within 10 minutes.
- The FAA's own guide: **"RAIM does not protect against GNSS spoofing"** — and spoofed data can corrupt the INS, trigger false terrain warnings, and persist after the event.
- Defense side: Indian Army GPS-denied drone trials reportedly failed across the board post-Op Sindoor; iDEX/ADITI problem statements explicitly demand GNSS-denied navigation.
- This is a *deteriorating* threat (cheap SDR spoofers, conflict-zone spillover), and the regulatory response is currently "report it manually." Detection automation is a product-shaped hole.

## LAYER 2 · THE SCIENCE — 9/10, proven at industry level

- Q-CTRL (2025): 22 m final accuracy = 0.006% of distance on **public** maps, 11–46× better than a strategic-grade INS. SandboxAQ: RNP-2 met 100% of 150+ flight hours on public NAMAM maps in an unmodified Beechcraft. Boeing flew quantum + AQNav without GPS for 4 hours (2024).
- Crucially for us: Q-CTRL's **ground-vehicle trial at ~50× noise-to-signal ratio still beat the INS 7×** (180 m on 17.5 km). The method degrades gracefully in noise — it does not need lab conditions.
- Open data exists for independent verification (USAF/MIT 40 h dataset) and open maps (EMAG2v3, WMM2025). We are not dependent on anyone's goodwill.

## LAYER 3 · OUR CONTRIBUTION — the sharp honest picture

**What the stress-test found:** "cross-check GNSS against an independent sensor to detect
spoofing" is an established research class — a 2026 review covers 67 publications
(2021–2026), with INS, vision, odometer, DME, carrier-phase and comms-signal as the
fusion sources. **Anyone claiming "first to cross-check GNSS with an independent sensor"
is wrong.** I updated our novelty statement accordingly.

**But the same literature hands us the justification:**
1. INS-based detectors have a documented, structural weakness: INS drifts, and slow-ramp
   spoofing is *misinterpreted by the filter as INS drift* (the review's "positive feedback
   contamination trap"). One measured setup held up only ~150 s on a phone-grade IMU
   before drift ruined the auditor. Slow-ramp spoofing is exactly the FAA's takeover case.
2. The review's stated fix: an external reference that is **absolute, drift-free, and
   outside GNSS's closed-loop correction** (their example: ground-based DME beacons).
   **Magnetic-anomaly map-matching is exactly such a reference** — and it does not appear
   among the mainstream fusion sources in that review. No infrastructure needed (unlike
   DME), works in darkness/over water (unlike vision), works under jamming (unlike any
   signal-based scheme).
3. On the MagNav side, AMISS (Stanford, Nov 2026) covers integrity for the *mag channel*
   on *synthetic* data — the GNSS-audit direction on real flights remains open.
4. The industry is literally asking for our product category: GPS World (Aug 2026),
   "Signal authentication is not navigation integrity," argues that receivers need an
   *independent evidence check between authentications*, honest degraded modes, and
   protection levels. That is PARAKH's design, stated by someone else, three months ago.

**Correct novelty claim (use this wording):**
> "To our knowledge, the first evaluation of magnetic-anomaly map-matching as the
> independent absolute reference for GNSS spoofing detection and two-way fault isolation,
> on real flight data, addressing the documented weakness of INS-based detectors against
> slow-ramp takeover spoofing."

**Grade: 8/10.** Differentiated and defensible; not a monopoly. (For a hackathon, more
than enough. For a patent, the claims must center the fault-isolation + observability-gating
logic, not "compare two sensors.")

## LAYER 4 · THE BUSINESS — 7/10, with a clear-eyed beachhead

The case FOR:
- Assured-PNT $1.35B (2025) → $4.83B (2030); India the fastest-growing region (35.3% CAGR, NavIC push).
- Buyers exist with budget: iDEX/ADITI (grants to ₹25 cr; a QPS magnetometer startup already won ₹25 cr), UAV OEMs, DGCA-driven airline demand.
- Competitive positioning is clean: SandboxAQ/Q-CTRL sell **hardware-heavy full stacks** (quantum sensors); authentication vendors work **inside the signal** (OSNMA/SAS). We are the **sensor-agnostic software integrity layer** — complementary to both. Nobody's product overlaps squarely with "mag-nav as GNSS auditor."
- Timing: OSNMA just went operational (Jul 2025) → the "auth vs integrity" conversation is live in every avionics boardroom right now.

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

## THE KILL-TESTS (do these BEFORE spending the full 120 h)

> **STATUS UPDATE (2026-12-07): all three kill-tests have now been executed on REAL data**
> (USAF/MIT flights Flt1002/1007/2001 + SGL Ottawa maps; `code/results/TEST_REPORT.md`):
> - **Test A — PASS** (3/4 segments; detail-band r = +0.85…+0.999 with collapsing controls)
> - **Test B — PASS**: the map-referenced auditor detects slow-takeover spoofing that the
>   realistic closed-loop GNSS/INS auditor MISSES (S2: only detector; S4 hard case: 292 s
>   vs MISSED) — the differentiation claim is validated on real noise
> - **Test C — PASS with measured caveat**: in-cabin sensor + Tolles-Lawson ≈ boom sensor
>   on calm segments (x1.1-1.3; residuals 946→84 nT); fails on maneuvering segments
>   (interference mimics spatial shift) → **pilot hardware spec = boom-mounted sensor**
> - Navigation: map-matching beats drifting INS by 1.2-23.4x on 3/4 segments (incl. the
>   3100-m hard case); loses only to a near-perfect INS (38 m/280 km) — honestly reported.
> **Verdict: premise confirmed. Proceed to full prep.**

Cheap, decisive, and they run inside prep Weeks 0–2. If a test fails, you pivot or stop —
that's the point.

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

## FINAL WORD

The rare combination here is: **real problem + proven physics + confirmed literature gap +
data to prove it independently + a regulator literally asking for the detector.** Most
deep-tech pitches have one or two of those. Do the three kill-tests first — if they pass
(as the literature strongly suggests they will), commit fully: the 120 prep hours, the 36
build hours, and seriously consider the Venture Lab track afterwards.

*Residual uncertainties I cannot resolve from a desk: exact MEMS-tier performance on your
target platform (Test C gives a proxy, not a verdict), and how fast authentication adoption
suppresses the spoofing market (F3 — re-check mid-2027).*
