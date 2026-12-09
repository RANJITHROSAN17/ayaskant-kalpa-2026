# Exploratory synthetic robustness comparison — not flight validation

Run `python run_robustness_benchmark.py --output results/realtime/robustness-synthetic.json --seeds 23 24 25` and `python make_robustness_visualization.py`. The prior data is `robustness-before-guard.json`. Both use one constructed 120-second Perth-map trajectory, 1 Hz synthetic measurements, the same three noise seeds and a declared initial fix. The new 300 m / three-sample guard was chosen **after inspecting these cases**, so these results are exploratory and not independent validation.

| Synthetic condition | Before guard p95 (m) | Current p95 (m) | INS p95 (m) |
|---|---:|---:|---:|
| 5 nT noise; GNSS withheld | 46–115 | 46–115 | 112 |
| 20 nT noise; GNSS withheld | 202–286 | 196–217 | 112 |
| +100 nT magnetic bias from 60 s; GNSS withheld | 561–675 | 112 | 112 |
| Flat map; GNSS withheld | 112 | 112 | 112 |
| Truncated map; GNSS withheld | 112 | 112 | 112 |
| Initial fix 100 m north | 83–133 | 83–133 | 112 |
| Static +500 m GNSS offset | 46–115 | 46–115 | 112 |
| Nominal GNSS (perfect synthetic fix) | 0 | 0 | 112 |

Ranges span three seeds, using the post-60-second 95th percentile per seed; they are not protection limits. For the constructed +100 nT bias, the guard withheld magnetic output immediately on exceeding the limit and latched at 2 s after injection in all three runs. All post-60-second samples were degraded and the current maximum error was approximately 114 m. This does **not** establish performance on other biases, drifts, routes, aircraft or noise distributions. High-noise cases remained worse than INS. In the bias, flat-map and truncated-map cases, heuristic uncertainty covered only about 23% of post-60-second errors. This is a serious unresolved integrity limitation.

The guard compares magnetic position with the INS; it cannot tell which source is wrong and can reject an accurate magnetic estimate when INS drifts. Agreement can also occur when both are wrong. The 300 m threshold and three-sample latch are uncalibrated. INS fallback is not necessarily correct or safe; uncertainty is not a protection level. Reset clears the latch, but is not evidence of sensor recovery. The GNSS spoof test is a constructed position offset, not a live RF test. Nominal GNSS exactly equals synthetic truth.

The JSON records all per-seed results, source counts, maximum and terminal errors, degraded/coverage fractions and guard/GNSS rejection timing. Initial-fix error uses a shifted navigator initialization with the same independently constructed INS baseline. The 20 nT case uses a filter assumed noise of 5 nT. Real aircraft data, map-altitude compatibility, calibration, latency, false-alarm rate and flight certification remain unverified. DME/VOR, visual and terrain aiding are not implemented. Never use for operational navigation.

## Additional noise seeds

`robustness-held-out-noise-seeds.json` uses seeds 26–28, not used to choose the guard. The route, map, bias magnitude and configuration are unchanged, so this is **not an independent flight or scenario validation**. Baseline navigator p95 was 39–72 m; high-noise navigator p95 was 214–270 m versus INS 112 m; in the same +100 nT bias case the guard latched after 2 s and the navigator p95 was 112 m. Coverage of heuristic uncertainty, including the poor INS-only cases, remains uncalibrated.
