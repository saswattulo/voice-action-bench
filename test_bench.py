import json
import unittest
import wave
from pathlib import Path
from bench import cases, decide, distance, quantity, tokens


class Benchmark(unittest.TestCase):
    def test_references(self):
        rows = list(cases())
        self.assertEqual(len(rows), 39)
        for key, label, ref in rows:
            with wave.open(key) as wav:
                self.assertGreater(wav.getnframes(), 0)
            self.assertEqual(quantity(ref, key.split("/")[0]), label, key)

    def test_runs(self):
        for path in Path(".").glob("*.json"):
            self.assertEqual(set(json.loads(path.read_text())["texts"]), {r[0] for r in cases()})

    def test_abstention(self):
        self.assertIsNone(quantity("call on the 15th", "synthetic"))
        self.assertIsNone(quantity("three or four", "human"))

    def test_edits(self):
        self.assertEqual(distance(tokens("Fifteen units."), tokens("15 units")), 0)
        self.assertEqual(distance(tokens("fifteen units"), tokens("50 units")), 1)
        self.assertEqual(distance([], ["one"]), 1)
        self.assertEqual(distance(["one"], []), 1)

    def test_review(self):
        text = "50 units, sorry, 15 units"
        self.assertEqual(decide(text, "synthetic", False), 15)
        self.assertIsNone(decide(text, "synthetic", True))
