# Ayaskant Pilot Navigation Lab

A live operator-facing console for the **experimental** Ayaskant navigation service. It is designed to make the current estimate, source, uncertainty, integrity state and degradation reasons visible at a glance.

> **Not for operational aircraft navigation.** This is research/advisory software. It is not certified, its uncertainty is uncalibrated, and the included maps cover only limited regions.

## Run

From `kalpa-ayaskant/code`:

```bash
python -m pip install -r requirements.txt
python service.py --host 0.0.0.0 --port 8000 --map Perth_800
```

Open `http://localhost:8000`. The console automatically starts a visualized jamming replay, so the map, tracks, system-flow panel, integrity states and charts begin updating immediately. Use the scenario controls to replay nominal flight, slow takeover, static offset or jamming. The console is served by the same Python process as the navigator; it is not a static GitHub Pages experience.

For a real aircraft adapter, supply the actual initial fix:

```bash
python service.py --host 0.0.0.0 --port 8000 \
  --map Perth_800 --initial-lat 44.76286 --initial-lon -76.00258
```

Those coordinates are illustrative. Use a surveyed initial position and a map that covers the route.

## What the console shows

- Current source: **GNSS**, **MAGNETIC**, or **INS**.
- Experimental/degraded quality state and explicit reasons.
- Heuristic horizontal uncertainty and data age.
- GNSS integrity state, NIS, magnetic confidence, map coverage, observability and particle agreement.
- Anomaly map with solution, INS, GNSS and demo-only truth tracks.
- Event timeline and recent uncertainty/confidence history.
- Synthetic replay controls for nominal flight, jamming, slow takeover and static offset.

The replay feeds the same `RealtimeNavigator` used by the telemetry API. It does not run the browser PoC's particle filter.

## Security model

- The service generates a random API token at startup.
- The browser obtains it from same-origin `GET /api/session`; cross-origin session bootstrap is rejected.
- Telemetry, map, status and stream endpoints require `X-Ayaskant-Token`.
- Cross-origin access is denied unless an exact origin is supplied with `--allowed-origin`.
- Request bodies are limited to 32 KiB.
- A fixed token can be supplied with `--token` for a controlled deployment.

For network deployment, put the service behind TLS and authenticated infrastructure. Do not expose it directly to the public internet.

## API summary

| Method | Path | Purpose |
|---|---|---|
| GET | `/api/health` | Public liveness and experimental status |
| GET | `/api/session` | Same-origin token/bootstrap |
| GET | `/api/maps` | Active map metadata |
| GET | `/api/map.png` | Authenticated map preview |
| GET | `/api/status` | Latest estimate and service state |
| GET | `/api/stream` | Authenticated Server-Sent Events stream |
| POST | `/api/telemetry` | Submit one aligned telemetry sample |
| POST | `/api/demo` | Start/stop synthetic replay |
| POST | `/api/reset` | Stop replay and reset navigation state |

See [`../kalpa-ayaskant/code/REALTIME.md`](../kalpa-ayaskant/code/REALTIME.md) for the telemetry contract and implementation boundaries.
