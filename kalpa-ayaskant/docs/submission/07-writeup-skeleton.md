# 07 · WRITE-UP SKELETON — ≤ 1,000 words (submission deliverable)

*Draft template only—not submission-ready. Verify against the official challenge brief and update after the build window. Do not reuse claims below verbatim.*

> **Validation hold (8 Dec 2026):** the committed real-flight report is an archived legacy run (reference-position IGRF correction and incorrect ppigrf coordinate order). The revised GPS-denied-after-initial-fix path has no regenerated real-data metrics yet. Replace every performance/novelty claim with verified results after the rerun; disclose pre-kickoff work exactly. See `../../code/GPS_DENIED_VALIDATION.md`.

---

**Title:** Ayaskant: Detecting GPS Spoofing with Earth's Magnetic Field — Two-Way Integrity for Navigation Without Satellites

**Track:** 1 — Navigation Without GPS · **Team:** [name], solo · **Contact:** [email]

### §1 Context — what we built and when [80 words]

> During the 36-hour build window we implemented PARAKH, a two-way integrity monitor that cross-checks GNSS against magnetic-anomaly navigation on real flight data, detects spoofing and jamming, isolates the faulty channel, and maintains a bounded position fix when satellite signals lie. Pre-kickoff work — public data acquisition, baseline reproduction, threat-model design (fully declared below) — was infrastructure; the integrity algorithm, its evaluation campaign, the demo, and this submission were built inside the window.

*(Fill exact hours + link the declaration.)*

### §2 Problem [120 words]

> GPS spoofing is now routine in Indian airspace: airlines reported 2,354 interference incidents between Nov 2023 and Dec 2025 — 623 around Delhi in Jan–Feb 2026 alone — and DGCA issued an emergency SoP on 10 Nov 2025 requiring pilots to report spoofing within ten minutes. Detection is manual because receivers can't self-diagnose: per the FAA's interference guide, "RAIM does not protect against GNSS spoofing." Meanwhile magnetic-anomaly navigation has matured — Q-CTRL's 2025 flight trials achieved 22 m accuracy (0.006% of distance) on public maps — but it is used as a replacement for GNSS, not as its auditor. The open question in the track brief — keep navigation working when signals are jammed *or spoofed* — is an integrity question.

### §3 Approach — PARAKH [250 words]

Explain in this order (each = 2–3 sentences):
1. **Three channels, one truth**: GNSS/INS, MagNav/INS (EKF map-matching on Tolles-Lawson-compensated magnetometer data vs. WMM2025+anomaly map), pure INS.
2. **Disagreement is the alarm**: windowed normalized-innovation-squared test between GNSS and MagNav solutions (χ²), plus CUSUM change detection for slow drift-type spoofing that instantaneous tests miss.
3. **Fault isolation — two-way**: uses INS as short-term referee and a map-observability score O(t) to classify a disagreement as *GNSS fault* (spoof/jam → exclude GNSS) vs *map fault* (magnetic-poor region → inflate uncertainty, admit degradation). This bidirectional isolation on real data is the contribution; AMISS (Nov 2026) covers map faults on synthetic data only.
4. **Honest protection levels**: PL(t) bounds position error from map quality + noise; the system says when it *cannot* guarantee a bound.
5. **Graceful degradation**: on alarm, MagNav+INS carries the solution; GPS-measurement injection is emulated at the data level (no RF transmission, ever).

### §4 Results [250 words]

*(One table + three sentences per finding. Convention: horizontal error as % of distance travelled — Q-CTRL's convention.)*

| Method | Final error (% dist) | Static spoof detected | Drift spoof detected | PL reported |
|---|---|---|---|---|
| GPS-only under spoof | [e.g., misled >X m] | ✗ | ✗ | ✗ |
| INS-only | [E1] | — | — | ✗ |
| MagNav-only | [E2] | — | — | partial |
| GNSS/INS (RAIM-style) | — | ✗ | ✗ | ✓ |
| **Ayaskant (PARAKH)** | **[E3]** | **✓ [E4]** | **✓ [E5]** | **✓ [E7]** |

- Finding 1 (accuracy): MagNav held [E2]% of distance on held-out Ottawa flights (DAF-MIT open dataset, 40 h), vs [E1]% for velocity-aided INS — a [×]× improvement, consistent with published public-map results (Q-CTRL reports 11–46×).
- Finding 2 (detection): PARAKH detected static spoofing in [E4] and drift spoofing in [E5], at [E6] false alarms/hour.
- Finding 3 (integrity): true error stayed under the reported protection level [E7]% of the time — the system's self-reported trust was honest.

### §5 Honesty & limitations [120 words]

> Canadian survey flights with survey-grade sensors; MEMS-on-UAV transfer is a hypothesis (pilot plan below). EMAG2v3's ~3.5 km resolution sets an accuracy floor in magnetically smooth terrain — our observability metric identifies those regions and degrades honestly rather than overclaiming. Compensation is imperfect in-cabin (robustness results in appendix). Protection levels are research estimates, not certified RNP compliance. Spoofing is emulated at the data level. Pre-kickoff artifacts (data, baselines, specs) are declared in full; nothing fabricated before kickoff is presented as window output. All figures reproduce from the submitted repo with one command.

### §6 Venture & pilot [100 words]

> Assured PNT is a $1.35B→$4.83B market (2025→2030) growing fastest in India (35.3% CAGR, NavIC era). Ayaskant is the trust layer any GNSS/INS platform can adopt — software, sensor-agnostic, complementary to quantum sensors (e.g., ADITI-funded QPS programs). The ₹5L Venture Lab plan: COTS sensor kit + UAV OEM pilot → detect induced spoofing on a live Indian UAV in 90 days → provisional patent on PARAKH + open incident dataset. Beachhead: UAV OEM SDK licenses; iDEX/ADITI GNSS-denied problem statements are the named entry.

### §7 AI usage & declaration [80 words]

> [Template in `10-declaration-ai-disclosure.md` — e.g.: AI assistance (Claude, Arena.ai) used for literature search, code scaffolding, and editorial passes; all algorithms designed, reviewed, and validated by the team member; all experimental results produced by running the submitted code on the public dataset; no AI-generated claim appears without human verification. Pre-kickoff work: data acquisition, baseline reproduction, threat-model design — declared and listed in the appendix.]

**Post-submit check**: read aloud once; confirm ≤1000 words; confirm every number matches the results CSVs; confirm limitations section survived editing (it's 10% of the score).
