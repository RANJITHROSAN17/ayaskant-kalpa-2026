"""Guard rails for the recorded-flight integration entry point."""
import importlib.util
from pathlib import Path
import tempfile
import unittest
from types import SimpleNamespace

@unittest.skipUnless(importlib.util.find_spec('h5py'), 'optional h5py is not installed')
class PublicFlightSafetyTests(unittest.TestCase):
    def test_input_file_cannot_be_overwritten(self):
        from evaluate_public_flight_exploratory import run
        with tempfile.TemporaryDirectory() as directory:
            flight = Path(directory) / 'flight.h5'
            flight.write_bytes(b'original')
            with self.assertRaisesRegex(ValueError, 'overwrite'):
                run(flight, flight)
            self.assertEqual(flight.read_bytes(), b'original')

    def test_wrong_input_checksum_is_rejected(self):
        from evaluate_public_flight_exploratory import run
        with tempfile.TemporaryDirectory() as directory:
            flight = Path(directory) / 'flight.h5'
            flight.write_bytes(b'not the source file')
            output = Path(directory) / 'report.json'
            with self.assertRaisesRegex(ValueError, 'checksum'):
                run(flight, output)
            self.assertFalse(output.exists())

@unittest.skipUnless(importlib.util.find_spec('h5py'), 'optional h5py is not installed')
class DiagnosticSummaryTests(unittest.TestCase):
    def test_reason_counts_overlap_and_first_latch(self):
        from evaluate_public_flight_exploratory import summarize_diagnostics
        estimates = [
            SimpleNamespace(source='INS', reasons=['warmup', 'warmup'], timestamp_s=0, magnetic_disagreement_alarm=False, pre_resampling_effective_sample_size=30., particles_resampled=True),
            SimpleNamespace(source='MAGNETIC', reasons=['notice'], timestamp_s=1, magnetic_disagreement_alarm=False, pre_resampling_effective_sample_size=None, particles_resampled=False),
            SimpleNamespace(source='INS', reasons=['notice', 'latched'], timestamp_s=2, magnetic_disagreement_alarm=True, pre_resampling_effective_sample_size=40., particles_resampled=False),
        ]
        result = summarize_diagnostics(estimates, [1, 5, 3])
        self.assertEqual(result['reason_sample_counts'], {'latched': 1, 'notice': 2, 'warmup': 1})
        self.assertEqual(result['first_magnetic_disagreement_latch_s'], 2)
        self.assertEqual(result['resampled_samples'], 1)
        self.assertEqual(result['pre_resampling_ess'], {'samples': 2, 'min': 30., 'median': 35.})
        self.assertEqual(result['magnetic_disagreement_latched_samples'], 1)
        self.assertEqual(result['errors_by_output_source']['INS']['median_m'], 2)
        self.assertEqual(result['errors_by_output_source']['MAGNETIC']['samples'], 1)

    def test_reject_empty_mismatch_and_nonfinite(self):
        from evaluate_public_flight_exploratory import summarize_diagnostics
        item = SimpleNamespace(source='INS', reasons=[], timestamp_s=0, magnetic_disagreement_alarm=False, pre_resampling_effective_sample_size=30., particles_resampled=True)
        for estimates, errors in [([], []), ([item], []), ([item], [float('nan')])]:
            with self.subTest(estimates=estimates, errors=errors):
                with self.assertRaises(ValueError):
                    summarize_diagnostics(estimates, errors)

if __name__ == '__main__':
    unittest.main()
