# Three recorded-flight integration checks

**Not GPS-denied flight validation.** Each replay uses recorded INS positions which may be GNSS-aided; the scoring reference may share information with the INS. No explicit GNSS observations are supplied to the navigator after its initial reference fix, but that does not remove possible GNSS dependence from INS. These are comparisons to recorded position, not independently established ground truth. No fault detection or flight safety performance is established.

## Protocol and results

The first point of each selected line is used as the initial fix and to align recorded INS; subsequent reference positions are read for scoring only after navigation completes. The compensated stinger field `mag_1_c`, recorded INS and altitude, and diurnal field are downsampled from 10 Hz to 1 Hz by selecting every tenth sample. The causal navigator uses one seed and the maps below without altitude continuation; no GNSS signal is injected or withheld from the recorded INS. The first two new segment/map pairs were fixed before their replays were run. The earlier Flight 2005 check is included for context. These were training files, not independent held-out evaluation flights.

| Source file / line | Map / reference altitude | Samples (seconds) | Flight altitude range m | Navigator median / p95 / final / max m | Recorded INS median / p95 / final / max m | Magnetic / INS output samples |
|---|---|---:|---:|---|---|---|
| Flight 1007 / 1007.02 | Perth_800 / 800 m | 3857 (3856 s) | 777–823 | 79.0 / 165.6 / 67.0 / 289.9 | 104.5 / 163.5 / 38.3 / 166.2 | 1670 / 2187 |
| Flight 2007 / 2005.01 | Eastern_drape / ~312 m | 712 (711 s) | 284–321 | 53.6 / 123.4 / 131.6 / 272.6 | 53.5 / 123.2 / 131.6 / 131.6 | 1 / 711 |
| Flight 2005 / 2004 | Eastern_395 / 395 m | 637 (636 s) | 158–572 | 35.3 / 82.7 / 85.9 / 139.7 | 32.8 / 81.6 / 85.9 / 85.9 | 71 / 566 |

All three navigator p95 values were slightly worse than the recorded-INS baseline; maximum discrepancies were substantially worse. Flight 1007's lower median does not establish an overall benefit, and Flight 2007 yielded magnetic output for just one sample. Different routes, duration and maps make cross-flight comparisons descriptive, not controlled experiments. Magnetic quality thresholds and uncertainty are uncalibrated, and compensated stinger results do not characterize a cabin installation. Flights and maps may not be independent. No jamming or spoofing was injected and the GNSS monitor was unavailable.


## Why was magnetic output withheld?

The evaluator now reports advisory-reason sample counts, first guard latch and descriptive discrepancy distributions by output source. Reasons can overlap; they are the software's explanations, **not verified root causes**. The same fixed profiles and one seed were used; no thresholds were changed for this analysis.

| Flight / selected line | Diagnostic observation |
|---|---|
| 1007 / 1007.02 | The estimated magnetic uncertainty exceeded the advisory limit in 2,175 of 3,857 samples. The disagreement latch never activated. Magnetic-labeled outputs had a descriptive p95 discrepancy of 182.6 m over 1,670 samples; INS-labeled outputs had 165.0 m over 2,187 samples. These are different, non-random time windows. |
| 2007 / 2005.01 | Disagreement latched at 45 s and remained latched for 667 of 712 samples; only one output was labeled magnetic, with 272.6 m discrepancy. The sensor and reference provenance do not prove which source was wrong. |
| 2005 / 2004 | Disagreement latched at 214 s and remained latched for 423 of 637 samples. Uncertainty exceeded the advisory limit in 424 samples. Reasons overlap and cannot be added. |

A code-level audit also found that the current particle-filter diagnostic recomputes effective sample size after resampling with uniform weights. That can mask the pre-resampling weight concentration from the later availability gate and reported ESS. It does **not** establish the cause of these flight discrepancies. The correct response is to investigate with targeted tests and separately calibrated held-out evaluations—not to loosen thresholds or claim a fix from these data. The navigator algorithm and prior comparisons are unchanged by this diagnostic work.

## Reproduce

Install `h5py` alongside `requirements.txt`. Download the original source files under applicable terms and keep raw files outside the repository. Fixed checksums: Flight 1007 `ad29d8bb5ab8a3c97ac02b8f83b41b01`, Flight 2007 `a8ed06c21d699ac09851fb70382ca749`, Flight 2005 `762e902bb3363508d5b947b7f4910eed`. From `kalpa-ayaskant/code`:

```sh
python evaluate_public_flight_exploratory.py /path/to/Flt1007_train.h5 --output /tmp/flight1007.json
python evaluate_public_flight_exploratory.py /path/to/Flt2007_train.h5 --output /tmp/flight2007.json
python evaluate_public_flight_exploratory.py /path/to/Flt2005_train.h5 --output /tmp/flight2005.json
```

The tool writes aggregate metrics only; the raw tracks are not published. It rejects unexpected file checksums and refuses to overwrite the input. For proper validation, establish a GNSS-free INS, independent reference, suitable map altitude and independent held-out flights; label simulated fault injection honestly.

## Attribution and use

DAF–MIT AIA Open Flight Data for Magnetic Navigation Research, Version 3, provided by the United States Air Force pursuant to Cooperative Agreement Number FA8750-19-2-1000 — used 9 December 2026. Gnadt et al. (2023), https://doi.org/10.5281/zenodo.12723700 and Gnadt et al., *Signal Enhancement for Magnetic Navigation Challenge Problem*, https://doi.org/10.48550/arXiv.2007.12158. Source aircraft data collected by Sander Geophysics Ltd. The release contains both a public-domain notice and a data-sharing agreement; applicable permission, redistribution and publication obligations should be confirmed with the provider. Where the agreement applies, provide the Air Force a copy or link to published results.

### Pre-resampling ESS instrumentation

A diagnostic-only rerun exposes effective sample size (ESS) before resampling; it does not change the estimator or its existing post-resampling availability gate. With 512 particles, minimum / median pre-resampling ESS and resampling counts were: 1007 **51.0 / 281.3, 16 samples**; 2007 **18.1 / 186.3, 50 samples**; 2005 **41.9 / 219.6, 22 samples**. The gate can miss concentration when resampling resets ESS to 512. Replays retained the previous source counts and reported p95 errors; the four synthetic benchmark cases also reproduced non-timing metrics exactly. This is a diagnostic, not a validated threshold, a demonstrated fault, or a fix to the gate. These remain training-flight exploratory comparisons with unverified reference independence.
