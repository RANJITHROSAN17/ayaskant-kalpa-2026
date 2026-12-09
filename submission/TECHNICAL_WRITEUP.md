# Ayaskant / PARAKH — technical write-up draft

**Draft for team review.** Working track: Navigation Without GPS. Official challenge wording and event submission rules remain to be confirmed. This describes pre-kickoff research; no 36-hour work is claimed.

## Problem and approach

Satellite navigation can be unavailable or misleading. Inertial navigation can continue without satellite observations but accumulates error. Ayaskant investigates a complementary reference: compare an aircraft's measured magnetic field sequence with a map of magnetic anomalies while propagating candidate locations with inertial motion. PARAKH is an experimental integrity layer that reports inconsistency or degraded operation rather than treating disagreement as proof of which source failed. Magnetic navigation and particle filtering are established research; our proposed contribution is an accessible, reproducible workflow combining causal estimation, fault diagnostics and explicit limitations, not an invention of magnetic navigation.

## What exists

The repository contains a causal Python particle navigator, synthetic flight and fault generators, an integrity monitor, a replay interface and evaluation tools. The estimator begins with a declared position and uses current and past INS and magnetic inputs; optional GNSS is handled separately. Uncertainty and disagreement thresholds are engineering heuristics, not certified protection levels. The separate browser demonstration is an idealised illustration, not the Python estimator.

## Evidence and limitations

In one 240-second synthetic jamming example with 5 nT magnetic noise, endpoint error was 153.2 m versus 227.7 m for the same simulated INS baseline. With 20 nT noise, both ended at 227.7 m; the aided estimate is not consistently better. A synthetic +100 nT bias latched the disagreement guard after 2 seconds in three seeds, but the threshold was selected after inspecting examples and has not been independently validated. Synthetic observations are generated from a checked-in magnetic map, not measured flight telemetry.

We also ran exploratory integration checks on three selected DAF–MIT AIA recorded-flight segments. The navigator's 95th-percentile discrepancy against recorded position was 165.6 m versus 163.5 m for recorded INS in one segment; 123.4 m versus 123.2 m in another; and 82.7 m versus 81.6 m in the third. The recorded INS may already use GNSS and the reference may not be independent, so these are not GPS-denied validation or proof of field readiness. No jamming or spoofing was injected into these replays. The magnetic source is a compensated tail-stinger sensor, not a cabin installation. Results are from one seed per selected segment; tail errors can worsen.

## Next step and venture hypothesis

The first proposed customer is an Indian UAV or aerospace research team seeking an instrumented, non-operational positioning-resilience study. A credible pilot requires permissioned flight data, a demonstrably GNSS-free inertial input after initialization, independent reference positions, aircraft calibration and map/altitude compatibility. We would compare predeclared held-out flights against INS alone and report p95, maximum, availability and false alarms. Hardware integration, flight approval, customer demand and unit costs remain unverified. India-rooted defensibility could arise from locally developed integration and evaluation know-how, subject to prior-art and ownership review.

## Disclosure

The current prototype and this draft are pre-kickoff. Public datasets, open-source dependencies and AI assistance are disclosed in the repository. Dataset access, publication and potential commercial terms require provider clarification. No certified or operational use is claimed.

Evidence and reproduction: [README](../README.md), [methods](../docs/RESEARCH_AND_EVIDENCE.md), [flight checks](../kalpa-ayaskant/code/results/flight-integration/MULTI_FLIGHT_EXPLORATORY.md), [synthetic benchmark](../kalpa-ayaskant/code/results/realtime/REALTIME_BENCHMARK.md).
