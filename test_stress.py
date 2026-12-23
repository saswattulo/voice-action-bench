import json
import unittest

from mix import mix
from review import evaluate, labels
from stress import MODELS, runs

try:
    import numpy as np
except ImportError:
    np = None


class StressTests(unittest.TestCase):
    @unittest.skipIf(np is None, "install inference dependencies for waveform tests")
    def test_snr_offset_and_peak(self):
        speech = np.array([1., -1., 1., -1.])
        rain = np.array([1., -1., -1., 1.])
        for db in (0, 10):
            audio = mix(speech, rain, db, 1)
            self.assertTrue(np.allclose(audio, mix(speech, rain, db, 1)))
            self.assertLessEqual(np.abs(audio).max(), 1)
            # Orthogonal inputs allow recovery of both gains after peak scaling.
            ratio = (speech @ audio) / (np.roll(rain, -1) @ audio)
            self.assertAlmostEqual(20 * np.log10(ratio), db, places=4)
        with self.assertRaises(ValueError):
            mix(speech, rain * 0, 0, 0)

    def test_matched_runs(self):
        for model in MODELS:
            for _, path in runs(model):
                data = json.loads(path.read_text())
                self.assertEqual(set(data), set(dict(labels())))
                for words in data.values():
                    self.assertTrue(all(0 <= p <= 1 for _, p in words))
                raw = evaluate(data, 0)
                for group, c in evaluate(data, .8).items():
                    self.assertEqual(c["missing"], raw[group]["missing"])
                    for state in ("wrong", "correct"):
                        self.assertEqual(c[state] + c["review_" + state], raw[group][state])
