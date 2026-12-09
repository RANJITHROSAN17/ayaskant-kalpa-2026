#!/usr/bin/env python3
"""Ayaskant experimental live navigation service.

Run from kalpa-ayaskant/code after installing requirements:

    python service.py --host 0.0.0.0 --port 8000 --map Perth_800

The service exposes a small JSON/SSE API, a synthetic demo stream, and the pilot
console. It is advisory research software, not certified avionics.
"""
from __future__ import annotations

import argparse
from dataclasses import asdict, dataclass
from datetime import datetime
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from io import BytesIO
import json
import mimetypes
from pathlib import Path
import queue
import secrets
import threading
import time
from typing import Any
from urllib.parse import parse_qs, urlparse

import numpy as np

from src.config import DATA_DIR
from src.datalib import load_map
from src.magnav import AnomalyMap
from src.realtime import GnssFix, NavigationInput, RealtimeConfig, RealtimeNavigator
from src.scenario import ScenarioConfig, SyntheticScenario

CODE_DIR = Path(__file__).resolve().parent
CONSOLE_DIR = CODE_DIR.parents[1] / "pilot-console"
# Explicit public project pages needed by the live console's results navigation.
# Never serve the repository tree or raw flight files wholesale.
PROJECT_DIR = CODE_DIR.parents[1]
PUBLIC_PROJECT_FILES = frozenset({
    "hub.html", "ayaskant-comparison.html", "assets/landing.css", "assets/ayaskant-hero.jpg",
    "assets/results-strip.css", "ayaskant-poc-demo/index.html", "ayaskant-poc-demo/sim.js",
    "ayaskant-flightdeck/index.html", "ayaskant-flightdeck/flight_data.js",
    "kalpa-ayaskant/dashboard.html", "README.md", "LICENSE",
    "docs/RESEARCH_AND_EVIDENCE.md", "docs/EXTERNAL_BENCHMARK_COMPARISON.md", "kalpa-ayaskant/code/REALTIME.md",
    "kalpa-ayaskant/code/GPS_DENIED_VALIDATION.md",
    "kalpa-ayaskant/code/results/flight-integration/MULTI_FLIGHT_EXPLORATORY.md",
    "kalpa-ayaskant/code/results/realtime/REALTIME_BENCHMARK.md",
    "kalpa-ayaskant/code/results/realtime/ROBUSTNESS_SYNTHETIC.md",
    "kalpa-ayaskant/code/results/ess-gate-evaluation/README.md",
    "kalpa-ayaskant/code/results/gnss-ins-guard/README.md",
    "kalpa-ayaskant/code/results/gnss-ins-advisory/README.md",
    "kalpa-ayaskant/code/results/magnetic-crosscheck/README.md",
    "kalpa-ayaskant/code/results/auxiliary-crosscheck/README.md",
    "kalpa-ayaskant/code/results/synthetic/GPS_DENIED_BENCHMARK.md",
    "kalpa-ayaskant/code/results/synthetic/PUBLISHED_BENCHMARK_COMPARISON.md",
    "kalpa-ayaskant/code/results/synthetic/gps_denied_scenario.png",
})
PUBLIC_DIRECTORIES = {"ayaskant-poc-demo/": "ayaskant-poc-demo/index.html",
                      "ayaskant-flightdeck/": "ayaskant-flightdeck/index.html"}
MAP_NAMES = ("Eastern_395", "Eastern_drape", "Perth_800", "Renfrew_555", "Renfrew_drape")
MAX_BODY_BYTES = 32_768


@dataclass(frozen=True)
class ServiceConfig:
    map_name: str = "Perth_800"
    initial_lat: float | None = None
    initial_lon: float | None = None
    token: str | None = None
    allowed_origins: tuple[str, ...] = ()
    max_subscribers: int = 16


class NavigationEngine:
    def __init__(self, config: ServiceConfig, navigator_config: RealtimeConfig):
        self.config = config
        grid, lat, lon, altitude = load_map(DATA_DIR, config.map_name)
        self.amap = AnomalyMap(lat, lon, grid)
        self.altitude = altitude
        self.initial_lat = (config.initial_lat if config.initial_lat is not None
                            else float((lat[0] + lat[-1]) / 2))
        self.initial_lon = (config.initial_lon if config.initial_lon is not None
                            else float((lon[0] + lon[-1]) / 2))
        self.navigator = RealtimeNavigator(
            self.amap, self.initial_lat, self.initial_lon, config.map_name, navigator_config)
        self.token = config.token or secrets.token_urlsafe(32)
        self.lock = threading.RLock()
        self.subscribers: list[queue.Queue[dict[str, Any]]] = []
        self.latest: dict[str, Any] | None = None
        self.started_at = time.time()
        self.updates = 0
        self.last_error: str | None = None
        self._map_png: bytes | None = None

    def map_metadata(self) -> dict[str, Any]:
        return {
            "name": self.config.map_name,
            "available_maps": list(MAP_NAMES),
            "bounds": {
                "south": float(self.amap.lat[0]), "north": float(self.amap.lat[-1]),
                "west": float(self.amap.lon[0]), "east": float(self.amap.lon[-1]),
            },
            "reference_altitude_m": self.altitude,
            "initial_fix": {"latitude_deg": self.initial_lat, "longitude_deg": self.initial_lon},
            "resolution": {"latitude_cells": len(self.amap.lat), "longitude_cells": len(self.amap.lon)},
            "rights": "Third-party map; review LICENSE_COMPLIANCE.md before redistribution.",
        }

    def map_png(self) -> bytes:
        with self.lock:
            if self._map_png is not None:
                return self._map_png
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        low, high = np.percentile(self.amap.val, [1, 99])
        fig, ax = plt.subplots(figsize=(10, 7), dpi=110)
        image = ax.imshow(
            self.amap.val, origin="lower", aspect="auto", cmap="viridis",
            extent=[float(self.amap.lon[0]), float(self.amap.lon[-1]),
                    float(self.amap.lat[0]), float(self.amap.lat[-1])],
            vmin=low, vmax=high,
        )
        ax.set_title(f"{self.config.map_name} · magnetic anomaly (nT)", color="white")
        ax.set_xlabel("Longitude", color="white")
        ax.set_ylabel("Latitude", color="white")
        ax.tick_params(colors="white")
        fig.patch.set_facecolor("#07111d")
        ax.set_facecolor("#07111d")
        cbar = fig.colorbar(image, ax=ax)
        cbar.ax.tick_params(colors="white")
        cbar.set_label("nT", color="white")
        fig.tight_layout()
        output = BytesIO()
        fig.savefig(output, format="png", facecolor=fig.get_facecolor())
        plt.close(fig)
        with self.lock:
            self._map_png = output.getvalue()
        return self._map_png

    def subscribe(self) -> queue.Queue[dict[str, Any]]:
        subscriber: queue.Queue[dict[str, Any]] = queue.Queue(maxsize=64)
        with self.lock:
            if len(self.subscribers) >= self.config.max_subscribers:
                raise RuntimeError("subscriber limit reached")
            self.subscribers.append(subscriber)
        return subscriber

    def unsubscribe(self, subscriber: queue.Queue[dict[str, Any]]) -> None:
        with self.lock:
            if subscriber in self.subscribers:
                self.subscribers.remove(subscriber)

    def broadcast(self, event: dict[str, Any]) -> None:
        with self.lock:
            subscribers = list(self.subscribers)
        for subscriber in subscribers:
            try:
                subscriber.put_nowait(event)
            except queue.Full:
                # A slow display must never block the navigation update path.
                pass

    def process(self, sample: NavigationInput, demo_truth: dict[str, float] | None = None) -> dict[str, Any]:
        with self.lock:
            estimate = self.navigator.update(sample).to_dict()
            self.latest = estimate
            self.updates += 1
            self.last_error = None
            event: dict[str, Any] = {"type": "navigation", "data": estimate}
            if demo_truth is not None:
                event["demo_truth"] = demo_truth
            self.broadcast(event)
            return estimate

    def reset(self) -> None:
        with self.lock:
            self.navigator.reset()
            self.latest = None
            self.updates = 0
            self.last_error = None
            self.broadcast({"type": "reset"})

    def status(self) -> dict[str, Any]:
        with self.lock:
            return {
                "status": "EXPERIMENTAL_ADVISORY",
                "operational_use": False,
                "uptime_s": round(time.time() - self.started_at, 1),
                "updates": self.updates,
                "subscribers": len(self.subscribers),
                "latest": self.latest,
                "last_error": self.last_error,
            }


class DemoController:
    def __init__(self, engine: NavigationEngine):
        self.engine = engine
        self.lock = threading.Lock()
        self.stop_event = threading.Event()
        self.thread: threading.Thread | None = None
        self.running = False
        self.scenario_name = "jamming"
        self.speed = 2.0

    def start(self, scenario: str = "jamming", speed: float = 2.0) -> None:
        if scenario not in ("none", "jamming", "drift", "static"):
            raise ValueError("scenario must be none, jamming, drift or static")
        if not 0.25 <= speed <= 20:
            raise ValueError("speed must be between 0.25 and 20")
        with self.lock:
            if self.running:
                raise ValueError("demo is already running")
            self.engine.reset()
            self.stop_event = threading.Event()
            self.running = True
            self.scenario_name = scenario
            self.speed = speed
            self.thread = threading.Thread(target=self._run, name="ayaskant-demo", daemon=True)
            self.thread.start()

    def stop(self) -> None:
        with self.lock:
            self.stop_event.set()
            self.running = False

    def _run(self) -> None:
        try:
            config = ScenarioConfig(
                duration_s=240.0, sample_rate_hz=1.0, noise_sigma_nt=5.0,
                attack=self.scenario_name, attack_start_s=20.0,
                drift_attack_m_per_min=90.0,
            )
            scenario = SyntheticScenario(
                self.engine.amap, self.engine.initial_lat, self.engine.initial_lon,
                self.engine.altitude, config,
            )
            navigator_config = RealtimeConfig(
                rejuvenation_fraction=0.01, rejuvenation_sigma_m=300.0,
                measurement_sigma_nt=5.0,
            )
            # The demo uses the engine's declared fix and map but a deterministic
            # filter configuration so reset/replay is repeatable.
            with self.engine.lock:
                self.engine.navigator = RealtimeNavigator(
                    self.engine.amap, self.engine.initial_lat, self.engine.initial_lon,
                    self.engine.config.map_name, navigator_config,
                )
            for index in range(scenario.count):
                if self.stop_event.wait(1.0 / self.speed):
                    break
                sample, truth = scenario.sample(index)
                self.engine.process(sample, truth)
            self.engine.broadcast({"type": "demo_complete", "scenario": self.scenario_name})
        except Exception as exc:  # surfaced to the UI; never silently kills the stream
            with self.engine.lock:
                self.engine.last_error = f"{type(exc).__name__}: {exc}"
            self.engine.broadcast({"type": "demo_error", "message": self.engine.last_error})
        finally:
            with self.lock:
                self.running = False


class AyaskantHTTPServer(ThreadingHTTPServer):
    daemon_threads = True
    allow_reuse_address = True

    def __init__(self, address, engine: NavigationEngine):
        self.engine = engine
        self.demo = DemoController(engine)
        super().__init__(address, AyaskantHandler)


class AyaskantHandler(BaseHTTPRequestHandler):
    server: AyaskantHTTPServer
    protocol_version = "HTTP/1.1"
    server_version = "AyaskantExperimental/1.0"

    def log_message(self, fmt: str, *args) -> None:
        print(f"{self.address_string()} - {fmt % args}", flush=True)

    def _origin(self) -> str:
        return self.headers.get("Origin", "")

    def _same_origin(self) -> bool:
        origin = self._origin()
        if not origin:
            return True
        from urllib.parse import urlparse
        return urlparse(origin).netloc == self.headers.get("Host")

    def _cors_allowed(self) -> bool:
        return self._same_origin() or self._origin() in self.server.engine.config.allowed_origins

    def _headers(self, status: int, content_type: str, extra: dict[str, str] | None = None,
                 content_length: int | None = None) -> None:
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header("Cross-Origin-Resource-Policy", "same-origin")
        if content_length is not None:
            self.send_header("Content-Length", str(content_length))
        if self._cors_allowed() and self._origin():
            self.send_header("Access-Control-Allow-Origin", self._origin())
            self.send_header("Vary", "Origin")
        for key, value in (extra or {}).items():
            self.send_header(key, value)
        self.end_headers()

    def _json(self, status: int, data: Any) -> None:
        body = (json.dumps(data, allow_nan=False) + "\n").encode("utf-8")
        self._headers(status, "application/json; charset=utf-8", content_length=len(body))
        self.wfile.write(body)

    def _authorized(self, query: dict[str, list[str]]) -> bool:
        supplied = self.headers.get("X-Ayaskant-Token", "")
        if not supplied and "token" in query:
            supplied = query["token"][0]
        return bool(supplied) and secrets.compare_digest(supplied, self.server.engine.token)

    def _require_auth(self, query: dict[str, list[str]]) -> bool:
        if self._authorized(query):
            return True
        self._json(HTTPStatus.UNAUTHORIZED, {"error": "valid X-Ayaskant-Token required"})
        return False

    def _read_json(self) -> dict[str, Any]:
        try:
            length = int(self.headers.get("Content-Length", "0"))
        except ValueError as exc:
            raise ValueError("invalid Content-Length") from exc
        if length <= 0 or length > MAX_BODY_BYTES:
            raise ValueError(f"JSON body must be between 1 and {MAX_BODY_BYTES} bytes")
        try:
            value = json.loads(self.rfile.read(length))
        except (json.JSONDecodeError, UnicodeDecodeError) as exc:
            raise ValueError("request body is not valid JSON") from exc
        if not isinstance(value, dict):
            raise ValueError("request body must be a JSON object")
        return value

    @staticmethod
    def _navigation_input(payload: dict[str, Any]) -> NavigationInput:
        required = (
            "timestamp_s", "ins_lat_deg", "ins_lon_deg", "altitude_m",
            "velocity_north_mps", "velocity_east_mps", "raw_total_nt",
        )
        missing = [key for key in required if key not in payload]
        if missing:
            raise ValueError(f"missing required fields: {', '.join(missing)}")
        gnss_payload = payload.get("gnss")
        gnss = None
        if gnss_payload is not None:
            if not isinstance(gnss_payload, dict):
                raise ValueError("gnss must be an object or null")
            try:
                gnss = GnssFix(
                    lat_deg=float(gnss_payload["lat_deg"]),
                    lon_deg=float(gnss_payload["lon_deg"]),
                    altitude_m=gnss_payload.get("altitude_m"),
                    age_s=float(gnss_payload.get("age_s", 0.0)),
                )
            except KeyError as exc:
                raise ValueError(f"gnss missing field: {exc.args[0]}") from exc
        return NavigationInput(
            timestamp_s=float(payload["timestamp_s"]),
            ins_lat_deg=float(payload["ins_lat_deg"]),
            ins_lon_deg=float(payload["ins_lon_deg"]),
            altitude_m=float(payload["altitude_m"]),
            velocity_north_mps=float(payload["velocity_north_mps"]),
            velocity_east_mps=float(payload["velocity_east_mps"]),
            raw_total_nt=float(payload["raw_total_nt"]),
            diurnal_nt=float(payload.get("diurnal_nt", 0.0)),
            gnss=gnss,
        )

    def do_OPTIONS(self) -> None:
        if not self._cors_allowed():
            self._json(HTTPStatus.FORBIDDEN, {"error": "origin not allowed"})
            return
        self._headers(HTTPStatus.NO_CONTENT, "text/plain", {
            "Access-Control-Allow-Methods": "GET, POST, OPTIONS",
            "Access-Control-Allow-Headers": "Content-Type, X-Ayaskant-Token",
            "Access-Control-Max-Age": "600",
        })

    def do_GET(self) -> None:
        parsed = urlparse(self.path)
        query = parse_qs(parsed.query)
        try:
            if parsed.path == "/api/health":
                self._json(HTTPStatus.OK, {
                    "status": "ok", "service": "ayaskant-experimental",
                    "operational_use": False, "map": self.server.engine.config.map_name,
                    "utc": datetime.utcnow().isoformat() + "Z",
                })
                return
            if parsed.path == "/api/session":
                # Never disclose the token cross-origin, even when an operator
                # has explicitly allowed another origin for telemetry.
                fetch_site = self.headers.get("Sec-Fetch-Site", "")
                if not self._same_origin() or fetch_site not in ("", "same-origin", "none"):
                    self._json(HTTPStatus.FORBIDDEN, {"error": "session bootstrap must be same-origin"})
                    return
                self._json(HTTPStatus.OK, {
                    "token": self.server.engine.token,
                    "map": self.server.engine.map_metadata(),
                    "experimental": True, "operational_use": False,
                })
                return
            if parsed.path == "/api/maps":
                if not self._require_auth(query):
                    return
                self._json(HTTPStatus.OK, self.server.engine.map_metadata())
                return
            if parsed.path == "/api/status":
                if not self._require_auth(query):
                    return
                self._json(HTTPStatus.OK, self.server.engine.status())
                return
            if parsed.path == "/api/map.png":
                if not self._require_auth(query):
                    return
                body = self.server.engine.map_png()
                self._headers(HTTPStatus.OK, "image/png", content_length=len(body))
                self.wfile.write(body)
                return
            if parsed.path == "/api/stream":
                if not self._require_auth(query):
                    return
                self._stream()
                return
            self._static(parsed.path)
        except BrokenPipeError:
            return
        except Exception as exc:
            self._json(HTTPStatus.INTERNAL_SERVER_ERROR, {"error": f"{type(exc).__name__}: {exc}"})

    def _stream(self) -> None:
        subscriber = self.server.engine.subscribe()
        self._headers(HTTPStatus.OK, "text/event-stream", {
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        })
        try:
            self.wfile.write(b": connected\n\n")
            self.wfile.flush()
            while True:
                try:
                    event = subscriber.get(timeout=15.0)
                except queue.Empty:
                    self.wfile.write(b": heartbeat\n\n")
                    self.wfile.flush()
                    continue
                payload = json.dumps(event, allow_nan=False)
                self.wfile.write(f"event: message\ndata: {payload}\n\n".encode("utf-8"))
                self.wfile.flush()
        except (BrokenPipeError, ConnectionResetError):
            pass
        finally:
            self.server.engine.unsubscribe(subscriber)

    def _static(self, path: str) -> None:
        relative = "index.html" if path in ("", "/") else path.lstrip("/")
        relative = PUBLIC_DIRECTORIES.get(relative, relative)
        if relative in PUBLIC_PROJECT_FILES:
            target = (PROJECT_DIR / relative).resolve()
            allowed_root = PROJECT_DIR.resolve()
        else:
            if relative.startswith("pilot-console/"):
                relative = relative[len("pilot-console/"):] or "index.html"
            target = (CONSOLE_DIR / relative).resolve()
            allowed_root = CONSOLE_DIR.resolve()
        if allowed_root not in target.parents or not target.is_file():
            self._json(HTTPStatus.NOT_FOUND, {"error": "not found"})
            return
        body = target.read_bytes()
        content_type = mimetypes.guess_type(target.name)[0] or "application/octet-stream"
        if content_type.startswith("text/") or content_type in ("application/javascript", "application/json"):
            content_type += "; charset=utf-8"
        self._headers(HTTPStatus.OK, content_type, content_length=len(body))
        self.wfile.write(body)

    def do_POST(self) -> None:
        parsed = urlparse(self.path)
        query = parse_qs(parsed.query)
        if not self._cors_allowed():
            self._json(HTTPStatus.FORBIDDEN, {"error": "origin not allowed"})
            return
        if not self._require_auth(query):
            return
        try:
            payload = self._read_json()
            if parsed.path == "/api/telemetry":
                estimate = self.server.engine.process(self._navigation_input(payload))
                self._json(HTTPStatus.OK, estimate)
            elif parsed.path == "/api/demo":
                action = payload.get("action")
                if action == "start":
                    self.server.demo.start(
                        scenario=str(payload.get("scenario", "jamming")),
                        speed=float(payload.get("speed", 2.0)),
                    )
                    self._json(HTTPStatus.ACCEPTED, {"running": True})
                elif action == "stop":
                    self.server.demo.stop()
                    self._json(HTTPStatus.OK, {"running": False})
                else:
                    raise ValueError("demo action must be start or stop")
            elif parsed.path == "/api/reset":
                self.server.demo.stop()
                self.server.engine.reset()
                self._json(HTTPStatus.OK, {"reset": True})
            else:
                self._json(HTTPStatus.NOT_FOUND, {"error": "not found"})
        except (ValueError, TypeError, KeyError) as exc:
            self._json(HTTPStatus.BAD_REQUEST, {"error": str(exc)})
        except Exception as exc:
            self._json(HTTPStatus.INTERNAL_SERVER_ERROR, {"error": f"{type(exc).__name__}: {exc}"})


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8000)
    parser.add_argument("--map", choices=MAP_NAMES, default="Perth_800")
    parser.add_argument("--initial-lat", type=float)
    parser.add_argument("--initial-lon", type=float)
    parser.add_argument("--token", help="optional operator token; a random one is generated by default")
    parser.add_argument("--allowed-origin", action="append", default=[],
                        help="explicit cross-origin allowed origin; repeatable")
    parser.add_argument("--measurement-sigma-nt", type=float, default=8.0)
    parser.add_argument("--reference-year", type=float, default=2020.5,
                        help="decimal year of the magnetic observations for IGRF correction")
    args = parser.parse_args(argv)
    if (args.initial_lat is None) != (args.initial_lon is None):
        parser.error("--initial-lat and --initial-lon must be supplied together")
    if not 1900 <= args.reference_year <= 2035:
        parser.error("--reference-year must be between 1900 and 2035")
    service_config = ServiceConfig(
        map_name=args.map, initial_lat=args.initial_lat, initial_lon=args.initial_lon,
        token=args.token, allowed_origins=tuple(args.allowed_origin),
    )
    navigator_config = RealtimeConfig(
        measurement_sigma_nt=args.measurement_sigma_nt,
        reference_year_decimal=args.reference_year,
    )
    engine = NavigationEngine(service_config, navigator_config)
    server = AyaskantHTTPServer((args.host, args.port), engine)
    print(f"Ayaskant experimental advisory service: http://{args.host}:{args.port}", flush=True)
    print("NOT FOR OPERATIONAL AIRCRAFT NAVIGATION", flush=True)
    if not args.token:
        print("A random API token is issued by same-origin GET /api/session", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.demo.stop()
        server.server_close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
