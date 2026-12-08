> **Status (8 Dec 2026):** Entries and cited URLs are leads, not independently re-verified facts. Re-open primary sources, confirm dates/definitions, and record access dates before using claims externally. Market projections are third-party estimates, not Ayaskant demand or traction.

# 06 · EVIDENCE BANK — every number, every source

*Rule: no number appears in a submission unless it's here with a link. Add entries the day you use them. Update "verified" status before the finals.*

---

## A. THE THREAT (India + global)

| # | Claim / number | Source | Status |
|---|---|---|---|
| A1 | 2,354 GPS interference incidents reported by airlines over India, Nov 2023 – Dec 2025 | MoS Civil Aviation Murlidhar Mohol, written reply, Lok Sabha (Mar 2026) — [IANS via thehawk.in](https://www.thehawk.in/news/india/airlines-report-623-incidents-of-gps-spoofing-in-delhi-airspace-during-january-february) | ⚠️ cited; reverify quote as "Parliament was informed" |
| A2 | 623 incidents in Delhi airspace Jan–Feb 2026 alone | same | ⚠️ cited; reverify |
| A3 | 465 incidents in border region (Amritsar/Jammu), Nov 2023 – Feb 2025 | [ET / PTI](https://infra.economictimes.indiatimes.com/news/aviation/dgca-asks-pilots-air-traffic-controllers-to-report-gps-spoofing-within-10-min-of-occurrences/125263710) | ⚠️ cited; reverify |
| A4 | DGCA Advisory Circular ANSS AC 01 (23 Nov 2023) addressing GNSS interference; SoP 10 Nov 2025 requiring reporting within 10 minutes | [ET/PTI](https://economictimes.indiatimes.com/industry/transportation/airlines/-aviation/dgca-asks-pilots-air-traffic-controllers-to-report-gps-spoofing-within-10-min-of-occurrences/articleshow/125252835.cms) | ⚠️ cited; reverify |
| A5 | Civil Aviation Minister confirmed incidents at Delhi, Kolkata, Amritsar, Mumbai, Hyderabad, Bengaluru, Chennai (Rajya Sabha, 1 Dec 2025) | [Livemint](https://www.livemint.com/news/india/major-airports-including-delhi-kolkata-bengaluru-hit-by-gps-spoofing-aviation-min-naidu-confirms-in-parliament-11764588963429.html) | ⚠️ cited; reverify |
| A6 | Contingency procedures used for GPS-spoofed flights approaching Runway 10, Delhi | Livemint / Minister statement | ⚠️ cited; reverify |
| A7 | **"RAIM does not protect against GNSS spoofing."** | FAA GPS & GNSS Interference Resource Guide (AFS-400, Dec 2025) — [faa.gov PDF](https://www.faa.gov/about/office_org/headquarters_offices/avs/offices/afx/afs/afs400/afs410/GNSS/GPS_GNSS_Interference_Resource_Guide.pdf) | ⚠️ cited; reverify exact quote — use it |
| A8 | Spoofed GNSS can corrupt the INS ("continue calculating an incorrect position even after leaving the area") and trigger false TAWS warnings | FAA guide (same) | ⚠️ cited; reverify |
| A9 | ICAO identifies GNSS spoofing as intentional RFI; IATA advisories exist | Lok Sabha reply (A1) | ⚠️ cited; reverify |
| A10 | Post-Op Sindoor Army GPS-denied drone trials: 0 of 46 indigenous makers passed; next iDEX cycle prioritizes GPS-alternative navigation; ₹10,000 cr for EW-hardened prototypes | [idrw.org](https://idrw.org/indian-armys-drone-wake-up-call-46-indigenous-makers-fail-gps-denied-trials-post-op-sindoor-exposing-electronic-warfare-gaps/) (defense blog, Oct 2025) | ⚠️ single-source media — use "reported by defense press", never as hard fact |
| A11 | iDEX/ADITI official problem statements require "GNSS denied environment navigation" (ADITI 2.0, 19 statements; #10 Quantum Positioning System) | [idex.gov.in](https://idex.gov.in/challenges-cpt/320) | ⚠️ cited; reverify official |
| A12 | QuBeats won ADITI 2.0 (₹25 cr) to build quantum positioning for the Navy incl. quantum magnetometer for geomagnetic nav | [ThePrint](https://theprint.in/defence/quantum-startup-qubeats-wins-rs-25-crore-govt-grant-to-build-gps-free-navigation-for-indian-navy/2652032/) (Jun 2025) | ⚠️ cited; reverify — also validates "magnetic nav is a national priority" |

## B. THE SCIENCE (benchmark + prior art)

| # | Claim / number | Source | Status |
|---|---|---|---|
| B1 | Q-CTRL flight trials: best final accuracy **22 m = 0.006% of flight distance**; typical 0.14–0.6% at end of ~365 km; 11–46× better than strategic-grade INS; used **public** maps (EMAG2v3/IGRF-13; TMI Australia 2019) | Muradoglu et al., arXiv:2504.08167 (2025) | ⚠️ cited; reverify our benchmark convention |
| B2 | Anomaly variations ~10–100 nT over a few km; platform interference 100–1000× larger | arXiv:2504.08167 | ⚠️ cited; reverify |
| B3 | SandboxAQ AQNav: RNP-2 met 100% of 150+ flight hours, RNP-1 95%, RNP-0.3 64%; best <74 m; used public NAMAM map; standard Beechcraft Baron | [The Quantum Insider](https://thequantuminsider.com/2025/07/16/sandboxaq-and-acubed-achieve-progress-in-magnetic-navigation/), [Geo Week News](https://www.geoweeknews.com/sandboxaq-and-the-promise-of-magnetic-navigation) (2025) | ⚠️ cited; reverify "public maps suffice" |
| B4 | Boeing 2024: first flight test of quantum IMU + AQNav + star tracker on Beechcraft 1900D, 4 h without GPS | [Boeing](https://www.boeing.com/innovation/innovation-quarterly/2025/03/beyond-gps-quantum-navigation-flight-test) | ⚠️ cited; reverify |
| B5 | **AMISS (Stanford, Nov 2026): first integrity framework for MagNav** (solution-separation/ARAIM-style, windowed-in-time); **synthetic data + injected map faults only**; detection ratios ~0.75–0.80; lists "validate on real flights" as open work | Shankar, Sengupta, Clawson, Pullen — arXiv:2611.24893 | ⚠️ cited; reverify THE gap we fill — cite prominently |
| B6 | DAF-MIT AIA open flight dataset: ~40 h, Ottawa, Cessna Grand Caravan (SGL, 2020–21); 5 cesium scalar + 4 fluxgate vector magnetometers (clean tail stinger + 4 noisy in-cabin); INS + GPS ground truth; deliberate disturbances (flaps, pumps, radios, magnetic cargo) | Gnadt et al., Zenodo doi:10.5281/zenodo.4271803 (v3 = 12723700); paper arXiv:2007.12158 | ⚠️ cited; reverify public domain (US Gov) w/ data agreement; cite per their template |
| B7 | MIT MagNav challenge framing: compensation judged by std-dev vs stinger; navigation judged by position MSE | [github.com/MIT-AI-Accelerator/MagNav.jl](https://github.com/MIT-AI-Accelerator/MagNav.jl), arXiv:2207.07033 | ⚠️ cited; reverify |
| B8 | EMAG2v3 global anomaly grid: 2-arc-min (~3.5 km), 4.5 GB CSV, doi:10.7289/V5H70CVX; WMM2025 core field doi:10.25921/aqfd-sd83 (valid to 2029); WMMHR2025 (n≤133 crustal) doi:10.25921/qb1c-vn52 | NOAA NCEI | ⚠️ cited; reverify |
| B9 | MagNav data-requirements state of the field (June 2026): public anomaly datasets fragmented; WMM is "the standard core-field model for navigation" | ["Towards unified Geophysical Data Requirements for MagNav"](https://www.researchgate.net/publication/407061662_Towards_unified_Geophysical_Data_Requirements_for_Magnetic_Navigation_MagNav) | ⚠️ cited; reverify |
| B10 | Airborne Magnetic Trackline Database (NOAA, DOI 10.7289/V5862DPB) + BGS UK aeromagnetic surveys on data.gov.uk | NOAA NCEI / BGS | ⚠️ cited; reverify backup map sources |

## C. THE MARKET (venture)

| # | Claim / number | Source | Status |
|---|---|---|---|
| C1 | Assured-PNT market $1.35B (2025) → $1.74B (2026) → **$4.83B (2030), ~28.9% CAGR** | TBRC via [GII Research](https://www.giiresearch.com/report/tbrc1991098-assured-positioning-navigation-timing-pnt-global.html) | ⚠️ cited; reverify |
| C2 | **India = fastest-growing assured-PNT market at 35.3% CAGR** (NavIC dual-frequency, rail/highway/coastal safety) | [Future Market Insights](https://www.futuremarketinsights.com/reports/assured-pnt-positioning-navigation-and-timing-market) | ⚠️ cited; reverify |
| C3 | GPS anti-jamming systems $5.05B (2025) → $6.63B (2030) | [TBRC via militarypressreleases](https://www.militarypressreleases.com/agp-article/940523326-gps-anti-jamming-market-seen-reaching-6-63b-by-2030) | ⚠️ cited; reverify |
| C4 | GNSS-independent PNT constellations $2.9B (2025) → $5.53B (2030) | [TBRC](https://www.thebusinessresearchcompany.com/report/global-navigation-satellite-system-gnss-independent-positioning-navigation-and-timing-pnt-constellation-global-market-report) | ⚠️ cited; reverify (context: layered PNT is the consensus architecture) |
| C5 | Layered-PNT consensus: "receivers routinely fuse GPS, Galileo, Xona, Iridium STL, terrestrial sources" by 2030 | [New Space Economy](https://newspaceeconomy.ca/2026/03/29/the-pnt-vulnerability-gps-jamming-spoofing-and-the-commercial-market-for-resilient-navigation/) | ⚠️ cited; reverify supports "trust layer" positioning |

## D. INDIA-ROOTED DATA & ECOSYSTEM

| # | Item | Source | Status |
|---|---|---|---|
| D1 | GSI Data Sharing Policy 2019: aeromagnetic 1:50K data (anomaly contours) placed in **public domain** for non-restricted areas (5 nT rounding); ground magnetic via OGC services | [geodataindia.gov.in policy PDF](https://geodataindia.gov.in/assets/Document_Pdf/4.%20Data%20Dissemination%20policy%202019.pdf) | ⚠️ cited; reverify basis for India map layer |
| D2 | NAGMP: National Airborne Geophysical Mapping Programme covering 5.59M sq km at 300–500 m line spacing | [NMET project doc](https://www.nmet.gov.in/upload/project_registration/63cf8cd3c4b6bExtended%20NAGMP%20Surveys%20Blocks%2013-22.pdf) | ⚠️ cited; reverify |
| D3 | CSIR-NGRI airborne geophysics: 180,000 line-km multiparameter; GSI+NGRI merged peninsular aeromagnetic image | [NGRI](https://ngri.res.in/research/instrumentation-airborne-engineering-geophysics.php) | ⚠️ cited; reverify |
| D4 | GSI Bhukosh portal + Survey of India data catalogue (registered access) | [bhukosh.gsi.gov.in](https://bhukosh.gsi.gov.in/Bhukosh/Public), [SoI catalogue](https://surveyofindia.gov.in/UserFiles/files/Data%20Catalogue-GIS2_240301_211510.pdf) | ⬜ verify download flow in prep week 0–1 |
| D5 | India rare-earth context (materials-track backup narrative if asked): 2–3 week defence magnet stockpile; ₹7,280 cr magnet scheme | [ORF](https://www.orfonline.org/expert-speak/india-s-rare-earth-vulnerability-building-a-strategic-defence-reserve), [BBC](https://www.bbc.com/news/articles/c9qe1d8p5xgo) | ⚠️ cited; reverify not primary to Track 1 |

## E. NUMBERS WE WILL PRODUCE (placeholders — fill during prep/build)

**COMPLETE REAL-DATA SUITE (2026-12-07) — 4 segments / 3 flights / 300-3100 m altitude
tiers, `code/results/TEST_REPORT.md`:**

| headline number | value |
|---|---|
| Fingerprint (detail-band r, sensor vs map) | **+0.85 … +0.999** across segments; shift controls collapse |
| Nav vs real INS where INS drifts | **1.2x / 1.4x / 23.4x better** (S1/S4/S2); S2: **255 m vs 5962 m** |
| Hard case (3100 m over 555-m map) | mag-nav **0.320% vs INS 0.449%** of distance |
| Slow-takeover detection (50 m/min) | MAG auditor **fastest (185-292 s)** or **only detector (S2)**; closed-loop GNSS/INS **MISSES on S2+S4** |
| Tolles-Lawson on real data | cabin residual **946→84 nT, 1101→92 nT** (11-12×) |
| Sensor tier (cabin vs boom) | **x1.1 / x1.3 PASS** on calm segments; **x24 FAIL** on maneuvering (interference mimics spatial shift) → pilot spec = boom |
| Honest loss | INS near-perfect day (38 m / 280 km): INS wins 0.014% vs 0.148% |

*(First deep-dive run — Flt2001 3100-m hard case only — retained below for provenance.)*

**FIRST REAL-DATA RESULTS — Flt2001 (13 Dec 2021), Renfrew free-fly segment (35 min,
138 km, 3100 m altitude), SGL Renfrew map continued to flight altitude. Generated by
`code/run_real_evidence.py`; full report `code/results/real_evidence.md`.**

| # | Metric | Target | Actual (measured 2026-12-07) |
|---|---|---|---|
| E0 | Kill-test A: sensor anomaly vs map, detail band 5–25 km | > 0.5 | **+0.848** (raw +0.782); 20-km-shift control collapses to +0.358 |
| E1 | INS-only final error (% of distance, real drift) | baseline | **0.449%** (620 m; grows to 0.9% over the full 2.3-h flight) |
| E2 | MagNav windowed map-matching (% of distance) | ≤ 0.5–1% (public-map tier) | **0.489%** (676 m) — parity with INS on the high-alt hard case; Q-CTRL's public-map hard case ≈1% |
| E3 | Ayaskant error under drift spoof | bounded ~E2 | **676 m** while GPS drifted 1212 m |
| E4 | Static-spoof detection latency | < 60 s | (not yet run on real data — demo synthetic: 0 s) |
| E5 | Drift-spoof 50 m/min: closed-loop INS auditor | — | **MISSED** (contamination trap — matches literature) |
| E5b | Drift-spoof 50 m/min: MAG (PARAKH) auditor | < 15 min | **992 s (16.5 min)**, before attack ends; 100 m/min → 482 s |
| E6 | False alarms (pre-attack, equal FA budget) | < 0.5/h | **0.00/h** on all auditors (thresholds from pre-attack quantiles) |
| E7 | Integrity coverage (time true error < PL) | > 99% | pending (PL estimator is a kickoff task) |
| E8 | Compensation residual | ≪ before | pending (kill-test C on real data) |
| E9 | GPS-only-under-spoof final error | "flies away" | **1212 m** on a 50 m/min takeover |

**Supporting real-data facts**: map axis = map[lon,lat]; ins positions stored in radians;
`mag_1_igrf` is a derived map reference (2.2 nT residual), not a sensor reading — anomaly
must be derived as `mag_1_c − IGRF(ppigrf) − diurnal` (r=0.85 detail band vs map);
correlation surface at 3100 m is nearly flat (score at truth 0.92–0.99 ≈ peak) — position
information at this map tier is genuinely limited, which is the venture's map-tier thesis.

## G. STRESS-TEST SOURCES (from the worth-assessment audit — use in novelty/limitations)

| # | Claim / number | Source | Status |
|---|---|---|---|
| G1 | Multi-source fusion GNSS-spoof detection = active field: 67 publications 2021–2026 (28 with fusion algorithms); fusion sources = INS, vision, comms, odometer, DME, carrier-phase; **mag-nav absent from the mainstream source list** | [MDPI Electronics review (Jul 2026)](https://www.mdpi.com/2079-9292/15/15/3326) | ⚠️ cited; reverify cite for novelty scope |
| G2 | INS-based detectors structurally weak vs slow-ramp spoofing ("positive feedback contamination trap": filter mistakes spoof drift for INS drift); need external drift-free absolute reference | same review + [Frontiers 2024](https://www.frontiersin.org/journals/physics/articles/10.3389/fphy.2024.1425084/full) | ⚠️ cited; reverify our core justification |
| G3 | GNSS/INS/odometer auditor: tactical IMU <50 m only inside an observation window; phone-MEMS RIO comparable only for first ~150 s (drift) | [Sensors/PMC 2018](https://pmc.ncbi.nlm.nih.gov/articles/PMC5981310/) | ⚠️ cited; reverify quantifies INS-auditor time limit |
| G4 | Cheap-sensor signal-domain spoof detection works: carrier-phase + phone-grade INS, 90% detection, Jammertest 2024 | [arXiv:2502.03870](https://arxiv.org/abs/2502.03870) | ⚠️ cited; reverify complementary approach (cite as adjacent) |
| G5 | OSNMA operational since 24 Jul 2025; EUSPA: "does not prevent spoofing or offer protection against jamming"; EU tachographs mandated | [EUSPA](https://www.euspa.europa.eu/newsroom-events/news/celebrating-one-year-galileo-osnma-milestone-trusted-positioning) | ⚠️ cited; reverify the "boring competitor" — defused |
| G6 | Practical attacks defeat OSNMA on commercial receivers (TSR/TSF/CR vs Septentrio; replay ≤1.4 s passes) | [arXiv:2501.09246](https://arxiv.org/html/2501.09246v1) | ⚠️ cited; reverify |
| G7 | Authentication bounds: replay displacement hidden by receiver clock (TCXO ~18 km after 1 min; OCXO ~108 m/h) — meaconing persists for cheap receivers | [clock-bound analysis](https://darkanalytica1.github.io/gnss-auth-bounds/) | ⚠️ analysis blog — cite as "recent analysis", not authority |
| G8 | "Signal authentication is not navigation integrity" — industry demands independent evidence checks between authentications, degraded modes, protection levels, abstention | [GPS World (Aug 2026)](https://www.gpsworld.com/signal-authentication-is-not-navigation-integrity/) | ⚠️ cited; reverify market-validation gold |
| G9 | Drone magnetometry: ~10 nT platform noise at 0.5 m from airframe, <1 nT at 3 m; standard practice = 2–3 m nonmagnetic boom; low-altitude anomalies ~280–700 nT | [MDPI Sensors 2025](https://www.mdpi.com/1424-8220/25/19/6076), [PMC 2021](https://pmc.ncbi.nlm.nih.gov/articles/PMC8433984/), [MDPI 2026](https://www.mdpi.com/2504-446X/10/2/88) | ⚠️ cited; reverify sensor-tier feasibility (F1 mitigation) |
| G10 | Q-CTRL van trial: 50× noise-to-signal ratio still 7× better than INS; internal sensor 13× noisier than stinger yet comparable performance | arXiv:2504.08167 | ⚠️ cited; reverify graceful degradation in noise |

## F. CITATION TEMPLATES (copy exactly into write-up)

> **See `docs/07-sota-comparison.md`** for the three-scoreboard comparison against
> Q-CTRL (0.006–0.67% of distance tiers), INS-based spoof detectors, OSNMA and AMISS —
> including the approved "better than existing" wording for the write-up.

- Dataset: `[DataSet Name] provided by the United States Air Force pursuant to Cooperative Agreement Number FA8750-19-2-1000 – [dates used]` + Gnadt et al. (2023) Zenodo doi:10.5281/zenodo.4271803.
- EMAG2v3: `Meyer, B. et al. (2017/2024). EMAG2v3. NOAA NCEI. doi:10.7289/V5H70CVX`.
- WMM2025: `NOAA NCEI Geomagnetic Modeling Team; British Geological Survey. 2024: World Magnetic Model 2025. doi:10.25921/aqfd-sd83`.
