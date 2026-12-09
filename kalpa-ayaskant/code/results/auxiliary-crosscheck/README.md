# Auxiliary position cross-check — synthetic feasibility study

**Not a solved or validated aircraft navigation system.** No independent physical sensor or flight-data reference was integrated or tested. The check below is a research-only module, not used by the navigator, telemetry service or pilot console for source selection. It is not a calibrated integrity monitor or protection level.

## Approach

`src/auxiliary_crosscheck.py` compares an externally supplied position observation with GNSS and INS, reporting per-source separation and `DISAGREEMENT`, `NO_DISAGREEMENT`, `PARTIAL_NO_DISAGREEMENT`, `NOT_EVALUATED`, or `REFERENCE_UNAVAILABLE`. Missing or stale observations never count as agreement. The check does not tell which source is wrong; correlation, timing, measurement error and actual independence must be established externally. It does not compute or replace the aircraft position, latch a fault, or change navigator behavior. Its default 150 m threshold and 2 s maximum age are **uncalibrated engineering assumptions**, not protection bounds. Haversine distance uses a spherical Earth approximation.

`evaluate_auxiliary_reference.py` models an illustrative auxiliary reference by perturbing simulator truth with independent 20 m Gaussian noise per horizontal axis. This constructed position represents an idealized external sensor; it is **not** real auxiliary data. It is generated and scored outside the causal navigator and never passed to it. A real evaluation must not reuse its scoring reference as this input. We do not claim the synthetic noise model corresponds to any physical sensor. Any actual auxiliary source would require documented sensor provenance, GNSS independence, timing, installation, integrity, failure-mode and aircraft-validation evidence.

## Setup and findings

Three new random seeds 801–803, seven constructed cases, same 120 s rotated simulated route, Perth_800 map, 1 Hz samples and fault injection at 60 s. These are new noise seeds but not independent routes, simulators, maps or aircraft flights. All summary metrics are for seconds 60–119. A >200 m GNSS discrepancy is illustrative, not an integrity standard.

| Case | What happened in all three seeds |
|---|---|
| Shared GNSS/INS 5 m/s drift; reference independently simulated | Warning began **10–14 s** after drift onset. Each seed had 19 samples with GNSS error >200 m; all 19 were warned. Navigator output was unchanged, with p95 **234.0–363.3 m**. |
| Reference itself has 300 m bias; GNSS healthy | **60/60 warnings** in every seed despite correct GNSS. This is source disagreement, not fault identification. |
| Reference shares the same injected drift | **0 warnings**; all 19 large-error samples in each seed had no disagreement. Correlation defeats the proposed check. |
| Reference drops out or is stale | **60/60 reference-unavailable samples** in every seed. No warning is not a pass; all 19 large-error samples occur with the reference unavailable. |
| Nominal | No warnings; GNSS is perfect in the simulator. This does not measure a real false-alarm rate. |
| 500 m GNSS offset | Warning on all 60 samples in each seed. Output p95 varies because the check does not change the original navigator. |

Full per-seed metrics: `synthetic-801-803.json`. Deterministic repeat produced byte-identical output. These results show **conditional feasibility**, not that a common-mode fault has been solved. A real independent input, calibrated uncertainty and comprehensive fault handling are prerequisites for a deployable system; even then, correlated faults and reference faults remain possible.

## Reproduce

From `kalpa-ayaskant/code`:

```sh
python evaluate_auxiliary_reference.py --output /tmp/auxiliary-reference.json
python -m unittest tests.test_auxiliary_crosscheck tests.test_auxiliary_evaluation
```
