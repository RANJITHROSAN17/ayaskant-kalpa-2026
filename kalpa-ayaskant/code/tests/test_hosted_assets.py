"""Validate the static GitHub Pages replay bundle."""
import json
from pathlib import Path
import unittest


class HostedAssetTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.asset_dir = Path(__file__).resolve().parents[3] / "pilot-console" / "assets"
        cls.manifest = json.loads((cls.asset_dir / "replay-manifest.json").read_text())

    def test_manifest_is_explicitly_non_operational(self):
        self.assertFalse(self.manifest["live_telemetry"])
        self.assertFalse(self.manifest["operational_use"])
        self.assertEqual(self.manifest["navigator"], "src/realtime.py")
        self.assertTrue((self.asset_dir / self.manifest["map_image"]).is_file())

    def test_research_explorer_data_is_synthetic_and_paired(self):
        data = json.loads((self.asset_dir / "robustness-comparison.json").read_text())
        self.assertEqual(data["status"], "synthetic_not_independent_validation")
        key = lambda row: (row["case"], row["seed"])
        self.assertEqual(sorted(map(key, data["before"])), sorted(map(key, data["after"])))
        self.assertEqual(len(data["after"]), 24)
        self.assertTrue((self.asset_dir / "robustness-summary.txt").exists())

    def test_all_advertised_scenarios_have_complete_replays(self):
        ids = {scenario["id"] for scenario in self.manifest["scenarios"]}
        self.assertEqual(ids, {"jamming", "drift", "static", "none"})
        for scenario in self.manifest["scenarios"]:
            replay = json.loads((self.asset_dir / scenario["file"]).read_text())
            self.assertEqual(replay["scenario"], scenario["id"])
            self.assertEqual(len(replay["samples"]), 240)
            self.assertFalse(replay["live_telemetry"])
            self.assertFalse(replay["operational_use"])
            first = replay["samples"][0]
            last = replay["samples"][-1]
            self.assertTrue(first["estimate"]["real_time"])
            self.assertIsNone(first["estimate"]["gps_denied_after_initial_fix"])
            self.assertIn("explicit_gnss_received_after_initial_update", last["estimate"])
            self.assertIn("gnss_ins_advisory_conflict", last["estimate"])
            self.assertIn("pre_resampling_effective_sample_size", last["estimate"])
            self.assertIn("magnetic_disagreement_alarm", last["estimate"])
            self.assertIn("latitude_deg", first["truth"])
            self.assertIn(last["estimate"]["source"], {"GNSS", "MAGNETIC", "INS"})


if __name__ == "__main__":
    unittest.main()
