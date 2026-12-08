# AYASKANT — Interactive Concept Demo (PoC visualization)

**Double-click `index.html`. That's it.** No install, no internet, no dependencies —
works on any laptop, offline, in any modern browser.

> ⚠️ **Honesty notice (read this — it's part of the project's DNA):**
> this demo runs on a **simulated world** to show how the PARAKH algorithm *behaves*.
> Measured performance claims come from the real-data pipeline
> (`kalpa-ayaskant/code/` — USAF/MIT open flight dataset). Never quote demo numbers
> as evidence.

---

## What you're seeing (60 seconds)

1. **The map** = a synthetic Earth magnetic-anomaly "fingerprint" (what real maps like
   EMAG2v3 look like at low resolution).
2. **The amber cloud** = the particle filter's position guesses — this *is* the magnetic
   navigator: it matches magnetometer readings to the map to find position without
   satellites. Watch it converge at takeoff.
3. **Four tracks**: GPS (blue) · magnetic navigator (amber) · inertial only (gray) ·
   **PARAKH output (green)** — the honest fused answer.
4. **The attack** (default: slow takeover at t=45 s): GPS is walked away at 1.5 m/s —
   slow enough that classic receivers and RAIM notice nothing.
5. **PARAKH reacts**: consistency test + CUSUM catch the ramp → the **INS referee**
   confirms GNSS is the liar → GPS excluded → the aircraft holds course on magnetics
   while GPS has drifted hundreds of meters.

## The controls

| Control | What it does |
|---|---|
| **Attack chips** | None · **Slow takeover** (drifting spoof — the hard case) · Static spoof (instant offset) · Jamming (GNSS lost = denial, not deception) · **Map fault** (bad survey patch → PARAKH correctly blames the *map*, not GPS — the "two-way" in two-way integrity) |
| **Ramp slider** | How fast the spoof creeps (10–200 m/min) |
| **Attack at** | When the attack starts |
| **Sensor** | Clean boom sensor vs noisy in-cabin sensor (same physics as kill-test C) |
| **Speed** | 2× (watch it unfold) · 10× (default) · 25× (quick) |
| **Show observability** | White overlay = magnetically structured terrain where mag-nav works well; PARAKH's fault isolation consults this |
| **▶ Guided tour** | The full story in ~30 s with narration captions |

**Keyboard**: `Space` = play/pause · `R` = reset.

## The three charts

1. **Horizontal error (m)** — GPS error explodes under attack; PARAKH stays bounded. The money chart.
2. **Detection statistics** — z (channel disagreement) + CUSUM evidence accumulation, with the alarm threshold.
3. **Magnetic match** — measured field vs map-at-estimate: when they overlap, the navigator is sure where it is.

## Is this the real algorithm?

The engine (`sim.js`) is a **faithful port of the PARAKH design** in
`kalpa-ayaskant/code/specs/PARAKH_spec.md`: particle-filter map matching,
NIS-style consistency test, CUSUM change detection, observability-gated fault
isolation, INS-referee adjudication, hysteresis recovery, protection-level reporting.
It runs the same logic on a synthetic world so you can *see* it work.

`test-sim.js` is the behavioral proof — 19 checks across 7 scenarios (it caught three
real bugs during development):

```bash
node test-sim.js     # ALL BEHAVIOR TESTS PASS ✅ expected
```

Scenarios verified: nominal (no false alarms) · slow takeover (detected ~21 s, GPS
drifts 388 m, output holds ~7 m) · static spoof (instant detection) · jamming
(correctly treated as denial — no false "spoofing" claim) · map fault (correctly
classified MAP_FAULT, not spoofing) · sensor tier (physics check) · determinism.

## Where this fits in the project

```
ayaskant-poc-demo/     ← you are here: understand & show the idea
kalpa-ayaskant/        ← the hackathon war room
  ├── docs/            strategy, plans, evidence bank, submission templates
  └── code/            real-data pipeline (kill-tests → baselines → PARAKH)
```

This demo is also the **storyboard engine for the 3-minute submission video**: record
the guided tour (slow takeover scenario), cut it with the real-results charts from the
Python pipeline, and the demo section of the video is done. See
`kalpa-ayaskant/docs/submission/09-demo-video-script.md`.
