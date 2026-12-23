"""Replay a number-confidence cutoff without rerunning Whisper."""
import argparse
from collections import Counter
import json
from pathlib import Path

from bench import cases, tokens


def proposal(words, group):
    pairs = [(token, prob) for word, prob in words for token in tokens(word)]
    if group == "meeting":
        numbers = [pair for pair in pairs if pair[0].isdigit()]
        if len(numbers) != 1:
            return None
    else:
        numbers = [a for a, b in zip(pairs, pairs[1:])
                   if a[0].isdigit() and b[0] in ("unit", "units")]
        if not numbers:
            return None
    value, prob = numbers[-1]
    return int(value), prob


def labels():
    refs = json.loads(Path("meeting/references.json").read_text())
    for key, row in refs.items():
        number, = [int(t) for t in tokens(row["text"]) if t.isdigit()]
        yield f"meeting/{key}.wav", number
    for key, label, _ in cases():
        if key.startswith("synthetic/"):
            yield key, label


def classify(result, expected, cutoff):
    if result is None:
        return "missing"
    value, probability = result
    outcome = "correct" if value == expected else "wrong"
    return "review_" + outcome if probability < cutoff else outcome


def evaluate(run, cutoff, verbose=False):
    counts = {"meeting": Counter(), "synthetic": Counter()}
    for key, expected in labels():
        group = key.split("/")[0]
        result = proposal(run[key], group)
        state = classify(result, expected, cutoff)
        counts[group][state] += 1
        if verbose:
            print(key, expected, result, state, "".join(w for w, _ in run[key]))
    return counts


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cutoff", type=float, default=0.80)
    parser.add_argument("-v", action="store_true")
    args = parser.parse_args()
    if not 0 <= args.cutoff <= 1:
        parser.error("cutoff must be between 0 and 1")
    print(f"Cutoff {args.cutoff:g} | accepted decisions, missing numbers and review candidates")
    for path in sorted(Path("confidence").glob("*.json")):
        print(path.stem)
        for group, c in evaluate(json.loads(path.read_text()), args.cutoff, args.v).items():
            print(f"  {group:10} correct {c['correct']}  wrong {c['wrong']}  "
                  f"missing {c['missing']}  review {c['review_wrong']} wrong + "
                  f"{c['review_correct']} correct")
