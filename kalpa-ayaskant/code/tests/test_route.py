"""Route availability tests."""
import unittest

import numpy as np

from src.route import RouteAnalysisConfig, analyze_route, route_geojson


class RouteAnalysisTests(unittest.TestCase):
    def test_route_report_marks_flat_map_degraded(self):
        lat = np.linspace(-0.01, 0.01, 11)
        lon = np.linspace(-0.01, 0.01, 11)
        from src.magnav import AnomalyMap
        amap = AnomalyMap(lat, lon, np.ones((11, 11)))
        result = analyze_route(amap, lat, lon)
        self.assertEqual(result["status"], "DEGRADED_CORRIDOR")
        self.assertEqual(result["available_fraction"], 0.0)
        self.assertFalse(result["operational_use"])
        geojson = route_geojson(result)
        self.assertEqual(geojson["type"], "FeatureCollection")
        self.assertEqual(len(geojson["features"]), 12)

    def test_structured_map_can_be_available(self):
        lat = np.linspace(-0.05, 0.05, 101)
        lon = np.linspace(-0.05, 0.05, 101)
        yy, xx = np.meshgrid(lat, lon, indexing="ij")
        values = 100 * np.sin(yy * 4000) * np.cos(lon * 4000)
        from src.magnav import AnomalyMap
        result = analyze_route(AnomalyMap(lat, lon, values), lat[::10], lon[::10])
        self.assertEqual(result["status"], "POTENTIALLY_AVAILABLE")
        self.assertGreater(result["route_distance_m"], 10_000)
        self.assertGreater(result["points"][-1]["distance_from_start_m"],
                           result["points"][0]["distance_from_start_m"])

    def test_misaligned_route_is_rejected(self):
        from src.magnav import AnomalyMap
        amap = AnomalyMap(np.array([0.0, 1.0]), np.array([0.0, 1.0]), np.ones((2, 2)))
        with self.assertRaises(ValueError):
            analyze_route(amap, np.array([0.1, 0.2]), np.array([0.1]))


if __name__ == "__main__":
    unittest.main()
