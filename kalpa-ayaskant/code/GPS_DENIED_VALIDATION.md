# GPS-denied evaluation: protocol and current status

## Why this note exists

An audit of the earlier benchmark found two issues: `run_full_test_suite.py` removed the IGRF core field using the recorded reference latitude/longitude at every sample, and called the `ppigrf` API with latitude/longitude in the wrong order (its API is longitude, latitude, altitude, date). Those results do **not** establish end-to-end GPS-denied navigation and need to be treated as archived.

The estimator path has now been changed to estimate IGRF at the INS/MagNav position instead. The benchmark report and figures currently checked into `results/` are still from the older pipeline; **they must not be cited as results of the revised GPS-denied method until regenerated.** Raw flight files are intentionally not stored in this repository, so the new real-data metrics remain unverified in this checkout.

## Revised protocol

The revised estimator in `run_full_test_suite.py` uses:

- one explicitly declared initial position fix to align the INS track;
- the INS-derived position/velocity track after initialization;
- the measured, compensated magnetic field, diurnal correction, altitude, IGRF model, and magnetic anomaly map;
- iterative IGRF correction: start with IGRF evaluated at the INS estimate, run map matching, then evaluate IGRF at the MagNav estimate and repeat (up to three passes).

The estimator API does not accept the reference trajectory. The reference `lat/lon` is retained outside the estimator for error scoring, map-correlation/negative-control diagnostics, figure annotations, and to synthesize known GNSS fault injections. Fault-isolation observability and simulated map-fault placement use the estimated MagNav track, not the reference path.

**Initialization assumption:** this is GPS-denied *after an initial fix*, not a cold start with no position knowledge at all. A fully independent cold-start claim would require a separate initialization method and test.

## Convergence gate

For each segment the runner records the maximum displacement between the IGRF-evaluation track and the updated MagNav track. A segment counts as a converged GPS-denied result only if the final update is at most 25 m. Non-converged segments must be labeled and excluded from any successful-performance headline. This is an experimental fixed-point iteration, not a proven real-time estimator.

## Re-run and review

```bash
cd kalpa-ayaskant/code
python get_data.py
python run_full_test_suite.py
```

Review `results/TEST_REPORT.md` and `results/RESULTS.json` after the run. Check every segment's convergence gate, compare all hold-outs, and verify the values are reproducible from the same code and data. This is offline evaluation with software fault injection; it is not an RF test, an operational flight test, or a certification result.

## Open engineering work

1. Obtain and rerun the licensed dataset using the revised pipeline; compare with the archived baseline.
2. Add automated tests that prove per-sample reference coordinates cannot enter core-field removal, map matching, or observability.
3. Evaluate convergence, sensitivity to initial-fix error, INS drift, sensor noise, map faults, and magnetically weak regions.
4. Add real-time/causal tests. The current global Viterbi matcher uses full segment windows and is an offline estimator, not a streaming implementation.
5. Only after these tests pass, update public result tables and make GPS-denied performance claims.
