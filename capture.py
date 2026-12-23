"""Cache word-level scores on meeting and sales clips."""
import argparse
import json
from pathlib import Path


def capture(model):
    for folder in ("meeting", "synthetic"):
        for path in sorted(Path(folder).glob("*.wav")):
            segments, _ = model.transcribe(str(path), language="en", beam_size=1,
                                           word_timestamps=True)
            yield path.as_posix(), [[w.word, float(w.probability)]
                                    for segment in segments for w in segment.words]


if __name__ == "__main__":
    from faster_whisper import WhisperModel

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("model")
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    model = WhisperModel(args.model, device="cpu", compute_type="int8", cpu_threads=2)
    args.output.write_text(json.dumps(dict(capture(model)), indent=2))
