> **Template only (8 Dec 2026):** Every slide idea and claim below is a draft prompt, not a finding or approved submission. Confirm organizer criteria; replace unverified comparative, novelty, build-window, and market claims with current evidence or omit them.

# 08 · DECK OUTLINE — exactly 10 slides (submission deliverable)

*Rule from organizers: up to 10 slides. Every slide = one idea. Design: dark navy/charcoal + one accent (amber), generous whitespace, 24pt+ body text, no clip art. Numbers in the same % convention everywhere.*

---

**S1 — Title**
- "AYASKANT — Detecting GPS Spoofing with Earth's Magnetic Field"
- Subtitle: Two-way integrity for navigation without satellites · Track 1 · [Name] · Kalpa 2026
- *Visual: subtle magnetic-anomaly heatmap as background. Speaker: 10 s, no throat-clearing.*

**S2 — The sky is lying (the problem)**
- Big number: **2,354** GPS-spoofing incidents in Indian airspace (Nov 2023–Dec 2025) — 623 in Delhi in 2 months
- DGCA SoP, 10 Nov 2025: report spoofing within 10 minutes — *detection is manual today*
- Pull quote: *"RAIM does not protect against GNSS spoofing."* — FAA
- *Speaker: the problem is not navigation accuracy — it's trust.*

**S3 — Why magnetic navigation (the physics, fast)**
- Earth's crustal anomalies = a natural fingerprint (10–100 nT over km-scale)
- Proven: Q-CTRL 22 m / 0.006% of distance on *public* maps (2025); AQNav met RNP-2 on 150+ flight hours
- Research question: could magnetic-map matching supply independent integrity evidence? Review current prior art before describing novelty; do not claim nobody does this.
- *Visual: anomaly map + flight track.*

**S4 — What we built (system diagram)**
- The one diagram: 3 channels (GNSS/INS · MagNav/INS · INS) → PARAKH → position + integrity flag + protection level
- One-liner: "PARAKH cross-checks GNSS against magnetic navigation — in both directions."
- *Speaker: 20 s. Do not explain the EKF here.*

**S5 — How PARAKH works (3 steps)**
- 1. Disagreement test (windowed NIS, χ²) + CUSUM for slow drift-spoofer ramps
- 2. Candidate fault-isolation design: INS as short-term reference + map-observability gating (implementation and performance require verification)
- 3. Intended degraded/abstaining behavior; do not imply a validated protection level or navigation guarantee
- *Footnote: compare with AMISS only after reviewing the paper and confirming the scope; no extension or novelty claim is established.*

**S6 — Evidence: real flights (results table 1)**
- Dataset callout: US Air Force / MIT open flight data — 40 h, Ottawa, real sensors (cite Zenodo)
- Table: INS-only [E1]% vs MagNav [E2]% vs **Ayaskant under spoof [E3]%** (% of distance)
- Held-out evaluation protocol line (dev Flt1002 / eval Flt1007+2001)
- *Speaker: "real data, held-out flights, one metric convention."*

**S7 — Evidence: under attack (results table 2)**
- Attack matrix: jamming / static spoof / drift takeover / time jump × detection ✓✗
- Numbers: detection latency [E4]/[E5], false alarms [E6]/h, integrity coverage [E7]%
- *Visual: error-vs-time plot — GPS-only diverges, ours stays bounded, alarm marker at t.*

**S8 — The demo (money shot)**
- Screenshot/frame from the video: spoof injected → PARAKH alarms → position held
- Three captions: t=0 spoof begins · t=[X] alarm, GNSS excluded · final error [E3]% of distance
- *Speaker: play the clip if time allows (≤45 s).*

**S9 — Venture: the trust layer for Indian navigation**
- Present only verified customer-discovery evidence; if none, show the market hypothesis and its limits rather than a forecast as addressable demand
- Pilot: label any proposed UAV evaluation as a plan; no partner, budget, or 90-day commitment is established
- Do not imply patentability, ownership of third-party data, or an IP strategy without legal/source review
- *Visual: one market bar + the 90-day plan strip.*

**S10 — Honest close**
- Limitations in plain words (3 lines): survey-grade sensors not UAV-MEMS yet · map resolution floor · PLs not certified RNP
- Build-window statement: provide only after completing a dated declaration and checking it against actual work and official rules; otherwise omit.
- The ask: "Venture Lab: ₹5L, 90 days, a flying pilot + provisional + India's first open spoofing×magnetics dataset"
- Contact + repo QR

**Finals version (23–24 Jan):** same 10 slides, + appendix slides (Q&A bank from `05-venture-case.md` §7, full results, demo backup video). Never show appendix unless asked.
