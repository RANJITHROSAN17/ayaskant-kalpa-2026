# Recorded-flight integration check: Flight 2005

**Not GPS-denied flight validation.** This exploratory check runs the causal Python navigator on recorded INS positions and magnetic measurements. The INS's dependence on GNSS and the independence of the scoring reference are unverified. Consequently these numbers cannot establish GPS-denied navigation accuracy, spoofing detection, safety or real-world operational performance.

## Source and method

DAF–MIT AIA Open Flight Data for Magnetic Navigation Research, Version 3, `Flt2005_train.h5`, line 2004, 21 December 2021. Original file MD5 `762e902bb3363508d5b947b7f4910eed` matches the Zenodo record. The 10 Hz data are sampled at 1 Hz, yielding 637 points over 636 seconds. We align the recorded INS positions to the first recorded reference position. The navigator receives those recorded INS positions, compensated tail-stinger scalar field `mag_1_c`, diurnal correction, recorded altitude, and a checked-in Eastern_395 magnetic anomaly map. No explicit GNSS observation is supplied after initialization. Reference `lat` and `lon` after the first sample are read for scoring only after navigation completes. However, **the recorded INS may already use GNSS**; withholding an explicit GNSS observation does not remove that dependency. The two position sources may also share errors, so the reference is not established as independent ground truth.

The 395 m map is used at its original reference altitude, without altitude continuation, while recorded altitude ranges from 158 to 572 m. The full-field core correction is evaluated at the current recorded-INS-based estimate. Sensor `mag_1_c` is a compensated tail stinger, not a cabin magnetometer. The measurement model and guard thresholds were not tuned or validated on this flight. One deterministic seed is used.

## Observed comparison to recorded reference

| Metric | Navigator | Recorded INS baseline |
|---|---:|---:|
| Median horizontal discrepancy | 35.3 m | 32.8 m |
| 95th percentile | 82.7 m | 81.6 m |
| Final sample | 85.9 m | 85.9 m |
| Maximum | 139.7 m | 85.9 m |

The navigator output was labeled MAGNETIC at 71 of 637 samples and INS at 566. The navigator's p95 and maximum discrepancy were worse than the baseline on this single segment. This is an integration check, not evidence of a benefit. No spoofing or jamming was injected; the GNSS monitor received no GNSS channel and remained unavailable. The magnetic/INS disagreement threshold and uncertainty measures remain uncalibrated.

## Reproduction

Install `h5py` in addition to `requirements.txt`. Obtain the original data under applicable terms and keep it outside the repository. From `kalpa-ayaskant/code`:

```bash
python evaluate_public_flight_exploratory.py /path/to/Flt2005_train.h5 --output /tmp/flight-2005-summary.json
```

The report stores aggregate metrics and source counts, not recorded tracks. Run proper flight validation only with a documented GNSS-free inertial solution, a genuinely independent evaluation reference, suitable map/altitude handling, and separate held-out flights. Fault-injection tests would be simulations on recorded data and must be labeled accordingly.

## Attribution

DAF–MIT AIA Open Flight Data for Magnetic Navigation Research, Version 3, provided by the United States Air Force pursuant to Cooperative Agreement Number FA8750-19-2-1000 — used 9 December 2026. Gnadt et al. (2023), https://doi.org/10.5281/zenodo.12723700 and Gnadt et al., *Signal Enhancement for Magnetic Navigation Challenge Problem*, https://doi.org/10.48550/arXiv.2007.12158. Source: Sander Geophysics Ltd. flights near Ottawa. The source dataset includes both a public-domain notice and a data-sharing agreement; applicable permission, redistribution, and publication obligations should be confirmed with the provider. Where the agreement applies, the publication link must be sent to the Air Force. Raw flight data are not included here.
