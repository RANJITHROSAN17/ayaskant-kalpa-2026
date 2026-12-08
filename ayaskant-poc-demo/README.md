# AYASKANT — Interactive concept walkthrough

Open `index.html` in a modern browser. It is self-contained, needs no install or internet connection, and runs entirely on the user's device.

## Start here

Click **Start the guided walkthrough** for a short tour of the simulated slow GPS-takeover scenario. Or select a scenario and press **Play**:

- Normal flight
- Slow GPS takeover
- Sudden GPS jump
- GPS jamming
- Magnetic map fault

The scenario controls and lower-noise / higher-noise sensor models are configurable. The live map shows the simulated reference path, GNSS, magnetic estimate, INS dead reckoning, and PARAKH output. Zoom with the map buttons or mouse wheel/trackpad, then drag to pan; **Fit** restores the complete route view. The status panel, decision timeline, and three charts show the demo logic's decisions over time.

## What the page is explaining

1. A magnetometer measures a local magnetic-field pattern.
2. Map matching compares measurements and INS-predicted motion with candidate locations.
3. An integrity monitor checks for persistent disagreement and considers local map observability.
4. A response may reject a channel, degrade, or remain uncertain rather than automatically blaming GPS.

## Important: this is a concept simulator

The browser visualization uses a generated magnetic field and simulated route, sensor noise, and faults. It illustrates the **PARAKH integrity-monitoring concept**; it is not flight software and does not run the experimental GPS-denied Python estimator. All displayed errors, protection levels, detections, and classifications are illustrative and are not real-flight evidence or certified integrity bounds.

The repository's Python GPS-denied-after-initial-fix estimator has a separate synthetic benchmark; revised real-flight validation is pending. See [`../kalpa-ayaskant/code/GPS_DENIED_VALIDATION.md`](../kalpa-ayaskant/code/GPS_DENIED_VALIDATION.md).

## Behavior checks

From this directory, run:

```bash
node test-sim.js
```

The test suite checks deterministic outputs and expected behavior for nominal operation, slow and sudden spoofing, jamming, map fault, and two simulated sensor-noise tiers. Passing software checks does not establish real-world performance.
