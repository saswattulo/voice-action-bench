import json
from pathlib import Path
import unittest
import wave

from bench import quantity
from review import classify, evaluate, labels, proposal


class ReviewTests(unittest.TestCase):
    def test_boundary_and_missing(self):
        self.assertEqual(classify(None, 15, .8), "missing")
        self.assertEqual(classify((15, .8), 15, .8), "correct")
        self.assertEqual(classify((50, .79), 15, .8), "review_wrong")
        self.assertEqual(classify((15, .79), 15, .8), "review_correct")

    def test_one_meeting_number(self):
        self.assertEqual(proposal([("two", .9), ("weeks", .3)], "meeting"), (2, .9))
        self.assertIsNone(proposal([("two", .9), ("three", .8)], "meeting"))
        self.assertIsNone(proposal([], "meeting"))

    def test_corrected_quantity_uses_final_score(self):
        words = [("15", .95), (" units,", .7), (" sorry", .5),
                 (" fifty", .3), (" units", .99)]
        self.assertEqual(proposal(words, "synthetic"), (50, .3))

    def test_references_and_cache(self):
        expected = dict(labels())
        self.assertEqual(len(expected), 32)
        for key in expected:
            with wave.open(key) as clip:
                self.assertGreater(clip.getnframes(), 0)
        self.assertEqual({p.stem for p in Path("confidence").glob("*.json")},
                         {"tiny", "small", "ami-ct2"})
        for path in Path("confidence").glob("*.json"):
            run = json.loads(path.read_text())
            self.assertEqual(set(run), set(expected))
            for key, words in run.items():
                self.assertTrue(all(0 <= p <= 1 for _, p in words))
                if key.startswith("synthetic/"):
                    result = proposal(words, "synthetic")
                    self.assertEqual(result and result[0],
                                     quantity("".join(w for w, _ in words), "synthetic"))
            for counts in evaluate(run, 0).values():
                self.assertFalse(any(name.startswith("review") for name in counts))
