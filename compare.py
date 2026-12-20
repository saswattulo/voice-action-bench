"""Show which actions changed between two cached runs."""
import argparse
import json
from collections import Counter
from pathlib import Path

from bench import cases, decide, distance, tokens


def outcome(value, expected):
    if value is None:
        return "abstain"
    return "correct" if value == expected else "wrong"


def compare(before, after, group, review=False):
    transitions = Counter()
    for key, expected, reference in cases():
        if not key.startswith(group + "/"):
            continue
        pair = [run["texts"][key] for run in (before, after)]
        values = [decide(text, group, review) for text in pair]
        states = tuple(outcome(value, expected) for value in values)
        transitions[states] += 1
        if values[0] != values[1]:
            edits = [distance(tokens(reference), tokens(text)) for text in pair]
            print(f"  {key} expected {expected} | {values[0]} -> {values[1]} "
                  f"| word edits {edits[0]} -> {edits[1]}")
    return transitions


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("before", type=Path)
    parser.add_argument("after", type=Path)
    parser.add_argument("--review", action="store_true")
    args = parser.parse_args()
    runs = [json.loads(path.read_text()) for path in (args.before, args.after)]
    print(runs[0]["model"], "->", runs[1]["model"])
    for group in ("human", "synthetic"):
        print(group)
        counts = compare(*runs, group, args.review)
        for (old, new), count in sorted(counts.items()):
            print(f"  {old:8} -> {new:8} {count}")
