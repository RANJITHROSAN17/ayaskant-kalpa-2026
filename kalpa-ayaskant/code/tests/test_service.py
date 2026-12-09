"""HTTP contract and security smoke tests for the live advisory service."""
from __future__ import annotations

import json
import threading
import unittest
from urllib.error import HTTPError
from urllib.request import Request, urlopen

from service import AyaskantHTTPServer, NavigationEngine, ServiceConfig
from src.realtime import RealtimeConfig


class ServiceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.engine = NavigationEngine(ServiceConfig(token="test-token"), RealtimeConfig())
        cls.server = AyaskantHTTPServer(("127.0.0.1", 0), cls.engine)
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()
        cls.base = f"http://127.0.0.1:{cls.server.server_address[1]}"

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join(timeout=3)

    def request(self, path, method="GET", body=None, headers=None):
        request = Request(self.base + path, method=method, headers=headers or {},
                          data=json.dumps(body).encode() if body is not None else None)
        try:
            with urlopen(request, timeout=5) as response:
                return response.status, response.read(), response.headers
        except HTTPError as error:
            return error.code, error.read(), error.headers

    def test_health_is_public_and_marks_non_operational(self):
        status, body, _ = self.request("/api/health")
        data = json.loads(body)
        self.assertEqual(status, 200)
        self.assertFalse(data["operational_use"])

    def test_random_session_bootstrap_and_authentication(self):
        status, body, _ = self.request("/api/session")
        self.assertEqual(status, 200)
        token = json.loads(body)["token"]
        self.assertEqual(token, "test-token")
        status, _, _ = self.request("/api/status")
        self.assertEqual(status, 401)
        status, body, _ = self.request("/api/status", headers={"X-Ayaskant-Token": token})
        self.assertEqual(status, 200)
        self.assertEqual(json.loads(body)["updates"], 0)

    def test_cross_origin_session_bootstrap_is_forbidden(self):
        status, _, headers = self.request(
            "/api/session", headers={"Origin": "https://untrusted.example"})
        self.assertEqual(status, 403)
        self.assertIsNone(headers.get("Access-Control-Allow-Origin"))

    def test_static_console_and_invalid_telemetry_contract(self):
        status, body, _ = self.request("/")
        self.assertEqual(status, 200)
        self.assertIn(b"Ayaskant", body)
        headers = {"X-Ayaskant-Token": "test-token", "Content-Type": "application/json"}
        status, body, _ = self.request("/api/telemetry", "POST", {}, headers)
        self.assertEqual(status, 400)
        self.assertIn("missing required fields", json.loads(body)["error"])

    def test_public_results_navigation_and_no_repository_exposure(self):
        for path in ("/ayaskant-comparison.html", "/assets/results-strip.css",
                     "/pilot-console/", "/hub.html", "/ayaskant-poc-demo/",
                     "/kalpa-ayaskant/code/results/flight-integration/MULTI_FLIGHT_EXPLORATORY.md"):
            status, _, _ = self.request(path)
            self.assertEqual(status, 200, path)
        for path in ("/kalpa-ayaskant/code/service.py", "/.git/config", "/google_drive/Flt2005_train.h5", "/../README.md"):
            status, _, _ = self.request(path)
            self.assertEqual(status, 404, path)

    def test_valid_telemetry_produces_experimental_estimate(self):
        payload = {
            "timestamp_s": 0.0,
            "ins_lat_deg": self.engine.initial_lat,
            "ins_lon_deg": self.engine.initial_lon,
            "altitude_m": self.engine.altitude,
            "velocity_north_mps": 30.0,
            "velocity_east_mps": 5.0,
            "raw_total_nt": 50000.0,
            "diurnal_nt": 0.0,
            "gnss": None,
        }
        headers = {"X-Ayaskant-Token": "test-token", "Content-Type": "application/json"}
        status, body, _ = self.request("/api/telemetry", "POST", payload, headers)
        self.assertEqual(status, 200)
        estimate = json.loads(body)
        self.assertEqual(estimate["source"], "INS")
        self.assertFalse(estimate["operational_use"])
        self.assertTrue(estimate["real_time"])


if __name__ == "__main__":
    unittest.main()
