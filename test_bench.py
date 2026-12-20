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

    def test_paired_baselines(self):
        from contextlib import redirect_stdout
        from io import StringIO
        from compare import compare

        tiny, small = [json.loads(Path(name).read_text()) for name in ("tiny.json", "small.json")]
        with redirect_stdout(StringIO()) as output:
            changes = compare(tiny, small, "synthetic")
        self.assertEqual(sum(changes.values()), 12)
        self.assertEqual(changes["correct", "wrong"], 2)
        self.assertEqual(changes["wrong", "correct"], 3)
        self.assertIn("15 -> 50 | word edits 5 -> 4", output.getvalue())

    def test_identical_runs(self):
        from compare import compare

        run = json.loads(Path("small.json").read_text())
        counts = compare(run, run, "human")
        self.assertEqual(sum(counts.values()), 27)
        self.assertTrue(all(old == new for old, new in counts))

    def test_tokenizer_metadata(self):
        from tempfile import TemporaryDirectory
        from convert_ami import adapt_config

        with TemporaryDirectory() as folder:
            path = Path(folder) / "tokenizer_config.json"
            path.write_text('{"extra_special_tokens":["a","b"],"other":3}')
            adapt_config(path)
            adapt_config(path)
            self.assertEqual(json.loads(path.read_text()),
                             {"additional_special_tokens": ["a", "b"], "other": 3})
