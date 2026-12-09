# Real-time advisory navigation

**Status: experimental research software. Not for operational aircraft navigation.**

This layer is separate from the offline `run_gps_denied.py` sequence matcher and from the browser concept simulator. It provides a causal, testable path from aligned telemetry to a live estimate and operator display.

## Implemented architecture

```text
aligned INS + scalar magnetometer + altitude + diurnal correction
                              │
                              ▼
             ┌────────────────────────────────────┐
             │ RealtimeNavigator                  │
             │ • INS displacement prediction      │
             │ • robust local particle filter     │
             │ • IGRF at current INS estimate     │
             │ • map coverage / gradient gating   │
             │• ESS + ambiguity fallback          │
             └────────────────┬───────────────────┘
                              │ position + covariance
             ┌────────────────▼───────────────────┐
             │ IntegrityMonitor                    │
             │ • GNSS/MagNav NIS + signed CUSUM    │
             │ • INS cross-check during recovery   │
             │ • rejection latch + hysteresis      │
             └────────────────┬───────────────────┘
                              ▼
          GNSS / MAGNETIC / INS + uncertainty + reasons
                              │
                  JSON API + SSE + pilot console
```

### Causal guarantee

`RealtimeNavigator.update(sample)` receives exactly one current sample. It has no truth-track argument, no future observations and no whole-track optimization. A sample is scored immediately in the tests and benchmark.

The initial fix is the only absolute position input. The estimator then propagates particles with INS displacement, scores scalar magnetic residuals against the map, and resamples when particle agreement collapses.

### Safe degradation

Magnetic aiding is withheld when:

- the filter is warming up;
- map coverage is insufficient;
- the existing post-resampling ESS check is too low (see limitation below);
- the local map gradient lacks position information;
- heuristic uncertainty exceeds the configured advisory limit;
- the telemetry gap is too large.

**ESS limitation:** `pre_resampling_effective_sample_size` exposes weight concentration before any resampling; `particles_resampled` indicates whether resampling happened. The legacy `effective_sample_size` is measured after resampling and resets to the particle count when resampling occurs. The current availability check still uses that legacy value and can therefore miss concentrated weights on those updates. These diagnostics do not fix that gate. Changing the gate needs a separately evaluated threshold and independent validation; neither ESS nor particle count establishes accuracy or integrity. `null` pre-resampling ESS means no finite weights were available.

If magnetic aiding is unavailable and GNSS is absent or rejected, the output is explicitly **INS dead reckoning**, with a growing uncertainty heuristic based on elapsed time since the first update, not the absolute timestamp. The system does not present that as a magnetic fix.

### Integrity behavior

A missing or stale GNSS fix is unavailable even when the magnetic reference is unavailable; a fresh but unchecked GNSS fix may still be displayed with caution. For a fresh fix, `gnss_ins_separation_m` is compared with a provisional advisory corridor `gnss_ins_advisory_base_m + gnss_ins_advisory_growth_mps × seconds since first update` (defaults 150 m and 0.5 m/s). If exceeded, `gnss_ins_advisory_conflict` is true, output quality is `CAUTION`, status is `DEGRADED`, and the unknown fault source is reported—even when magnetic aiding is unavailable. This advisory does **not** reject GNSS, switch the position source, identify which source is wrong, or provide a protection limit. A shared fault may be invisible and a drifting INS may cause a warning while GNSS is correct. Stale/missing GNSS gives null diagnostic fields. Historical hosted replay assets may not contain these fields. The live console displays uncertainty as “Not assessed” for unchecked GNSS or an active GNSS/INS conflict, instead of presenting the numeric heuristic as an accuracy guarantee; the API continues to return its heuristic with an explicit warning in `uncertainty_basis`. See `results/gnss-ins-advisory/README.md` for constructed successes and failures.

The monitor reports `ACCEPTED`, `REJECTED_SUSPECT`, `UNAVAILABLE`, or `NOT_EVALUATED`. It deliberately does **not** claim “spoof detected” or “map fault proven” from disagreement alone.

Recovery from rejection requires sustained agreement and a conservative GNSS-to-INS / GNSS-to-MagNav disagreement check. Losing the magnetic reference does not clear an outstanding rejection.

## Telemetry contract

`POST /api/telemetry` with header `X-Ayaskant-Token`:

```json
{
  "timestamp_s": 12.0,
  "ins_lat_deg": 44.76286,
  "ins_lon_deg": -76.00258,
  "altitude_m": 800.0,
  "velocity_north_mps": 45.0,
  "velocity_east_mps": 3.0,
  "raw_total_nt": 50123.4,
  "diurnal_nt": -1.2,
  "gnss": {
    "lat_deg": 44.76291,
    "lon_deg": -76.00254,
    "altitude_m": 800.0,
    "age_s": 0.0
  }
}
```

Set `gnss` to `null` when unavailable. Timestamps must be strictly increasing. The default maximum sample gap is 10 seconds; magnetic updates are withheld for gaps above 3 seconds.

`raw_total_nt` must already be calibrated and compensated for aircraft magnetic interference. This service does not fit Tolles–Lawson coefficients. Diurnal correction must be aligned to the same samples. Inputs must be finite and physically plausible: the current contract accepts compensated total field from 20,000–100,000 nT and diurnal corrections up to ±5,000 nT.

The response includes:

- `source`: `GNSS`, `MAGNETIC`, or `INS`;
- `status` and `quality`;
- position and altitude;
- `horizontal_uncertainty_m` and its explicit `uncertainty_basis`;
- `reasons`;
- magnetic availability/confidence/coverage/observability/ESS;
- GNSS integrity diagnostics plus `gnss_ins_separation_m`, `gnss_ins_advisory_limit_m` and `gnss_ins_advisory_conflict` for fresh GNSS (uncalibrated advisory only);
- INS and GNSS channel positions for display;
- `real_time: true`, `cold_start_supported: false`, `operational_use: false`;
- `gps_denied_after_initial_fix: null` (the navigator cannot establish INS provenance), plus `explicit_gnss_received_after_initial_update` (whether any GNSS object, even stale, was supplied after the first update; resets with the navigator). This does not prove or disprove GNSS aiding inside INS.

## Running the service

```bash
cd kalpa-ayaskant/code
python -m pip install -r requirements.txt
python service.py --host 0.0.0.0 --port 8000 --map Perth_800 \
  --reference-year 2020.5 --measurement-sigma-nt 8
```

Set `--reference-year` to the decimal year of the magnetic observations. Open `http://localhost:8000`. The UI bootstraps a same-origin session, loads the map, and subscribes to SSE. See [`../../pilot-console/README.md`](../../pilot-console/README.md) for security and API details.

## Pre-flight route analysis

```bash
python run_route_analysis.py route.csv \
  --map Perth_800 \
  --output results/route_analysis.json \
  --geojson results/route_analysis.geojson
```

`route.csv` requires `latitude_deg` and `longitude_deg`. The report checks map coverage and magnetic gradient across a corridor and marks the route `POTENTIALLY_AVAILABLE` or `DEGRADED_CORRIDOR`. Exit status 2 means degraded corridor. This is a planning aid, not a flight approval.

## Reproduce the benchmark

```bash
python run_realtime_benchmark.py
```

Outputs:

- `results/realtime/realtime_benchmark.json`
- `results/realtime/REALTIME_BENCHMARK.md`

The current 240-second synthetic Perth cases show:

- nominal GNSS remains accepted;
- jamming hands over to magnetic aiding and INS fallback;
- a 500 m static offset is rejected at attack onset and remains withheld in the tested replay;
- higher sensor noise increases INS fallback;
- mean navigator update time is approximately 12 ms per 1 Hz sample in this environment.

These are **synthetic software results, not aircraft accuracy or integrity evidence**. The benchmark's heuristic uncertainty coverage is not calibrated coverage.

## Tests

```bash
python -m unittest discover -s tests -v
```

Coverage includes causal input boundaries, jamming handover, persistent spoof rejection, honest-GNSS behavior, stale fixes, flat-map fallback, invalid telemetry, deterministic reset, route analysis, and HTTP authentication/contracts.

## Comparison with existing work

MIT's MagNav.jl already provides airborne mapping, compensation and INS-aided EKF navigation, including real-time work. Later Q-CTRL flight trials also demonstrate real-time magnetic navigation. Ayaskant does not claim to invent recursive MagNav. This implementation focuses on an inspectable Python advisory stack, explicit two-way integrity/degradation behavior, a live API, and an operator console. Its performance must be evaluated independently and cannot inherit claims from those systems.

References:

- MIT-AI-Accelerator/MagNav.jl: <https://github.com/MIT-AI-Accelerator/MagNav.jl>
- JuliaCon 2024, Real-Time Airborne Magnetic Navigation with MagNav.jl: <https://pretalx.com/juliacon2024/talk/GBHW7G/>
- Quantum-assured magnetic navigation flight trials: <https://arxiv.org/abs/2504.08167>

## Remaining operational gates

1. Evaluate on licensed, independent real flights with truth withheld from the navigator.
2. Calibrate uncertainty against observed errors across maps, sensors, platforms and routes.
3. Add and validate aircraft magnetic compensation for the actual installation.
4. Add map provenance/versioning and coverage management for the operating region.
5. Perform hardware-in-the-loop timing, failure injection and independent safety review.
6. Complete the assurance and certification work required by the intended aviation operation.

Until those gates are met, the correct label remains **experimental advisory**.

## Moving map and recorded-flight evaluation

The pilot console displays the navigator's estimate and INS/GNSS tracks on the local magnetic map by default. The **interactive geographic map** loads visible OpenStreetMap raster tiles automatically from its public service; it needs internet and discloses the viewed tile area and IP address to the provider. It is an ordinary street map, **not an aeronautical chart**. Tile failure does not stop the navigator. An uncertainty ellipse represents the existing heuristic horizontal uncertainty, not a calibrated protection limit. Hosted scenarios and their truth track remain explicitly synthetic. Live service mode displays only observations actually sent to it; it does not collect aircraft telemetry by itself.

`evaluate_realtime_flight.py` is a causal offline replay/scoring tool for separately obtained recordings. It runs the same experimental navigator with **all GNSS inputs withheld**, then loads the separate reference file for scoring. It does not establish that an upstream INS track was independently generated: verify that the INS, velocity, initial fix, calibration and preprocessing do not use post-initialization GNSS, reference data, or future samples. Otherwise the test is not GNSS-denied. Inputs must be timestamp-aligned and in SI units; `raw_total_nt` must be aircraft-compensated, `diurnal_nt` an aligned correction. Map altitude compatibility and coverage must be assessed independently; this causal evaluator does not altitude-continue the map. Filter parameters are uncalibrated defaults, not performance claims.

Telemetry CSV columns: `timestamp_s,ins_lat_deg,ins_lon_deg,altitude_m,velocity_north_mps,velocity_east_mps,raw_total_nt,diurnal_nt`. Separate reference CSV: `timestamp_s,latitude_deg,longitude_deg`. Timestamps must match exactly, be finite and strictly increasing; align/resample externally with a documented method. The report contains per-sample estimates, INS baseline and navigator median, 95th-percentile, terminal and maximum horizontal error, plus descriptive uncertainty coverage. No measured aircraft dataset is included or claimed.

```sh
python evaluate_realtime_flight.py telemetry.csv held_out_reference.csv \
  --map Perth_800 --initial-lat 44.75 --initial-lon -76.0 \
  --year 2020.5 --output flight-evaluation.json
```

Use the actual independently declared initial fix, acquisition year and compatible map; coordinates above are illustrative. Obtain flight data lawfully, separate tuning and held-out flights, and test multiple routes, outage durations, map conditions and aircraft. DME/VOR, terrain and camera fusion are **not implemented or certified**; no claims about their performance are made. Do not use any output for flight or operational decisions.

The concept demo, comparison and dashboard geographic maps show the Perth reference area only, not a live location. Flight Deck displays its archived reference trajectory in replay time, not a live aircraft. The geographic view uses locally bundled Leaflet (BSD-2-Clause) and online OpenStreetMap tiles; drag and zoom do not require Google Maps.

## Synthetic robustness and known integrity limitations

Run `python run_robustness_benchmark.py --output results/realtime/robustness-synthetic.json --seeds 23 24 25`. This reports eight constructed condition cases across separate seeds, with post-60-second error, INS baseline, degraded fraction, heuristic uncertainty coverage and GNSS rejection metrics. See `results/realtime/ROBUSTNESS_SYNTHETIC.md` for the results and important negative findings. A magnetic/INS disagreement guard withholds magnetic output above 300 m and latches after three consecutive usable disagreements; reset clears it. The threshold was chosen after examining these synthetic cases and is not calibrated. The guard cannot identify which source is wrong, can false alarm as INS drifts, and can miss faults; INS fallback is not necessarily correct. The uncertainty heuristic is not a protection limit. These tests are not a real flight, certification, or a calibrated integrity assessment.

Map coverage now reports the fraction of predicted particles within map bounds before resampling, rather than the normalized weight of valid particles (which was always 100% whenever any particle remained). This is still a particle-cloud heuristic, not a guarantee of correct localization. The static hosted replay assets were regenerated with the corrected navigator.

The lab validation explorer compares the stored pre-guard and current synthetic results. Regenerate its JSON with `python make_robustness_visualization.py` after the benchmark; the earlier snapshot must remain fixed for a meaningful before/after comparison. Guard performance has not been evaluated on independent routes or real flight data.
