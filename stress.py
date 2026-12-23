"""Compare the fixed review policy across three noise conditions."""
import argparse
import json
from pathlib import Path

from review import evaluate, labels, proposal

MODELS = ("tiny", "small", "ami-ct2")


def runs(model):
    yield "clean", Path(f"confidence/{model}.json")
    for db in (10, 0):
        yield f"{db}dB", Path(f"noise/{model}-{db}.json")


def summarize(model, cutoff, verbose):
    print("Model | Set | SNR | Correct accepted | Wrong accepted | Missing | Wrong flagged | Correct flagged")
    for name in MODELS if model is None else (model,):
        for condition, path in runs(name):
            data = json.loads(path.read_text())
            counts = evaluate(data, cutoff)
            for group, c in counts.items():
                print(f"{name} | {group} | {condition} | {c['correct']} | {c['wrong']} | "
                      f"{c['missing']} | {c['review_wrong']} | {c['review_correct']}")
            if verbose:
                for key, expected in labels():
                    result = proposal(data[key], key.split("/")[0])
                    if result and result[0] != expected and result[1] >= cutoff:
                        text = "".join(w for w, _ in data[key])
                        print(f"  {key} expected {expected}, got {result[0]} "
                              f"at {result[1]:.3f} | {text}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", choices=MODELS)
    parser.add_argument("--cutoff", type=float, default=.8)
    parser.add_argument("-v", action="store_true", help="print wrong accepted proposals")
    args = parser.parse_args()
    if not 0 <= args.cutoff <= 1:
        parser.error("cutoff must be between 0 and 1")
    summarize(args.model, args.cutoff, args.v)
