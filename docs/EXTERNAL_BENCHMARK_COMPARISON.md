# Ayaskant compared with existing airborne magnetic navigation work

**Assessment date: 9 December 2026.** This is a literature and evidence comparison, not a matched head-to-head benchmark. External results below are the respective authors' reported results, not independently reproduced by this project. Differences in flights, sensors, maps, initial conditions, INS aiding, reference quality, evaluation windows and error statistics prevent a performance ranking or a calculated advantage between projects.

## What our own test actually shows

Our causal Python navigator has been replayed on three selected DAF–MIT AIA **training** flight segments, using compensated tail-stinger magnetometer data and recorded INS, one initial recorded fix, and no explicit subsequent GNSS input. The INS may itself be GNSS-aided and the recorded scoring reference may not be independent. These are integration checks, **not proof of GPS-denied performance**. See the [full protocol and all metrics](../kalpa-ayaskant/code/results/flight-integration/MULTI_FLIGHT_EXPLORATORY.md).

| Recorded segment | Navigator median / p95 / final / max (m) | Recorded INS median / p95 / final / max (m) | Magnetic / INS output samples |
|---|---|---|---|
| 1007.02 (3,857 samples) | 79.0 / 165.6 / 67.0 / 289.9 | 104.5 / 163.5 / 38.3 / 166.2 | 1,670 / 2,187 |
| 2005.01 on Flight 2007 (712 samples) | 53.6 / 123.4 / 131.6 / 272.6 | 53.5 / 123.2 / 131.6 / 131.6 | 1 / 711 |
| 2004 on Flight 2005 (637 samples) | 35.3 / 82.7 / 85.9 / 139.7 | 32.8 / 81.6 / 85.9 / 85.9 | 71 / 566 |

All three p95 values and maxima are higher than their own recorded-INS comparison. Flight 1007's median is lower, but its final and maximum are worse. A lower median in one selected segment is not overall superiority. These windows and sources are not randomized, the recorded INS is not an unaided baseline, and no GNSS attack was tested on them.

## Published benchmarks in context

| Existing work | What the authors report | Why it cannot rank our result |
|---|---|---|
| [Q-CTRL, 2025 preprint, Table I](https://arxiv.org/html/2504.08167v1) | Real Cessna flight trials. Best listed endpoint: **22 m over 365 km**, onboard sensor with 3D velocity aiding vs **319 m INS**. Another listed flight: **515 m over 365 km** with onboard sensor and airspeed aiding vs **19,313 m INS**. GNSS used as reference; authors say it was not fed to the navigation INS. | Their best endpoint is selected, not a p95 or typical result. Sensor stack, velocity aiding, maps, route, duration and GPS independence differ; our recorded INS may use GNSS. This is stronger published flight evidence, not an equal-condition contest. |
| [Blakely, Nielsen & Duff, ION GNSS+ 2025](https://scholar.afit.edu/cgi/viewcontent.cgi?article=3947&context=facpub) | Four 200–400 km flight legs with an EKF. With a modern survey map, median **DRMS across legs 156 m (HG9900)** or **355 m (HG1700)**; poorer marine maps worsened results substantially. GPS initializes until entry into mapped region. | DRMS is a root-mean-square distance measure, not median instantaneous error, p95, or endpoint. Platform, maps, initialization and sensors differ. No direct ranking with our table. |
| [Lemonwala & Kandel, 2026 preprint](https://arxiv.org/html/2611.28416v1) | Uses DAF–MIT flight 1007 line 1007.02 and 2016 with a particle filter and **simulated Ramsey quantum-sensor model**. It reports 10-minute windows, multiple seeds, sensor models and controls; the paper's research question is sensor adaptation. | Same flight line is useful for future replication, but our whole-line statistics, initialization and sensor model differ. They model a quantum sensor; we use the compensated measured signal. No equivalent paired run has been performed. |
| [MIT/DAF MagNav.jl](https://github.com/MIT-AI-Accelerator/MagNav.jl) | Open-source airborne MagNav research toolkit with data access, magnetic compensation, maps, simulation and navigation tools. | We have not run its navigator against ours on identical samples and settings. Feature breadth does not imply an accuracy number. |

The Q-CTRL numbers are from a company-authored preprint and should not be generalized to every operational condition; the cited real flights provide a substantially more mature test setup than our current recorded replays. Neither publication demonstrates certified operational performance for Ayaskant.

## Synthetic stress tests and integrity

On our own 240-second synthetic case, 5 nT jamming ended at **153.2 m vs 227.7 m INS**; at 20 nT both ended at **227.7 m**. GNSS was available for the first 30 seconds. These are simulated endpoint errors, not real flights or comparative industry benchmarks. [Source and full conditions](../kalpa-ayaskant/code/results/realtime/REALTIME_BENCHMARK.md).

On a separate rotated synthetic route, a 500 m static GNSS offset remained in the output for **6–9 seconds in four of five held-out random-seed runs** before rejection. The seed holdout shares the same simulator, map and route family. In a high-noise development case, one experimental ESS gate worsened p95 from 111.7 m to 230.8 m; another experimental guard recovered that case but is not independently validated. [ESS comparison](../kalpa-ayaskant/code/results/ess-gate-evaluation/README.md). These stress tests are useful engineering diagnostics, not a measured real-world detection rate.

## Assessment

- **What we have:** a causal research navigator, visible source/fallback decisions, reproducible synthetic cases, recorded-data integration checks, and transparent error reporting.
- **Where we are behind established work:** no demonstrated independently referenced GNSS-denied flight performance, no verified aircraft sensor integration or in-flight compensation, no independent multicondition comparison to MagNav.jl or another navigator, and no calibrated integrity or certification. The cited papers report substantially more mature flight experiments or toolchains.
- **What the present evidence supports:** an early research prototype, not a claim that Ayaskant outperforms published systems or that it is flight ready.

## Conditions for a fair comparison

Run Ayaskant, a clearly version-pinned external implementation, and the same INS-only baseline on identical **independently referenced, held-out** aircraft segments. Specify sensor channels and compensation, map provenance/altitude, GNSS-aiding status, initial fixes, windows, seeds, runtime environment and algorithm versions before evaluating. Report whole-track and terminal errors with consistent definitions (median, p95, maximum and DRMS), availability, integrity failures and false-alarm rates, including failures and uncertainty intervals. Separate tuning from test flights and publish scripts, aggregate outputs and provenance subject to data rights. Same-line replay with potentially GNSS-aided INS is useful for integration but does not meet the independent GPS-denied requirement. Public dataset terms include conflicting notices, so confirm applicable use and disclosure obligations before publishing derived outputs.
