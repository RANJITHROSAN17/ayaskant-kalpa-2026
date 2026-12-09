# Magnetic cross-check candidate: common-mode drift study

**Synthetic research only. This is not a deployed integrity monitor, a validated detector or GPS-denied aircraft evidence.**

## Question and method

Can the navigator's internal magnetic estimate reveal a common GNSS/INS error that the GNSS/INS advisory misses? The experimental script observes the existing causal particle estimate and scores a hypothetical `GNSS/magnetic distance > 300 m` warning, but never changes the navigator output or integrity state. It permits a candidate suppressed *only by the magnetic/INS disagreement guard* if map coverage, gradient, warm-up, post-resampling ESS and particle-dispersion checks pass; it never treats that candidate as a safe position. The threshold is an uncalibrated development assumption. Eligibility uses the existing post-resampling ESS, which can mask weight concentration. No future data enters the navigator; retrospective scoring uses simulated truth.

The magnetic estimate is **not independent of INS**: its particles are propagated using INS displacement, and the core correction uses INS position. GNSS and magnetic map errors may also share other faults. A low separation does not prove a correct position, and a high separation cannot identify which source is wrong.

Constructed 120 s rotated-route scenarios on Perth_800, with simulated seeds 701–703 and particle seed 17, noise 5 nT except high-noise 20 nT. Faults begin at 60 s; assessment covers the following 60 samples. Shared drift adds the same 5 m/s north drift to GNSS and INS. Magnetic bias adds 100 nT. Sensor measurements and errors are generated; no real fault is observed. Seeds differ from previous studies, but the simulator, route family and map are reused. `>200 m` is an illustrative truth-error threshold, not a safety standard.

## Results

- **Shared GNSS/INS drift:** no candidate warning in any seed. Each had 19 samples with GNSS error over 200 m; none was flagged. Some were ineligible. The estimated magnetic path follows the drifting INS closely enough to hide the error, so this does **not** fix the common-mode problem.
- **Magnetic bias with good GNSS:** warnings occurred for 34–46 samples in each seed; in these samples the warning signals disagreement, not a proven GNSS fault. Most were when magnetic output was unavailable. High-noise trials also produced 2–5 warnings per seed while GNSS was perfect by construction.
- **Shared drift plus magnetic bias:** warnings occurred, but this does not demonstrate reliable common-mode detection: the injected magnetic bias itself creates disagreement, and some large-error samples were ineligible.
- **Static 500 m GNSS offset:** 59–60 of 60 large-error samples were flagged; one sample in each of two seeds was ineligible. This does not establish real-world detection probability.
- **Nominal:** no flags; GNSS was exactly truth in the simulation. This is not a real-world false-alarm rate.

Per-case numbers and eligibility counts are in `synthetic-701-703.json`. **Decision: do not deploy this proposed warning based on these results.** An independent source, better sensor/INS modeling and held-out reference are needed for robust common-mode detection. No threshold change can make agreement alone prove correctness.

As a separate display fix, unchecked GNSS or a current GNSS/INS conflict now shows uncertainty as **Not assessed** in the live console, rather than an apparently precise numeric heuristic. This does not remove the incorrect position, detect shared drift, or establish a safety limit.

Reproduce from `kalpa-ayaskant/code`:

```sh
python evaluate_magnetic_crosscheck.py --output /tmp/magnetic-crosscheck.json
python -m unittest tests.test_magnetic_crosscheck
```
