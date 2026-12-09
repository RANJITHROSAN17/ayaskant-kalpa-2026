#!/usr/bin/env python3
"""Generate static browser replays from the actual causal Python navigator.

GitHub Pages cannot run the Python service. These files let the public Pages
site visualize genuine navigator outputs in a clearly labelled hosted replay.
"""
from __future__ import annotations

import json
from pathlib import Path

from service import NavigationEngine, ServiceConfig
from src.realtime import RealtimeConfig, RealtimeNavigator
from src.scenario import ScenarioConfig, SyntheticScenario

CODE_DIR = Path(__file__).resolve().parent
ASSET_DIR = CODE_DIR.parents[1] / "pilot-console" / "assets"
SCENARIOS = (
    ("jamming", "GNSS jamming", "Satellite fix is lost; magnetic aiding and INS fallback are shown.", 5.0),
    ("drift", "Slow GNSS takeover", "A slow false-position ramp is evaluated by the integrity monitor.", 5.0),
    ("static", "Static GNSS offset", "A sudden simulated 500 m GNSS offset tests the monitor; rejection may be delayed or missed.", 5.0),
    ("none", "Nominal flight", "GNSS remains available while magnetic evidence cross-checks it.", 5.0),
)


def main() -> int:
    ASSET_DIR.mkdir(parents=True, exist_ok=True)
    engine = NavigationEngine(ServiceConfig(token="static-generation"), RealtimeConfig())
    (ASSET_DIR / "map-perth.png").write_bytes(engine.map_png())
    manifest_scenarios = []
    for name, label, description, noise in SCENARIOS:
        scenario = SyntheticScenario(
            engine.amap, engine.initial_lat, engine.initial_lon, engine.altitude,
            ScenarioConfig(
                duration_s=240.0, sample_rate_hz=1.0, noise_sigma_nt=noise,
                attack=name, attack_start_s=20.0, drift_attack_m_per_min=90.0,
            ),
        )
        navigator = RealtimeNavigator(
            engine.amap, engine.initial_lat, engine.initial_lon, "Perth_800",
            RealtimeConfig(
                rejuvenation_fraction=0.01, rejuvenation_sigma_m=300.0,
                measurement_sigma_nt=noise,
            ),
        )
        samples = []
        for index in range(scenario.count):
            sample, truth = scenario.sample(index)
            estimate = navigator.update(sample).to_dict()
            samples.append({
                "estimate": estimate,
                "truth": {
                    "latitude_deg": truth["latitude_deg"],
                    "longitude_deg": truth["longitude_deg"],
                },
            })
        filename = f"replay-{name}.json"
        payload = {
            "schema_version": "1.0",
            "scenario": name,
            "label": label,
            "description": description,
            "status": "hosted_replay_generated_by_python_navigator",
            "live_telemetry": False,
            "operational_use": False,
            "sample_rate_hz": 1.0,
            "duration_s": 240.0,
            "samples": samples,
        }
        (ASSET_DIR / filename).write_text(
            json.dumps(payload, separators=(",", ":")) + "\n", encoding="utf-8")
        manifest_scenarios.append({
            "id": name, "label": label, "description": description,
            "file": filename, "duration_s": 240.0, "sample_rate_hz": 1.0,
        })
        print(f"Generated {filename}: {len(samples)} samples")
    manifest = {
        "schema_version": "1.0",
        "title": "Ayaskant hosted navigation replays",
        "status": "experimental_advisory",
        "live_telemetry": False,
        "operational_use": False,
        "generator": "kalpa-ayaskant/code/make_hosted_replays.py",
        "navigator": "src/realtime.py",
        "map": engine.map_metadata(),
        "map_image": "map-perth.png",
        "scenarios": manifest_scenarios,
        "limitations": [
            "Hosted replay of actual Python navigator outputs, not a live backend or new simulation in the browser.",
            "Synthetic observations; not measured flight data.",
            "Uncertainty is uncalibrated and this is not certified navigation.",
        ],
    }
    (ASSET_DIR / "replay-manifest.json").write_text(
        json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote hosted assets to {ASSET_DIR}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
