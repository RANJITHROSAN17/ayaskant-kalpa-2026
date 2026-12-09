<div align="center">

# AYASKANT
### Navigation that keeps its bearings when the sky lies.

**A magnetic-aided navigation research prototype · Kalpa 2026 Deep Tech Hackathon · Track 1**

[Open the guided interactive PoC](https://ranjithrosan17.github.io/ayaskant-kalpa-2026/ayaskant-poc-demo/) · [Browse all experiences](https://ranjithrosan17.github.io/ayaskant-kalpa-2026/hub.html) · [Flight Deck](https://ranjithrosan17.github.io/ayaskant-kalpa-2026/ayaskant-flightdeck/) · [Comparison](https://ranjithrosan17.github.io/ayaskant-kalpa-2026/ayaskant-comparison.html) · [Dashboard](https://ranjithrosan17.github.io/ayaskant-kalpa-2026/kalpa-ayaskant/dashboard.html)

*Start with the project overview for the problem, approach, evidence and limitations. The Pages root redirects there; explore the synthetic navigation lab or concept walkthrough next (GitHub source links show code, not the interactive site).*

*Ayaskant* (आयस्कान्त, “lodestone”) pairs magnetic-anomaly navigation with GNSS/INS.
Its integrity layer, **PARAKH** (परख, “to examine”), asks not just “do these sensors disagree?” but “which source should we trust—and when should we abstain?”

</div>

---

## The idea in one picture

```text
 GNSS ──────────────┐
                     ├── PARAKH: compare · detect · isolate · report confidence ──► trusted navigation output
 INS ───────────────┤
                     │
 Magnetometer ─► magnetic-map matching ──────────────────────────────────────────┘
```

GNSS can be jammed or spoofed; inertial navigation drifts; magnetic-map matching depends on the quality and distinctiveness of the map and sensor installation. Ayaskant explores a **second navigation reference plus an integrity referee**—not a claim that any one sensor is infallible or that this research prototype is ready to fly.

## Why this project is different

- **A second answer, not another GNSS alarm.** Magnetic map matching supplies an independent position estimate to compare against the GNSS/INS solution.
- **Two-way fault reasoning.** A disagreement is evidence, not proof that GPS is at fault. PARAKH considers map-side faults too and can return **UNKNOWN** rather than confidently blaming the wrong source.
- **Evidence and explanation travel together.** The repository includes a reproducible Python benchmark, a real-track replay, a separate synthetic concept demo, and provenance/compliance notes. The demo is designed to make the system legible—not to substitute for measured results.
- **Limitations are part of the result.** Hold-outs, imperfect fault isolation, map observability, and sensor-tier effects are surfaced instead of hidden behind a single headline score.

## Results snapshot

**Status correction (8 Dec 2026): the numbers below are an archived baseline, not proof of GPS-denied end-to-end navigation.** The earlier runner used recorded reference coordinates for per-sample IGRF core-field correction and passed latitude/longitude to `ppigrf` in the wrong order. The estimator has now been changed to iterate IGRF at its INS/MagNav estimated positions using the documented API order, but the real-flight report has not yet been regenerated with those fixes. Raw flights are not included in this checkout, so the revised method has no verified benchmark numbers yet. See [GPS-denied evaluation protocol](kalpa-ayaskant/code/GPS_DENIED_VALIDATION.md).

The archived report evaluates six USAF/MIT AIA flight segments against INS. S1–S4 were development-influenced; S5 is a held-out segment and S6 an unseen held-out flight. Its main position metric is horizontal error as a percentage of distance travelled. **Do not quote these archived values as results of the revised GPS-denied pipeline.**

| Segment | Evaluation | INS error | Magnetic-aided error | Reported comparison |
|---|---|---:|---:|---:|
| S1 | Development-influenced · 557 m | 1.198% | **0.086%** | 13.9× lower error |
| S2 | Development-influenced · 300 m | 3.543% | **0.086%** | 41.4× lower error |
| S3 | Development-influenced · 799 m | **0.014%** | 0.018% | INS was better |
| S4 | Development-influenced hard case · 3,101 m | 0.449% | **0.342%** | 1.3× lower error |
| S5 | Held-out segment · 402 m | 0.118% | **0.023%** | 5.1× lower error |
| S6 | Held-out flight · 401 m | 0.009% | **0.007%** | 1.4× lower error |

These are **research benchmark results, not operational performance guarantees**. The report’s attack matrix uses software fault-injection scenarios, not live RF spoofing. Across 36 attack cases, it records 23 correct classifications, 8 safe abstentions, 3 wrong confident classifications, and 2 not evaluated. In particular, fault isolation remains a known weakness; a fast alarm is not the same as a correct diagnosis. Read the complete [benchmark report](kalpa-ayaskant/code/results/TEST_REPORT.md) and [provenance map](kalpa-ayaskant/PROVENANCE.md) before quoting results.

A separate [causal real-time synthetic benchmark](kalpa-ayaskant/code/results/realtime/REALTIME_BENCHMARK.md) now exercises the live navigator without future samples or post-initial GPS input to the magnetic estimator. It includes jamming, higher noise, and persistent static-spoof rejection. These are constructed software tests—not measured aircraft performance—and its uncertainty values are uncalibrated heuristics.

## Try it

### Live pilot navigation lab

A causal Python navigator, authenticated JSON/SSE service, synthetic live replay, and pilot-facing console are now included. This is the path intended for future telemetry adapters; it is separate from the browser concept simulator.

```bash
cd kalpa-ayaskant/code
python -m pip install -r requirements.txt
python service.py --host 0.0.0.0 --port 8000 --map Perth_800
```

Open `http://localhost:8000`. See the [pilot console guide](pilot-console/README.md) and [real-time implementation/API notes](kalpa-ayaskant/code/REALTIME.md). It remains **experimental advisory software, not operational or certified navigation**.

### Browser experiences

**The Pages root opens the [Ayaskant project overview](https://ranjithrosan17.github.io/ayaskant-kalpa-2026/hub.html).** It explains the problem, approach, synthetic evidence and limits, and guides visitors to the experiences below. Links to `github.com/.../blob/.../*.html` show the source code; use the Pages links to run the interface.

| Experience | Live page | What it shows | Evidence status |
|---|---|---|---|
| Pilot Navigation Lab | [Open the lab](https://ranjithrosan17.github.io/ayaskant-kalpa-2026/pilot-console/) | Hosted replay, source and integrity displays, and synthetic validation explorer | Hosted data are **synthetic**; not certified navigation |
| Ayaskant concept walkthrough | [Open guided PoC](https://ranjithrosan17.github.io/ayaskant-kalpa-2026/ayaskant-poc-demo/) | Start with a guided explanation, explore simulated GPS takeover/jamming/map faults, then inspect the Python estimator replay over a checked-in magnetic map | Browser scenarios and replay track are **synthetic**; the map raster is real project data, not real-flight evidence |
| Flight Deck | [Open replay](https://ranjithrosan17.github.io/ayaskant-kalpa-2026/ayaskant-flightdeck/) | Archived benchmark flight tracks and timelines, with a 2D/3D replay | Legacy visualization; not a rerun of the revised GPS-denied estimator |
| Benchmark comparison | [Open comparison](https://ranjithrosan17.github.io/ayaskant-kalpa-2026/ayaskant-comparison.html) | Historical project and published-result context | Archived claims; not current GPS-denied evidence |
| War-room dashboard | [Open dashboard](https://ranjithrosan17.github.io/ayaskant-kalpa-2026/kalpa-ayaskant/dashboard.html) | Project overview and hackathon planning materials | Planning/dashboard view |

For local use, serve the repository with a local HTTP server (for example, `python -m http.server 8000` from the repository root) and open the corresponding page in a browser. Online geographic tiles require internet; relative links from GitHub's source viewer do not render the site.

### Reproduce the benchmark

Requires Python 3.10 or newer. The raw flight files are not included; the downloader fetches them from the source and converts them locally. Please review the dataset terms in [`LICENSE_COMPLIANCE.md`](kalpa-ayaskant/LICENSE_COMPLIANCE.md) before downloading or reusing data.

```bash
cd kalpa-ayaskant/code
python -m venv .venv
# macOS / Linux
source .venv/bin/activate
# Windows PowerShell: .venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python get_data.py
python run_full_test_suite.py
```

The benchmark writes `results/TEST_REPORT.md`, `results/RESULTS.json`, and figures. It may take several minutes and downloads roughly 280 MB. To run the synthetic demo’s behavioral checks instead:

```bash
cd ../..  # return to the repository root
python scripts/check_html.py
(cd ayaskant-poc-demo && node test-sim.js)
```

## How to read this repository

```text
.
├── .github/                         CI plus issue/PR templates
├── README.md                        overview, demos, evidence status, setup
├── index.html / hub.html            Pages entry point and frontend directory
├── ayaskant-poc-demo/               synthetic interactive concept demo + tests
├── ayaskant-flightdeck/              archived benchmark replay visualization
├── pilot-console/                   live experimental advisory UI (served by Python)
├── ayaskant-comparison.html          archived, unranked historical comparisons
├── make_release.py                   safe convenience bundle builder
├── scripts/check_html.py             HTML/local-link/accessibility smoke checks
├── CONTRIBUTING.md / SECURITY.md     contribution and responsible-use guidance
└── kalpa-ayaskant/
    ├── dashboard.html                planning dashboard (draft dates/rubric)
    ├── code/
    │   ├── run_full_test_suite.py    experimental GPS-denied benchmark runner
    │   ├── service.py                authenticated live telemetry API + SSE + demo
    │   ├── run_realtime_benchmark.py causal synthetic real-time benchmark
    │   ├── run_route_analysis.py     pre-flight magnetic availability analysis
    │   ├── REALTIME.md               real-time architecture, API, and limits
    │   ├── GPS_DENIED_VALIDATION.md  evaluation protocol, assumptions, and status
    │   ├── results/                  archived and synthetic reports, clearly separated
    │   ├── src/                      offline + real-time navigation and integrity code
    │   └── tests/                    offline, real-time, route, and service tests
    ├── docs/                         technical design, strategy, evidence, submissions
    ├── LICENSE_COMPLIANCE.md         dataset rights and redistribution policy
    └── PROVENANCE.md                 artifact-to-code map and trust checklist
```

## Research boundaries & responsible interpretation

- **Not certified and not for operational navigation.** This is a hackathon research prototype, not an avionics system, safety case, or flight-ready GPS replacement. The new live service is an experimental advisory path, not an exception to this boundary.
- **Fault injection is not RF testing.** Attack experiments alter data in software; they do not transmit or validate real-world GNSS interference.
- **A demo is not evidence.** The concept demo is synthetic. The checked-in benchmark report is an archived run with reference-position IGRF preprocessing; do not cite it as GPS-denied end-to-end evidence. The revised estimator assumes one known initial fix, then uses INS/MagNav estimates; fresh held-out results and convergence checks are pending.
- **Data rights are separate from code rights.** Raw DAF-MIT flight data is not redistributed. Users fetch it from the source and are responsible for its access terms; maps and other third-party materials retain their own licenses.
- **Reproducibility matters.** Fixed seeds and a machine-readable results file support reruns, but results depend on the frozen code, data, maps, and stated evaluation protocol.

## Protecting the project

This repository is public so judges and reviewers can inspect the work. **Public visibility does not grant permission to copy, rebrand, republish, or host a competing copy of the project.** Project-authored source, documentation, and page designs are reserved under [`LICENSE`](LICENSE); third-party datasets and dependencies are excluded and remain subject to their own terms.

A repository license is a legal notice, **not technical copy protection**. Because the browser experiences are static files and the source is publicly readable, no README, watermark, or JavaScript check can make them impossible to copy or redeploy. Preventing practical copying requires keeping deployable source private (or serving it from infrastructure you control) and sharing only an authorized demo. Please preserve the Ayaskant/PARAKH identity and attribution when discussing this project.

For review and collaboration, see [`CONTRIBUTING.md`](CONTRIBUTING.md) and [`SECURITY.md`](SECURITY.md). To make a convenience ZIP of Git-tracked project files, run `python make_release.py`; it writes under the ignored `dist/` directory and excludes raw flight recordings. **Review third-party terms before redistributing any bundle**—packaging does not grant additional rights.

## Citation & provenance

For benchmark context, cite the dataset as specified by its maintainers:

> [DataSet Name] provided by the United States Air Force pursuant to Cooperative Agreement Number FA8750-19-2-1000.

See [`PROVENANCE.md`](kalpa-ayaskant/PROVENANCE.md) for which code produces each artifact, and [`LICENSE_COMPLIANCE.md`](kalpa-ayaskant/LICENSE_COMPLIANCE.md) for dataset use and redistribution notes.

---

<div align="center">

**AYASKANT · PARAKH**<br>
*Navigation that tells the truth—even when it has to say “I don’t know.”*

© 2026 Ayaskant project authors · All rights reserved. See [LICENSE](LICENSE).

</div>
