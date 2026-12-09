# Experimental GNSS / INS guard: paired synthetic investigation

**Research only. No operational navigation, calibrated protection limit, certified detection rate or independent aircraft result is claimed.** This candidate is isolated in `evaluate_gnss_guard.py`; the production navigator is unchanged.

## Why this was tested

A previous rotated-route test sometimes continued outputting a 500 m simulated GNSS offset for several seconds before the existing magnetic/GNSS monitor rejected it. We tested whether an independent GNSS/INS disagreement threshold could reduce that delay. A simple threshold is **not** a solution to source isolation: the INS could be wrong, a GPS-aided INS could share a GNSS fault, and agreement can be misleading.

## Experiment

The candidate extends the existing integrity monitor with rejection when fresh GNSS differs from INS by more than `150 m + 0.5 m/s × time since initial fix`. These are uncalibrated engineering assumptions; the threshold is not a bounded INS error model. The normal monitor runs first, then the candidate can latch a rejection. Because the production navigator calls the monitor only while magnetic aiding is usable, this candidate **also cannot trigger when magnetic aiding is unavailable**; it does not provide a truly independent GNSS/INS monitor. Rejection is an advisory inconsistency, not identification of the faulty source. Resampling, estimator and existing recovery logic are unchanged. INS fault here means an additional 3 m/s northward position drift from 60 s; this is constructed, not recorded hardware data.

Current and candidate navigators receive identical samples and have independent monitor state. All 120 s tests use 1 Hz observations, a rotated synthetic trajectory on Perth_800, seed 17 for both navigators, 5 nT measurement noise, and post-fault metrics from 60–119 s. Six cases: perfect GNSS, static 500 m GNSS offset, slow GNSS drift of 120 m/min, additional INS drift with perfect GNSS, simultaneous 100 nT magnetic bias and 500 m GNSS offset, and GNSS jamming. Simulated GNSS in the no-attack cases is exactly truth. Development seeds 301–303 were chosen before the experiment; 401–403 are additional random seeds evaluated with no threshold changes. Seed holdout shares the same simulator, route family, map and fault models and is not independent flight validation.

## Results

| Case | Current monitor | Experimental candidate | Meaning |
|---|---|---|---|
| Static 500 m offset, seeds 301–303 | First rejection after 8–9 s; 8–9 GNSS outputs each >200 m error | First rejection at 0 s, zero GNSS outputs >200 m | Improvement in this constructed case only. |
| Static 500 m offset, seeds 401–403 | First rejection after 8–9 s; 8–9 GNSS outputs each >200 m | First rejection at 0 s, zero GNSS outputs >200 m | Replicates over new noise seeds, same route and sensor model. |
| Healthy GNSS + additional INS drift, seeds 401–403 | GNSS retained; simulated output p95 0 m | Correct GNSS rejected from 38 s after injection; output p95 76.1–177.8 m and maximum 151.5–246.5 m | False rejection and worse output because the INS is wrong; simulated zero error reflects perfect GNSS assumption. |
| Simultaneous magnetic bias + static offset, all six seeds | No rejection; all 60 post-injection GNSS outputs 500 m wrong | Same: no rejection, all 60 wrong | Magnetic gate withheld the monitor, so the new GNSS/INS check never ran. This is a serious failure in the constructed case. |
| Slow GNSS drift, all six seeds | No rejection by 119 s, terminal error 118 m | Same | A 120-second trial doesn't establish slow-takeover detection. |
| Nominal and jamming | Same outputs and rejection counts | Same | Limited negative controls; not a real false-alarm estimate. |

All numeric runs, source counts, rejection counts, and errors are in `synthetic-development.json` and `synthetic-holdout.json`. Counts use timestamps, and the output errors are scored against simulation truth. The >200 m count is an illustrative threshold, not a safety criterion. Six cases and six noise seeds are far too few to characterize an integrity monitor. Multiple fault sources, timings and directions, GNSS/INS correlation, multi-flight calibration and separate sensor references require further study.

## Decision

Do **not** enable this candidate: it improves one injected offset but can reject accurate GNSS when INS is wrong and misses a simultaneous magnetic-bias fault because the monitor is not called. Any redesigned monitor must explicitly handle unavailable references, avoid silently classifying fault origin, evaluate false rejection and missed detection, and avoid substituting an unsafe fallback. A real-world performance claim requires held-out, independently referenced aircraft measurements and calibrated uncertainty, not this simulated experiment.

## Reproduce

From `kalpa-ayaskant/code`, with the project dependencies installed:

```sh
python evaluate_gnss_guard.py --output /tmp/gnss-guard-development.json
python evaluate_gnss_guard.py --seeds 401 402 403 --output /tmp/gnss-guard-holdout.json
python -m unittest tests.test_gnss_guard_evaluation
```
