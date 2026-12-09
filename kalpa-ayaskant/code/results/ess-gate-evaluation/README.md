# ESS gate comparison — synthetic research only

## Question and design

Does using pre-resampling effective sample size (ESS) for magnetic availability change navigation or integrity outcomes? Compare four causal navigators on **identical samples**, each with the same 512 particles, resampling threshold (15%), random seed, and other logic:

- **legacy_post_15**: current production gate, post-resampling ESS < 15%.
- **pre_15**: experimental subclass, pre-resampling ESS < 15%.
- **pre_05**: experimental subclass, pre-resampling ESS < 5%.
- **pre_15_guard**: pre-15 plus an experimental guard that can count a candidate rejected *only* for ESS toward the disagreement latch; it never publishes that rejected magnetic estimate. All other or unknown rejection reasons fail closed.

The experimental gates reject when pre-resampling ESS is unavailable; the existing map-coverage gate also handles this case. Confidence remains based on post-resampling ESS. The 5% threshold is an exploratory comparison, not a calibrated operating point. Resampling itself remains unchanged. All four process the same observations but maintain separate state; a gate decision can affect later disagreement and GNSS-monitor state. Thus this is a full paired rerun, not a post-hoc mask.

Five constructed cases (baseline, 20 nT noise, +100 nT bias at 60 s, 500 m static GNSS offset at 60 s, nominal GNSS) use seeds 101–103 and a 90-degree rotation of the existing synthetic route over the same Perth map. These seeds and route were not in the previous robustness runs. They are **not independent flight data**: the simulator, map, motion family, noise model and INS drift are shared with development. GNSS is removed in the first three cases; nominal GNSS equals truth in this simulator. Metrics cover 60–119 s, with 60 samples each. Bias and spoofing are injected, not observed. No threshold was optimized on this set.

Reproduce from `kalpa-ayaskant/code`:

```sh
python evaluate_ess_gates.py --output /tmp/ess-gate-evaluation.json
python -m unittest tests.test_ess_gate_evaluation
```

`synthetic_rotated_route.json` contains all 15 paired cases and source, error, ESS-rejection, GNSS-monitor and latch counts. ESS rejection counts can overlap other reasons and do not alone measure incremental loss of availability. `NOT_EVALUATED` is not an alarm. Errors are compared against simulator truth; uncertainty is not calibrated.

## Findings

- **High noise, seed 102:** legacy p95/max 111.7/114.5 m with 60 INS outputs; pre-15 p95/max **230.8/327.8 m** with 26 magnetic outputs and 34 INS outputs. Legacy's disagreement guard was latched throughout the assessment window; pre-15's was not latched. Pre-15 withheld 26 samples on ESS, which can interrupt the disagreement streak because the current guard only counts available magnetic estimates. This state interaction is a plausible mechanism, not a proven causal attribution from aggregate counts. Pre-05 matched the legacy output metrics in this case and was latched throughout. A supposedly stricter gate can therefore lead to *more* magnetic outputs later.
- **Baseline:** all three seeds have identical p95 for all four policies (95.4–128.7 m); pre-15 replaces one magnetic output with INS in seeds 101 and 102. Max error reaches 242.1 m. Similar aggregate accuracy does not prove equivalent safety.
- **Bias:** pre-15 avoids a 215.5 m maximum in seed 101 (its maximum is 114.5 m); in seed 103 all policies still reach 171.0 m maximum. These are constructed failures, not flight fault-detection rates.
- **Static GNSS offset:** every policy rejects in all three runs, but seed 102 takes **9 s**, during which nine 500 m erroneous GNSS outputs occur; p95 and max are 500 m for all policies. This example is not adequate evidence of spoofing detection performance.
- **Nominal GNSS:** all outputs have zero error by construction. In seed 101, pre-15 has two GNSS `NOT_EVALUATED` samples versus one for the legacy gate; in seed 102 it has one versus zero. Nominal GNSS accuracy here cannot establish independent integrity.

## Guard interaction experiment and seed holdout

The fourth policy was implemented *after* inspecting the seed 102 regression, so the original 101–103 set is development data for this variant. On that case the variant latched the disagreement guard and restored p95/max to **111.7/114.5 m** (60 INS outputs), compared with pre-15's **230.8/327.8 m**. This is a focused regression result, not proof that accepting an ESS-rejected candidate for a guard is universally reliable. The variant's decisions can also depend on an inaccurate INS; it is research code only.

After specifying the variant, we ran seeds 201–205 with the same scenarios and rotated route; detailed outputs are in `synthetic_holdout_seeds.json`. These are held-out random seeds, **not independent trajectories, simulators, maps or aircraft flights**. The guard variant's high-noise p95 values were 111.7, 111.7, 193.5, 173.0 and 194.7 m versus legacy's 111.7, 111.7, 265.5, 210.0 and 235.4 m. Baseline p95 was higher in three seeds (up to 4.7 m higher). In four of five static-offset cases, all policies still output the erroneous 500 m GNSS position for 6–9 seconds before rejection. The new variant is not a solution to that failure. Both JSON files reproduced byte-for-byte in repeat runs.

Reproduce the seed holdout with `python evaluate_ess_gates.py --seeds 201 202 203 204 205 --output /tmp/ess-holdout.json`.

## Decision and limitations

**Do not change the production gate based on this experiment.** Pre-resampling diagnostics remain useful, but neither threshold establishes correctness; the experimental guard candidate has only limited synthetic evidence and can latch on misleading disagreement, while the existing post-resampling gate still masks concentration. Investigate the interaction with focused controlled state-transition tests, more routes and noise models, map mismatch, and independently referenced real aircraft data with documented sensor provenance. Establish evaluation criteria before selecting or validating any policy. No certified integrity, operational suitability or GPS-denied flight performance is implied.
