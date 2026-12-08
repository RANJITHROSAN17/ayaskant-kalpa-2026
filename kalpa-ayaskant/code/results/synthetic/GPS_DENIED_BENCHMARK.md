# Synthetic GPS-denied benchmark (not flight validation)

Reproduce with `python run_synthetic_gps_denied_benchmark.py` from `kalpa-ayaskant/code`.
One 240-second synthetic route on Perth_800; one exact initial fix; no subsequent GPS is passed to the estimator.
The truth track is used only in this harness to synthesize observations and score outputs.
The six drift/noise cases use Perth_800 as both measurement source and estimator map, ideal IGRF, and seeded Gaussian noise.
INS-only is the no-magnetic-aiding baseline. Percent reduction is the terminal error reduction relative to that baseline.

| Case | Noise sigma (nT) | INS end (m) | Output end (m) | CEP95 INS / output (m) | Terminal reduction | Mode |
|---|---:|---:|---:|---:|---:|---|
| low_drift_clean | 0 | 106.9 | 88.6 | 101.5 / 78.6 | 17.1% | magnetic aided |
| moderate_drift_clean | 0 | 225.5 | 106.6 | 214.2 / 107.7 | 52.7% | magnetic aided |
| higher_drift_clean | 0 | 406.3 | 406.3 | 386.0 / 386.0 | 0.0% | INS fallback |
| moderate_drift_5nT | 5 | 225.5 | 201.4 | 214.2 / 170.7 | 10.7% | magnetic aided |
| moderate_drift_20nT | 20 | 225.5 | 225.5 | 214.2 / 214.2 | 0.0% | INS fallback |
| fast_drift_10nT | 10 | 534.4 | 147.0 | 507.7 / 250.5 | 72.5% | magnetic aided |

## Same-map sweep across packaged maps
Each trial uses the same synthetic route shape, 0.8/-0.5 m/s INS drift, and 10 nT noise; the listed map supplies both the synthetic measurement and estimator map.
| Map | INS end (m) | Output end (m) | CEP95 INS / output (m) | Terminal reduction | Mode |
|---|---:|---:|---:|---:|---|
| Eastern_395 | 225.5 | 225.5 | 214.2 / 214.2 | 0.0% | INS fallback |
| Eastern_drape | 225.5 | 110.4 | 214.2 / 107.9 | 51.0% | magnetic aided |
| Perth_800 | 225.5 | 49.6 | 214.2 / 103.8 | 78.0% | magnetic aided |
| Renfrew_555 | 225.5 | 123.2 | 214.2 / 112.3 | 45.4% | magnetic aided |
| Renfrew_drape | 225.5 | 36.8 | 214.2 / 55.8 | 83.7% | magnetic aided |

## Wrong-map stress (simulated)
The measurement field is generated from the truth map but navigation uses the paired wrong map, continued to the simulated flight altitude.
| Truth map → nav map | INS end (m) | Output end (m) | CEP95 INS / output (m) | Terminal reduction | Mode |
|---|---:|---:|---:|---:|---|
| Eastern_395 → Eastern_drape | 225.5 | 107.9 | 214.2 / 198.6 | 52.2% | magnetic aided |
| Eastern_drape → Eastern_395 | 225.5 | 225.5 | 214.2 / 214.2 | 0.0% | INS fallback |
| Renfrew_555 → Renfrew_drape | 225.5 | 71.3 | 214.2 / 106.6 | 68.4% | magnetic aided |
| Renfrew_drape → Renfrew_555 | 225.5 | 173.8 | 214.2 / 165.5 | 22.9% | magnetic aided |

Synthetic-only: this limited benchmark is not measured aircraft performance or a prediction of real-flight accuracy. The heuristic gate rejected one wrong-map case here, but it is not a certified protection level and cannot detect every shared wrong-map hypothesis.
