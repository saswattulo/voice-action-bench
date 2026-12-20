"""Score cached transcripts with Python's standard library."""
import argparse
import csv
import json
import re
from pathlib import Path

WORDS = "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split()
NUM = {word: str(i) for i, word in enumerate(WORDS)}
NUM.update(dict(zip("twenty thirty forty fifty sixty seventy eighty ninety".split(), map(str, range(20,100,10)))))


def tokens(text):
    return [NUM.get(w, w) for w in re.findall(r"[a-z]+|[0-9]+", text.lower())]


def quantity(text, group):
    words = tokens(text)
    if group == "human":
        return int(words[0]) if len(words) == 1 and words[0].isdigit() else None
    matches = [int(a) for a, b in zip(words, words[1:]) if a.isdigit() and b in ("unit", "units")]
    return matches[-1] if matches else None


def distance(ref, hyp):
    row = list(range(len(hyp) + 1))
    for i, a in enumerate(ref, 1):
        prev, row = row, [i]
        for j, b in enumerate(hyp, 1):
            row.append(min(prev[j]+1, row[-1]+1, prev[j-1]+(a != b)))
    return row[-1]


def cases():
    for path in sorted(Path("human").glob("*.wav")):
        digit = int(path.name[0])
        yield path.as_posix(), digit, WORDS[digit]
    with open("notes.csv") as stream:
        for item in csv.DictReader(stream):
            yield f"synthetic/{item['id']}.wav", int(item["quantity"]), item["reference"]


def decide(text, group, review):
    if review and group == "synthetic" and "sorry" in tokens(text):
        return None
    return quantity(text, group)


def score(run, group, verbose, review):
    errors = total = correct = skipped = count = 0
    for key, expected, reference in cases():
        if not key.startswith(group + "/"):
            continue
        text = run["texts"][key]
        actual = decide(text, group, review)
        edits = distance(tokens(reference), tokens(text))
        errors += edits
        total += len(tokens(reference))
        correct += actual == expected
        skipped += actual is None
        count += 1
        if verbose:
            print(f"  {key:25} {expected} -> {actual} | {edits} edits | {text!r}")
    print(f"{group:10} WER {errors/total:6.1%}   correct {correct}/{count}   wrong {count-correct-skipped}   abstain {skipped}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("runs", nargs="*", type=Path)
    parser.add_argument("-v", action="store_true")
    parser.add_argument("--review", action="store_true", help="abstain when a note contains sorry")
    args = parser.parse_args()
    for path in args.runs or sorted(Path(".").glob("*.json")):
        run = json.loads(path.read_text())
        print(run["model"])
        for group in ("human", "synthetic"):
            score(run, group, args.v, args.review)
