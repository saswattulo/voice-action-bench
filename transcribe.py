"""Run once per model. Replay its JSON while iterating on scoring."""
import argparse
import json
from pathlib import Path
from faster_whisper import WhisperModel

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("model", help="faster-whisper ID or local CT2 directory")
    parser.add_argument("output", type=Path)
    parser.add_argument("--label")
    args = parser.parse_args()
    model = WhisperModel(args.model, device="cpu", compute_type="int8", cpu_threads=4)
    texts = {}
    for path in sorted(Path(".").glob("*/*.wav")):
        if path.parent.name not in ("human", "synthetic"):
            continue
        segments, _ = model.transcribe(str(path), language="en", beam_size=1)
        texts[path.as_posix()] = "".join(s.text for s in segments).strip()
    args.output.write_text(json.dumps(dict(model=args.label or args.model, texts=texts), indent=2))
