> **Status (8 Dec 2026):** This is a hypothesis and pitch-planning document, not validated market research, customer discovery, a committed pilot, or product readiness. Market figures, customer counts, regulatory interpretation, funding paths, and performance statements require source verification and primary evidence before external use.

# 05 · VENTURE CASE — Ayaskant Navigation

*Commercial potential is 25% of the score and the gateway to the Kalpa Venture Lab (up to ₹5 lakh capital + investor/client network). This doc is slide 9 + the finals' second half.*

---

## 1. THE PROBLEM (live, documented, Indian)

- **2,354 GPS interference/spoofing incidents** reported by airlines over India, Nov 2023 – Dec 2025; **623 in Delhi airspace alone in Jan–Feb 2026** (Minister of State for Civil Aviation, Lok Sabha). Contingency procedures were needed for spoofed flights on Delhi's Runway 10.
- DGCA responded with Advisory Circular ANSS AC 01 (2023) and an emergency **SoP dated 10 Nov 2025 requiring pilots/ATC to report spoofing within 10 minutes** — i.e., the official mitigation today is *human reporting*. Detection is manual. That's a product-shaped hole.
- Border region: 465 incidents (Amritsar/Jammu) Nov 2023–Feb 2025. Military UAV problem is worse: post-Operation Sindoor (May 2025) Indian Army GPS-denied drone trials reportedly saw **zero of 46 indigenous makers pass**; the next iDEX cycle explicitly prioritizes GPS-alternative navigation; ₹10,000 cr earmarked for EW-hardened prototypes (defense press reporting — single-source, cite carefully).
- **Existing receivers cannot detect spoofing**: FAA's own guide — *"RAIM does not protect against GNSS spoofing."*
- India imports ~54,000 t/yr of rare-earth magnets and flies aircraft it can't always position truthfully. **PNT resilience is a sovereignty gap** — and NavIC (India's own GNSS) needs exactly this kind of anti-spoof backup layer.

## 2. THE PRODUCT

**Ayaskant** — a software navigation-supervisor (SDK + integrity engine) for aircraft and drones:
- **Core**: PARAKH two-way integrity monitoring (GNSS ↔ magnetic-anomaly navigation), spoof/jam detection in seconds, graceful degradation to bounded error, honest protection levels.
- **Layer 2**: pre-flight **route availability maps** (where magnetic navigation will hold) — a planning product for drone corridors and airlines.
- **Layer 3 (roadmap)**: India magnetic-anomaly map service (from GSI/NAGMP public data → enriched survey layers) + fleet learning of interference incidents (turn DGCA-style reporting into an automated feed).

**Positioning**: not competing with GNSS receivers or quantum sensors — we are the **trust layer** that sits on top of whatever sensors the platform has. Complements NavIC; complements quantum magnetometers (e.g., QuBeats' ₹25cr ADITI win — we'd run on their sensor too).

## 3. MARKET (numbers with sources — see evidence bank)

- Assured-PNT market: **$1.35B (2025) → $4.83B (2030), 28.9% CAGR** (TBRC). India is the **fastest-growing region at 35.3% CAGR**, driven by NavIC dual-frequency adoption, rail/highway/coastal-safety mandates.
- GPS anti-jamming systems: $5.05B (2025) → $6.63B (2030) — hardware we integrate with, not compete against.
- Serviceable beachhead (bottom-up): Indian UAV OEMs + defense programs. India's drone market is growing at ~15%+ CAGR under Drone Rules 2021/PLI; every GPS-denied program needs an INS+aide. Conservative beachhead: 20 OEM/program integrations × ₹5–15 L/yr license ≈ ₹1–3 cr ARR in year 2, expanding via defense/avionics contracts.

## 4. PILOT PLAN (what ₹5 lakh buys in the Venture Lab — the "first pilot" the rubric asks for)

| Item | Cost (est.) | Outcome |
|---|---|---|
| COTS sensor kit (fluxgate/3-axis magnetometer + tactical-grade IMU + baro, e.g., MMC5983/HMC-class + ICM-class) | ₹60–90k | Ground/vehicle-grade data logger |
| UAV integration with a partner OEM (approach ideaForge/NewSpace/Garuda/Asteria-class or a university aero lab) | ₹1–1.5k × 10 test days | Real drone flight logs in Indian airspace |
| Field data collection → India anomaly demo layer (with GSI public data as base) | time + travel | "Most India-Rooted IP" made real |
| 90-day milestone | — | Detection performance on live UAV data; published pilot report; first paid PoC letter |

**Pilot success metric**: PARAKH detects induced GNSS spoofing on a real UAV in flight with < X s detection and < Y m post-attack error (fill X, Y from the 36-h benchmark, scaled).

## 5. GO-TO-MARKET (honest sequencing)

1. **Defense/paramilitary first** (iDEX/ADITI problem statements literally ask for GNSS-denied navigation; grant capital available up to ₹25 cr). We are a software layer they can adopt under existing programs.
2. **UAV OEMs** (B2B SDK license per airframe/seat) — fastest to pilot, no certification needed for non-aviation-critical use.
3. **Aviation (commercial) long-term** — requires DO-178/ARP4754 certification path (years, ₹₹₹); position as "certification-ready research prototype", never claim certified status today. DGCA SoP adoption makes the buyer conversation real.
4. **Map-as-a-service** — India magnetic anomaly layers + availability API (recurring revenue, data network effects).

## 6. IP STRATEGY (the "India-Rooted IP" award angle)

- **Patentable core**: two-way integrity monitoring between GNSS and magnetic map-matching (fault isolation logic + protection levels). Draft claims from PARAKH spec §4 before kickoff → file provisional in the Venture Lab.
- **Open-core moat**: publish the benchmark + attack suite (open science = "Best Use of Evidence" + community adoption + standard-setting), keep PARAKH implementation + India map layers proprietary.
- **India-rooted**: built on India's own data (GSI/NAGMP aeromagnetics), aligned to India's own systems (NavIC, DGCA SoP), solving India's own documented incidents, with IP domiciled in India. Story writes itself — but let the *evidence* carry it (no flag-waving; the jury respects substance).

## 7. Q&A BANK (finals — expect these)

| Likely question | Short honest answer |
|---|---|
| "Q-CTRL/SandboxAQ already do mag-nav — what's new?" | They prove mag-nav accuracy with their own hardware; AMISS proves integrity for the mag side on synthetic data. **Nobody cross-checks GNSS against mag-nav to catch spoofing on real flights.** We cite both and fill that gap. |
| "Is this just Tolles-Lawson + an EKF?" | Infrastructure, yes — declared as prior art. The contribution is PARAKH: bidirectional fault isolation with observability gating + protection levels, evaluated under a spoofing threat model. |
| "How accurate is it, honestly?" | X% of distance on held-out Ottawa flights vs Y% for velocity-aided INS (fill from results). Q-CTRL's hardware does 0.006%–0.6% on public maps; we're a software layer working toward that envelope on cheaper sensors. |
| "Will MEMS sensors on a drone work?" | Untested — that's exactly what the pilot is for. We say hypothesis, not result. |
| "Why not quantum sensors?" | They're the best magnetometers — and they still need the trust layer. We're sensor-agnostic. |
| "What if the map is wrong/poor?" | PARAKH's observability layer detects low-information regions and degrades honestly; AMISS-style map-fault detection is incorporated. |
| "What's the 36-hour vs pre-kickoff split?" | Provide a dated, complete declaration after the event. Until then, the split and build-window completion are unknown; do not claim the algorithm, evaluation, demo, or submission was produced within a particular window. |
| "Who pays?" | UAV OEM licenses, defense grants (iDEX/ADITI), later avionics integrators. Beachhead math in §3. |

## 8. THE ASK (closing slide of the finals pitch)

> "Give us the Venture Lab's ₹5 lakh and 90 days: we turn a benchmark-winning algorithm into a flying pilot on an Indian UAV, file the provisional on PARAKH, and publish India's first open GPS-spoofing × magnetic-navigation incident dataset. We're not asking to build a hardware company — we're asking to build the trust layer Indian navigation needs."
