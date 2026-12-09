# Causal real-time synthetic benchmark

**Not flight validation.** Observations are generated from `Perth_800`; truth is used only by the scenario generator and scorer.
The navigator receives one initial fix and then current/past INS, magnetic, altitude and optional GNSS samples.

| Case | INS end (m) | Output end (m) | Reduction | Output CEP95 (m) | Mean update (ms) | Sources |
|---|---:|---:|---:|---:|---:|---|
| nominal_5nt | 227.7 | 0.0 | 100.0% | 0.0 | 12.5 | GNSS:240 |
| jamming_5nt | 227.7 | 153.2 | 32.7% | 203.7 | 12.3 | GNSS:30, MAGNETIC:174, INS:36 |
| jamming_20nt | 227.7 | 227.7 | 0.0% | 217.8 | 12.6 | GNSS:30, MAGNETIC:103, INS:107 |
| static_spoof_5nt | 227.7 | 153.2 | 32.7% | 203.7 | 12.5 | GNSS:30, MAGNETIC:174, INS:36 |

Uncertainty values and their empirical coverage are uncalibrated engineering heuristics. A lower endpoint error does not establish operational integrity or general aircraft performance.

Reproduce with `python run_realtime_benchmark.py` from `kalpa-ayaskant/code`.
