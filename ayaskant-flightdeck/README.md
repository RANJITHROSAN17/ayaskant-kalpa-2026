# AYASKANT FLIGHT DECK — real-data flight simulator

**Double-click `index.html`.** A game-style flight deck that replays archived
USAF/MIT benchmark tracks and timelines.

> **Status notice:** This visualizer reflects the legacy benchmark, whose IGRF
> preprocessing used the recorded reference positions. It does not visualize results
> from the revised GPS-denied estimator and should not be used as evidence of
> end-to-end satellite-independent navigation until regenerated. See
> [`kalpa-ayaskant/code/GPS_DENIED_VALIDATION.md`](../kalpa-ayaskant/code/GPS_DENIED_VALIDATION.md).

## What you get

- **2D moving map** — the real anomaly-map area with the real flight path: true track
  (white), GPS under attack (blue + red "poisoned" ghost), magnetic navigator (amber),
  real INS drift (gray). Aircraft flies the actual route in real time.
- **3D terrain view** (top-right toggle) — the anomaly map as a rotating 3D landscape
  with the tracks above it. Drag to rotate.
- **Attack scenarios** — the exact six attacks from the benchmark (slow takeover 50/100
  m/min, static spoof, jamming, time jump, map fault). Detection markers and the PARAKH
  banner flip at the **measured benchmark latency**, e.g. S2 slow takeover: detected in
  330 s while the realistic closed-loop GNSS/INS auditor MISSED it.
- **Live HUD** — GPS/MAG/INS error bars, integrity state, per-segment benchmark metrics
  (advantage over INS, fingerprint r, CEP50), event feed.
- **Story mode** — auto-played narrative on the money segment (S2: real INS drifted
  5,962 m; magnetics held 144 m).

## Controls

| | |
|---|---|
| Segments S1–S4 (or keys 1–4) | the four real flights (557 m / 300 m / 799 m / 3100 m) |
| Attack chips | inject the benchmark's attack scenarios |
| ⏱ / 🚨 | jump to attack start / real detection moment |
| Speed 1×/10×/50× · Space = play/pause · drag on 3D = rotate | |

## Honest labeling

Playback is of **real benchmark tracks and real measured detections** (from
`kalpa-ayaskant/code/results/TEST_REPORT.md`). The attacked GPS path is drawn per the
benchmark's documented attack model (constant offset / northward ramp / dropout / step),
and the post-detection story follows the benchmark's measured behavior. Numbers shown
are the frozen benchmark numbers — this visualizes the test report; it does not re-run it.

Regenerate the data from the real flights: `cd kalpa-ayaskant/code && python make_flightdeck.py`
