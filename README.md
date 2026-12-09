# AYASKANT / PARAKH

### A cautious second opinion when aircraft GPS cannot be trusted

Ayaskant explores using a magnetic anomaly map and aircraft motion to estimate position when satellite signals are missing or misleading. PARAKH compares available navigation sources and can report disagreement or a degraded estimate rather than assert that one source is correct. This is an **experimental research prototype**, not a certified navigation system or a proven replacement for GPS.

**Track:** Navigation Without GPS. **Working challenge:** navigate when satellite signals are jammed or spoofed using public magnetic-field flight data; confirm exact wording and judging rules at kickoff. **Our focus:** a reproducible, integrity-aware research workflow—not a claim to have invented magnetic navigation or outperformed existing systems.

**Live website:** [Ayaskant project overview](https://ranjithrosan17.github.io/ayaskant-kalpa-2026/hub.html) · [test results](https://ranjithrosan17.github.io/ayaskant-kalpa-2026/ayaskant-comparison.html). For publishing and search discovery, see [search indexing guidance](docs/SEARCH_DISCOVERY.md).

**60-second tour:** [guided concept demo](ayaskant-poc-demo/) → [project overview](hub.html) → [evidence and limitations](#evidence-at-a-glance). The browser demo is an illustrative simulation, not the Python estimator or a real flight.

## What exists now / 36-hour build declaration

The causal Python navigator, synthetic tests, recorded-data integration checks, visual demos and documentation in this repository are **pre-kickoff work**. No 36-hour sprint work is claimed here. The team must log what is added during the actual event, including timestamps, contributors, dependencies and AI use; preserve the pre-kickoff baseline. Event dates and submission rules require organiser confirmation. See [disclosure](docs/COMPLIANCE_DISCLOSURE.md).

## Quickstart: reproduce the synthetic benchmark

Python 3.10+ and the checked-in Perth magnetic map are required; Node.js is needed only for the browser simulation tests. Example for macOS/Linux, from the repository root:

```bash
cd kalpa-ayaskant/code
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python run_realtime_benchmark.py --output-dir /tmp/ayaskant-kalpa-benchmark
cat /tmp/ayaskant-kalpa-benchmark/REALTIME_BENCHMARK.md
python -m unittest discover -s tests -q
```

The benchmark writes a Markdown table and JSON to the chosen directory, without downloading flight data. One run took **24 s** in the development sandbox using Python 3.11; setup, runtime and per-update timing vary by machine. Expect endpoint errors approximately 153.2 m vs 227.7 m INS in the 5 nT jamming case and 227.7 m vs 227.7 m in the 20 nT case. See [benchmark](kalpa-ayaskant/code/results/realtime/REALTIME_BENCHMARK.md) for all four cases and conditions. Timing is not an embedded-hardware measurement. On Windows, use `.venv\Scripts\Activate.ps1` and a writable local output directory.

To inspect the project in a browser, from the repository root run `python -m http.server 8000` and open `http://localhost:8000`. The [pilot lab](pilot-console/) contains a synthetic replay; a local API-backed service can be started with `python service.py --host 127.0.0.1 --port 8000 --map Perth_800` from `kalpa-ayaskant/code`. Do not expose it to an untrusted network without reviewing [service notes](kalpa-ayaskant/code/REALTIME.md). For browser checks: `python scripts/check_html.py` and `node ayaskant-poc-demo/test-sim.js` from the root.

## Evidence at a glance

| Experiment | Comparison | What it means |
|---|---|---|
| **Synthetic jamming, 5 nT** | Endpoint **153.2 m** vs INS **227.7 m**; output post-30 s p95 **203.7 m** | One constructed 240 s route; GNSS available for first 30 s; not flight accuracy. |
| **Synthetic jamming, 20 nT** | Endpoint **227.7 m** vs INS **227.7 m**; output p95 **217.8 m** | No endpoint gain in this case; magnetic aiding can fail or worsen tail errors. |
| **Recorded flights, exploratory** | Navigator p95 vs recorded INS: Flight 1007 **165.6 vs 163.5 m**, Flight 2007 **123.4 vs 123.2 m**, Flight 2005 **82.7 vs 81.6 m** | Recorded INS may use GNSS; scoring reference independence unverified. Not GPS-denied validation. |
| **Synthetic magnetic bias** | +100 nT guard latch at **2 s** in three constructed seeds | Threshold chosen after looking at examples; no independent validation or calibrated integrity. |

The synthetic nominal GNSS case uses an unrealistically perfect fix. The browser toy additionally uses simulated true velocity and must not be presented as the flight algorithm. [Recorded-flight methods](kalpa-ayaskant/code/results/flight-integration/MULTI_FLIGHT_EXPLORATORY.md) · [Synthetic fault cases](kalpa-ayaskant/code/results/realtime/ROBUSTNESS_SYNTHETIC.md) · [Claim-to-evidence matrix](docs/RESEARCH_AND_EVIDENCE.md).

**Still unverified:** GNSS-independent INS input and independent reference in real flight, broad map/altitude coverage, aircraft magnetic compensation, calibrated confidence, reliable spoof isolation, autopilot integration, Raspberry Pi performance, regulatory approval and commercial viability. No system here is for operational flight.

## Venture and India-rooted IP hypothesis

The first proposed buyer is an **Indian UAV or aerospace research organisation** that needs an offline, instrumented evaluation of positioning resilience—not an airline buying a certified system. The proposed paid pilot would be a scoped replay and sensor-integration study, subject to permissions and technical feasibility; no partner, price or commercial agreement exists. India-rooted IP is a possible future outcome of locally developed integration, calibration and evaluation know-how, **not an established patent, ownership claim over geomagnetic data, or novelty claim over prior art**. See the [pilot, indicative cost model and 90-day plan](docs/VENTURE_AND_IP.md).

## Repository guide

| Need | Location |
|---|---|
| Causal navigator, synthetic scenario, integrity monitoring | [`kalpa-ayaskant/code/src/`](kalpa-ayaskant/code/src/) |
| Reproducible cases, baselines and recorded-flight evaluator | [`kalpa-ayaskant/code/`](kalpa-ayaskant/code/) · [`results/`](kalpa-ayaskant/code/results/) |
| Methods and claim boundaries | [Research and evidence](docs/RESEARCH_AND_EVIDENCE.md) |
| Pilot economics, IP and delivery gates | [Venture and IP](docs/VENTURE_AND_IP.md) |
| Prior work, AI, datasets and licences | [Compliance disclosure](docs/COMPLIANCE_DISCLOSURE.md) |
| Submission drafts | [`submission/`](submission/) |

Third-party flight files are not committed. The dataset release includes both a public-domain notice and an access agreement; their application to this event, publication and future commercial use requires confirmation with the provider. External code and data retain their own terms; the [project licence](LICENSE) is separate and grants limited review permission. Legacy reports contain known preprocessing errors and must not be cited as validation of the revised GPS-denied estimator. See [dataset terms](kalpa-ayaskant/LICENSE_COMPLIANCE.md) and [validation protocol](kalpa-ayaskant/code/GPS_DENIED_VALIDATION.md).
