# GPS-independent magnetic navigation: implementation, operation, and validation

## What is implemented

The repository now has a command-line entry point, `run_gps_denied.py`, that runs the existing INS-aligned, magnetic-map sequence matcher without passing it any post-initialization reference/GPS coordinates. The executable:

1. reads an aligned 1 Hz magnetic/INS CSV;
2. loads one of the checked-in Ottawa-region magnetic anomaly maps and continues it to the flight altitude;
3. evaluates IGRF at the current estimated track, subtracts the core and supplied diurnal field from total-field measurements, and runs the map matcher;
4. repeats IGRF/map matching until the maximum track update meets the configured threshold or the pass limit is reached;
5. writes estimated coordinates and anomaly samples to CSV, and writes assumptions, matcher choice, and convergence status to a JSON sidecar.

The sequence-matcher correction is anchored at zero at the initial sample and smoothing cannot move that fix. The selected 60- or 120-sample correlation window is treated as a warm-up: output remains INS-only for that span, then map corrections fade in over 30 samples. This avoids applying the first, potentially aliased map estimate before enough samples exist. The end-to-end test checks both the exact initial fix and the declared warm-up behavior. It does not eliminate later map-matching errors.

Map interpolation now returns invalid values outside the packaged map instead of extrapolating edge cells. Candidate tracks that leave coverage are excluded; if there is no in-map candidate, navigation fails explicitly rather than inventing a map continuation. The Viterbi/local and 60/120-second candidates within 0.05 of the top match score are checked for track disagreement; if near-tied tracks diverge by more than 200 m, the CLI reports an INS-only fallback rather than forcing one magnetic hypothesis. The 200 m and 0.05 values are provisional engineering thresholds, not calibrated or certified protection levels. This consensus check cannot detect every shared wrong-map solution; inspect its diagnostics and never treat fallback/acceptance as proof of accuracy.

This is a **GPS-independent navigation method after one declared initial position fix**. It is not cold-start navigation. The estimator is offline and uses overlapping time windows and sequence matching; it is not a causal/real-time navigation service. Input coverage, magnetic observability, sensor compensation, INS quality, and map/flight altitude compatibility can all make the output poor. The script labels output experimental and does not claim a real flight validation result.

The underlying estimator is in `run_full_test_suite.py` (`gps_denied_mag_nav`, `nav_eval`, and `nav_eval_portfolio`). Its estimator boundary receives total magnetic field, diurnal correction, altitude, INS coordinates, the one initial fix, map, and date; reference coordinates are used only by benchmark scoring/diagnostics outside that boundary.

## Input contract

The CSV must have at least 180 rows, one row per second, with finite values in these columns:

| Column | Meaning | Units |
|---|---|---|
| `raw_total_nT` | Platform-compensated scalar total-field observation | nT |
| `diurnal_nT` | Diurnal-field correction aligned to the same samples | nT |
| `altitude_m` | Flight altitude compatible with the selected map | m |
| `ins_lat_deg` | INS latitude after aligning its first sample to the declared initial fix | degrees |
| `ins_lon_deg` | INS longitude after aligning its first sample to the declared initial fix | degrees |

`raw_total_nT` is not a place to put an uncompensated aircraft field unless it has already been corrected for aircraft magnetic effects. This CLI does not fit or apply a Tolles-Lawson compensation model. Upstream preprocessing must provide a consistent, timestamp-aligned and calibrated total-field channel and diurnal correction. The code currently assumes uniform 1 Hz input; it does not resample irregular data.

The CSV intentionally has no truth/GPS columns. Supply only the **single initial fix** on the command line. The CLI accepts at most 10 m discrepancy between the supplied fix and the first INS sample, translates the full INS path so its first point equals that fix, and records the applied offset in diagnostics. The selected map must cover the route. Packaged maps are: `Eastern_395`, `Eastern_drape`, `Perth_800`, `Renfrew_555`, and `Renfrew_drape`.

## Run it

From `kalpa-ayaskant/code` with requirements installed:

```bash
python run_gps_denied.py input_1hz.csv \
  --output results/estimated_track.csv \
  --map Perth_800 \
  --initial-lat 44.75 --initial-lon -76.00 \
  --date 2020-07-02
```

Use the actual initial fix, map-appropriate route, sensor date, and calibrated input—not the illustrative coordinates above. Output is `estimated_track.csv` plus `estimated_track.csv.diagnostics.json`. To make non-convergence fail the command, include `--require-convergence`; otherwise inspect `core_iteration_converged` and `core_position_update_max_m` yourself. The default convergence threshold is 25 m. A converged fixed-point update is a numerical diagnostic, not a navigation-accuracy guarantee.

For a useful operational assessment, compare against independently held-out truth outside the estimator, check full-track and tail errors, run different initial-fix errors and map/altitude cases, and include weak-anomaly and out-of-map cases. Do not tune on a held-out track and then report it as independent validation.

## Tests and evidence

Run the GPS-denied pipeline tests from this directory:

```bash
python -m unittest discover -s tests -v
```

`test_gps_denied_cli.py` exercises the actual CLI pipeline on a deterministic **synthetic** track generated from the checked-in Perth map and IGRF. It checks that this constructed case converges and that the estimated terminal error is smaller than the INS-only synthetic error. The truth track exists only in the test harness for scoring; it is not written to the estimator input. This establishes executable/plumbing behavior on one known simulation only. It is not a measured flight result, general performance result, or operational validation.

The raw flight recordings required for a real-flight rerun are absent from this checkout. Checked-in `results/` reports/figures were produced by the legacy pipeline and are **not evidence for this revised GPS-denied estimator**. Do not copy their tables into a GPS-free performance claim. The real-flight accuracy, robustness, and coverage of the current implementation remain unverified until licensed data is obtained and the estimator is evaluated on it.

## Research basis: how comparable work validates

- [MIT AI Accelerator MagNav.jl](https://github.com/MIT-AI-Accelerator/MagNav.jl) documents an airborne magnetic navigation toolkit with mapping, compensation, and INS-aided EKF navigation. Its `test/test_ekf_&_crlb.jl` fixture loads separate test INS, truth-trajectory, map, and measurement data; it runs the filter using INS plus magnetic measurements, and uses the reference trajectory for a Cramér–Rao bound and offline checking. That is the relevant validation pattern: **reference truth is withheld from the navigator and used afterward for scoring**, while an INS-only track is a baseline. The repository also has regression tests against saved filter outputs; those demonstrate repeatability of the implementation, not by themselves real-flight accuracy. This project's Python sequence matcher is not MagNav.jl's EKF and cannot inherit its claims or performance figures.
- Comparable flight work should report results on the same held-out recordings and conditions, with the same initialization and data access, and compare at least INS-only dead reckoning vs the magnetic-aided estimate. Ground truth may be GPS during offline evaluation; “GPS-denied” means GPS is withheld from the estimator after the declared initial fix, not that truth is forbidden for independent scoring. Use multiple complete held-out flights, tail/CEP errors, weak-map/alias cases, initialization sensitivity, and sensor/map mismatch; keep tuning flights separate from evaluation flights.
- The MagNav.jl README identifies the [DAF-MIT AIA open-flight dataset, DOI 10.5281/zenodo.4271803](https://doi.org/10.5281/zenodo.4271803) and links a data-sharing agreement. Its [agreement](https://github.com/MIT-AI-Accelerator/MagNav.jl/blob/master/readmes/DATA_SHARING_AGREEMENT.md) grants use under restrictions (including a limited-duration license for non-profit research, non-profit education, or U.S. Government purposes). Confirm current access approval, terms, and Kalpa eligibility before obtaining/using the flight data. The associated signal-enhancement paper is [Gnadt et al., arXiv:2007.12158](https://doi.org/10.48550/arXiv.2007.12158).
- The checked-in Ottawa-region anomaly maps and synthetic tests permit reproducible software checks without raw flight recordings. They cannot establish real-flight sensor noise, compensation residuals, navigation error, fault-detection effectiveness, or robustness.

## Current relative performance check (synthetic only)

Run `python run_synthetic_gps_denied_benchmark.py` to regenerate `results/synthetic/gps_denied_benchmark.json` and its Markdown summary. Published real-flight context is in `results/synthetic/PUBLISHED_BENCHMARK_COMPARISON.md`. `make_gps_denied_scenario.py` renders `results/synthetic/gps_denied_scenario.png`: it uses the checked-in Perth magnetic map, but the route, INS drift, and sensor noise are simulated—not real flight data. In that illustrated 240-second case, error goes from 225.5 m INS-only to 201.4 m with the matcher (10.7% lower at the endpoint); the track uses one exact initial fix, with no later truth/GPS given to the estimator. The six Perth drift/noise cases use ideal IGRF and seeded additive noise. There are no actual aircraft-compensation residuals or measured INS errors. All distances below are metres, 240 seconds per case:

| Synthetic case | Added field noise (nT, sigma) | INS terminal error | Matcher terminal error | INS / matcher CEP95 | Terminal reduction vs INS |
|---|---:|---:|---:|---:|---:|
| Low drift, clean | 0 | 106.9 | 88.6 | 101.5 / 78.6 | 17.1% |
| Moderate drift, clean | 0 | 225.5 | 106.6 | 214.2 / 107.7 | 52.7% |
| Higher drift, clean | 0 | 406.3 | 77.0 | 386.0 / 220.7 | 81.1% |
| Moderate drift | 5 | 225.5 | 201.4 | 214.2 / 170.7 | 10.7% |
| Moderate drift | 20 | 225.5 | 196.1 | 214.2 / 154.0 | 13.0% |
| Fast drift | 10 | 534.4 | 147.0 | 507.7 / 250.5 | 72.5% |

Additional same-map sweep across the five packaged maps (same synthetic route, 0.8/-0.5 m/s INS drift, 10 nT field noise):

| Map | INS terminal | Matcher terminal | INS / matcher CEP95 | Terminal reduction |
|---|---:|---:|---:|---:|
| Eastern_395 | 225.5 m | 109.4 m | 214.2 / 290.4 m | 51.5% |
| Eastern_drape | 225.5 m | 110.4 m | 214.2 / 107.9 m | 51.0% |
| Perth_800 | 225.5 m | 49.6 m | 214.2 / 103.8 m | 78.0% |
| Renfrew_555 | 225.5 m | 123.2 m | 214.2 / 112.3 m | 45.4% |
| Renfrew_drape | 225.5 m | 36.8 m | 214.2 / 55.8 m | 83.7% |

Paired wrong-map stress tests (measurement uses the truth map; navigation uses the alternate map continued to flight altitude):

| Truth map → navigation map | INS terminal | Matcher terminal | INS / matcher CEP95 | Terminal reduction |
|---|---:|---:|---:|---:|
| Eastern_395 → Eastern_drape | 225.5 m | 107.9 m | 214.2 / 198.6 m | 52.2% |
| Eastern_drape → Eastern_395 | 225.5 m | 216.4 m | 214.2 / 197.5 m | 4.0% |
| Renfrew_555 → Renfrew_drape | 225.5 m | 71.3 m | 214.2 / 106.6 m | 68.4% |
| Renfrew_drape → Renfrew_555 | 225.5 m | 173.8 m | 214.2 / 165.5 m | 22.9% |

With the warm-up and provisional consensus guard active, four of the six Perth drift/noise cases used magnetic aiding and improved terminal error; the other two fell back to INS-only when near-top candidate tracks disagreed by more than 200 m. Four of five same-map assets used aiding; Eastern_395 fell back. Before that guard was added, Eastern_395 showed a much worse CEP95 despite a better terminal error, which motivated the fallback. Three of the four paired wrong-map cases used aiding and reduced terminal error; one fell back. These are still only constructed examples. The gate is a heuristic, not a validated protection level, cannot catch shared wrong hypotheses, and is not tuned on flight residuals. This is useful engineering progress, **not proof of aircraft accuracy or leadership over MagNav.jl**. See the JSON for per-case selected/fallback mode, consensus count, disagreement, and IGRF convergence.

## Open verification gates

1. Obtain the raw flight recordings with a lawful data-use basis; keep them out of Git unless the dataset terms and repository policy permit storage.
2. Re-run the updated estimator and publish new reports that are explicitly separated from legacy archived results.
3. Test independent held-out flights, measurement/compensation error, initial-fix error, altitude mismatch, magnetic weak spots, aliases, map boundaries/faults, and convergence failures.
4. Design and separately validate a causal/real-time estimator before making a streaming claim.
5. Treat prior pre-kickoff code and data disclosures according to the event's eligibility rules; obtain written organizer clarification before representing prior work as produced during the event.
