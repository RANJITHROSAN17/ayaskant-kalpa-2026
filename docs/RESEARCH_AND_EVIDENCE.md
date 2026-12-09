# Research and evidence

## Research question and novelty boundary

Can magnetic-map observations, combined with inertial propagation and explicit integrity/degraded-state logic, help an aircraft research prototype when GNSS is unreliable? Magnetic navigation, particle filtering and sensor fusion are established; see [MagNav.jl](https://github.com/MIT-AI-Accelerator/MagNav.jl). The project hypothesis is a transparent, reproducible navigation-and-integrity workflow, not an assertion of a new physical effect, first discovery or superior accuracy.

## Method and estimator boundary

The causal implementation is [`src/realtime.py`](../kalpa-ayaskant/code/src/realtime.py), driven by [`src/scenario.py`](../kalpa-ayaskant/code/src/scenario.py). Given a single initial fix, the estimator receives current INS position/displacement, altitude, a compensated scalar magnetic observation, diurnal correction and optional GNSS. It propagates candidate positions using INS displacement, compares observed field minus modelled core and diurnal fields with map values, then weights particles with a robust likelihood. For residual `r`, scale `sigma` and degrees of freedom `nu`, the unnormalised weight is proportional to `(1 + r²/(nu sigma²))^(-(nu+1)/2)`. Resampling, process noise and coverage/observability checks control the candidate set. These are modelling assumptions, not calibrated posterior guarantees.

Integrity logic assesses GNSS/magnetic consistency when GNSS exists; GNSS is unavailable in the recorded-data replay. The experimental magnetic/INS disagreement guard can withhold magnetic output and latch after repeated disagreements. It was chosen after inspecting synthetic cases: it can reject a good magnetic estimate or fail when both estimates drift together. Heuristic uncertainty is **not a protection level**. Decision logic is advisory and unverified for aircraft use.

The synthetic generator knows the trajectory to create measurements and to score errors; truth is not supplied as a navigator observation. The separate browser concept uses simulated true velocity for particle motion, so it is **not** evidence for the Python algorithm. The offline sequence matcher and older Flight Deck are distinct from the causal navigator. The legacy report used reference-position IGRF and wrong coordinate order: it is archived and cannot validate the revised method.

## Claim-to-evidence matrix

| Claim | Evidence | Boundary / counterexample |
|---|---|---|
| Causal benchmark runs using a map and generated telemetry | [`run_realtime_benchmark.py`](../kalpa-ayaskant/code/run_realtime_benchmark.py), [results](../kalpa-ayaskant/code/results/realtime/REALTIME_BENCHMARK.md) | Synthetic 240 s route; one exact initial fix. Baseline is the same constructed INS; nominal GNSS is perfect. |
| In one 5 nT jamming example, endpoint 153.2 m vs 227.7 m INS | Same report | 20 nT case ends 227.7 m vs 227.7 m; this is not a general improvement or certified accuracy. |
| A guard can flag a constructed +100 nT bias | [Robustness report](../kalpa-ayaskant/code/results/realtime/ROBUSTNESS_SYNTHETIC.md) | 2 s latch in seeds 23–25; tuned after observing cases, additional seeds share route/fault; not an independent flight. Fallback uncertainty covered ~23% in bias examples. |
| Python navigator processes selected recorded flight data | [Three-flight integration report](../kalpa-ayaskant/code/results/flight-integration/MULTI_FLIGHT_EXPLORATORY.md) | Recorded INS may use GNSS; reference independence unverified. Navigator p95 worse than recorded INS in all three selected segments; one seed each. No operational claim. |
| Proposed hardware/integration could enable a pilot | [Venture plan](VENTURE_AND_IP.md) | No actual flight integration, pilot partner, measured bill of materials or certification. |

## Evaluation design and outstanding work

A credible GPS-denied test needs: (1) a documented GNSS-free inertial solution after initialization, (2) reference positions separated from navigation inputs and demonstrably independent, (3) maps compatible with measurement location and altitude, (4) aircraft-specific sensor compensation and timing, and (5) separate development and held-out flights. Compare INS-only vs magnetic-aided with the same initialization; report median, p95, maximum, endpoint, coverage, availability, failure/false alarm rates and uncertainty calibration. Test weak/ambiguous maps, sensor bias/noise, initial-position errors, map edges and altitude mismatch; avoid tuning thresholds on evaluation flights. Simulated spoofing injected into real recordings must be labeled as injection, not an observed RF attack.

Existing robustness ablations are in [`run_robustness_benchmark.py`](../kalpa-ayaskant/code/run_robustness_benchmark.py). Their seeds are not independent routes. The recorded-flight evaluator requires optional `h5py`, explicitly checks source file checksums, holds later reference positions outside the navigator, and writes aggregate results only. Its inputs do not establish GNSS independence. Raw data, hardware and dataset-use permission are external dependencies, not silently mocked.

### Optional synthetic stress-test reproduction

From `kalpa-ayaskant/code` with the same environment as the README:

```bash
python run_robustness_benchmark.py --output /tmp/ayaskant-robustness.json --seeds 23 24 25
```

This runs eight scenarios per seed and can take several minutes; no raw aircraft data or network is needed. The fixed scenarios, thresholds and generated output are described in the [robustness report](../kalpa-ayaskant/code/results/realtime/ROBUSTNESS_SYNTHETIC.md). It is a stress-test matrix, not an independent real-flight ablation study.

## Pre-kickoff diagnostic build

The exploratory flight evaluator now emits overlapping reason counts, magnetic-disagreement latch timing and descriptive discrepancy summaries by output source. On the selected Flight 2007 segment, the disagreement latch first appeared at 45 s; it was present in 667 of 712 samples. Flight 1007 exceeded the magnetic uncertainty advisory threshold in 2,175 of 3,857 samples. These diagnostics do not establish fault attribution or independent GPS-denied performance. See the [detailed report](../kalpa-ayaskant/code/results/flight-integration/MULTI_FLIGHT_EXPLORATORY.md). An additional code audit found that effective sample size is recomputed after uniform-weight resampling, which can mask prior weight concentration. Investigate separately before changing a gate or claiming an improvement.
