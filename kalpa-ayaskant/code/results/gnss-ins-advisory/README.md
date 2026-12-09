# GNSS / INS cross-check advisory — synthetic evaluation

**Uncalibrated warning, not a protection limit, validated fault detector or aircraft navigation system.** The check does not automatically reject or replace GNSS. No real-flight GNSS-denied detection rate or operational safety is established.

## Change

For a fresh GNSS fix, the causal navigator compares GNSS/INS horizontal separation with `150 m + 0.5 m/s × elapsed time since first update`. This provisional corridor can be configured; it is an engineering assumption, not a bounded INS error model. An exceeded corridor sets `gnss_ins_advisory_conflict = true`, `quality = CAUTION`, `status = DEGRADED` and a reason that explicitly says the source is unknown. The position source and GNSS integrity monitor are otherwise unchanged. The check runs even when magnetic aiding is unavailable. Missing or stale fixes produce null advisory fields. It does not identify the wrong source; it can issue a warning for a bad INS or miss a common-mode error. Historical hosted replay files do not contain the new fields and display the advisory as unavailable.

## Setup

18 scenarios: six cases × synthetic seeds 601–603, selected after the earlier guard experiment but not used in that experiment; they share the same 120 s rotated route family, simulator, Perth_800 map, particle seed and noise model, so are not independent flights. At 60 s, construct either a 500 m static GNSS offset, the same offset plus 100 nT magnetic bias, extra 3 m/s INS north drift with perfect GNSS, common 5 m/s northward GNSS and INS drift, or GNSS loss. Nominal GNSS is exact simulation truth. Cases are scored for samples at 60–119 s. `>200 m` is an illustrative measurement, not an integrity requirement. All data, faults, and scoring truth are generated.

## Findings

- **Static GNSS offset + magnetic bias:** the advisory warned on all 60 samples in each seed, including all 60 with magnetic aiding unavailable. **It did not fix the position**: output p95 and maximum remained 500 m because it deliberately does not withhold or choose sources. The existing GNSS/magnetic monitor was unable to assess the fix.
- **Static GNSS offset without bias:** warned on all 60 samples; the output still reached 500 m maximum (and 500 m p95) in these seeds, due to pre-existing rejection delays.
- **Correct GNSS, extra INS drift:** warned on 22 samples per seed starting 38 s after injection. This is a valid indication of disagreement but would be a false attribution if claimed as a GNSS fault; GNSS remained accurate and output p95 was 0 m by construction.
- **Common GNSS/INS drift:** warned on zero samples. In each seed 19 samples had GNSS error over 200 m, all unflagged; output p95 was 279.0–310.1 m. A cross-check cannot detect agreement caused by shared errors.
- **Nominal:** no warnings; perfect GNSS is assumed, so this is not a real-world false-alarm estimate. **Jamming:** 60 unevaluated samples per seed, not a passing detection result.

Full per-seed metrics and failures are in `synthetic-seeds-601-603.json`. The warning solves the *visibility gap* in this selected combined-fault scenario only. It does not solve source isolation, position recovery, common-mode faults or calibrated integrity. The previously evaluated automatic GNSS/INS rejection alternative remains research-only because it rejected good GNSS when INS drifted.

## Reproduce

From `kalpa-ayaskant/code`:

```sh
python evaluate_crosscheck_advisory.py --output /tmp/crosscheck-results.json
python -m unittest tests.test_realtime tests.test_crosscheck_advisory
```

For credible performance and false-alarm estimates, evaluate diverse independent aircraft flights, independent reference and GNSS-free INS, representative GNSS errors, map/sensor faults and calibrated thresholds. Do not infer operational readiness from these tests.
