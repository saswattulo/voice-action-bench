"""Replay note 08 with the public AMI checkpoint, without inference."""
import json
from pathlib import Path

from review import classify, labels, proposal
from stress import runs

if __name__ == "__main__":
    key = "synthetic/08.wav"
    expected = dict(labels())[key]
    print(f"Expected {expected} units. Review cutoff 0.80.")
    for condition, path in runs("ami-ct2"):
        words = json.loads(path.read_text())[key]
        result = proposal(words, "synthetic")
        state = classify(result, expected, .80)
        print(condition, state, result, "".join(word for word, _ in words))
