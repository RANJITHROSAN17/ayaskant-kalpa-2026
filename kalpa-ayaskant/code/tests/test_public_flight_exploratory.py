"""Guard rails for the recorded-flight integration entry point."""
import importlib.util
from pathlib import Path
import tempfile
import unittest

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

if __name__ == '__main__':
    unittest.main()
