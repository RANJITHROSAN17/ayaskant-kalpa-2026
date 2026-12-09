import csv
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import numpy as np
import evaluate_realtime_flight as evaluation
from src.magnav import AnomalyMap
from src.scenario import ScenarioConfig, SyntheticScenario

class FlightEvaluationTests(unittest.TestCase):
    def test_reference_withheld_and_gnss_columns_ignored(self):
        axis = np.linspace(44.7, 44.8, 21); lon = np.linspace(-76.1, -76.0, 21)
        grid = np.add.outer(np.arange(21), np.arange(21)).astype(float)
        scenario = SyntheticScenario(AnomalyMap(axis, lon, grid), 44.75, -76.05, 800, ScenarioConfig(duration_s=10, attack='none'))
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp); telemetry = root / 'telemetry.csv'; truth = root / 'reference.csv'; out = root / 'report.json'
            rows, refs = [], []
            for i in range(scenario.count):
                sample, actual = scenario.sample(i)
                row = {key: getattr(sample, key) for key in evaluation.COLUMNS}
                row['gnss_latitude_deg'] = 88.0
                rows.append(row)
                refs.append({'timestamp_s': sample.timestamp_s, 'latitude_deg': actual['latitude_deg'], 'longitude_deg': actual['longitude_deg']})
            def write(path, data):
                with path.open('w', newline='') as f:
                    writer = csv.DictWriter(f, fieldnames=data[0]); writer.writeheader(); writer.writerows(data)
            write(telemetry, rows); write(truth, refs)
            with patch.object(evaluation, 'load_map', return_value=(grid, axis, lon, 800)):
                report = evaluation.evaluate(telemetry, truth, out, 'Perth_800', 44.75, -76.05, 2020.5)
            self.assertEqual(report['samples'], len(rows))
            self.assertNotIn('GNSS', report['source_counts'])
            self.assertTrue(all(e['gnss_latitude_deg'] is None for e in report['estimates']))
            self.assertEqual(json.loads(out.read_text())['navigator_gnss_input'], 'withheld for all samples')
            refs[1]['timestamp_s'] += .1; write(truth, refs)
            with patch.object(evaluation, 'load_map', return_value=(grid, axis, lon, 800)):
                with self.assertRaisesRegex(ValueError, 'timestamps'):
                    evaluation.evaluate(telemetry, truth, root / 'bad.json', 'Perth_800', 44.75, -76.05, 2020.5)
            self.assertFalse((root / 'bad.json').exists())

    def test_rejects_output_overwrite(self):
        with self.assertRaisesRegex(ValueError, 'overwrite'):
            evaluation.evaluate('a.csv', 'b.csv', 'a.csv', 'Perth_800', 44.75, -76.05, 2020.5)
