"""Recompute one model's paired rain runs. No mixed audio is stored."""
import argparse
import hashlib
import json
from pathlib import Path

from review import labels


def mix(speech, rain, db, offset):
    import numpy as np

    def rms(x):
        return np.sqrt(np.mean(x.astype(float) ** 2))

    background = np.resize(np.roll(rain, -offset), speech.size)
    if not rms(background) or not rms(speech):
        raise ValueError("SNR requires non-silent input")
    gain = rms(speech) / rms(background) * 10 ** (-db / 20)
    combined = speech + background * gain
    return (combined / max(1, np.max(np.abs(combined)) / .99)).astype("float32")


def mixed_clip(key, rain, db):
    from faster_whisper.audio import decode_audio

    offset = int(hashlib.sha256(key.encode()).hexdigest(), 16) % len(rain)
    return mix(decode_audio(key), rain, db, offset)


if __name__ == "__main__":
    from faster_whisper import WhisperModel
    from faster_whisper.audio import decode_audio

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("model")
    parser.add_argument("name", choices=["tiny", "small", "ami-ct2"])
    args = parser.parse_args()
    model = WhisperModel(args.model, device="cpu", compute_type="int8", cpu_threads=2)
    rain = decode_audio("noise/rain.wav")
    for db in (10, 0):
        run = {}
        for key, _ in labels():
            audio = mixed_clip(key, rain, db)
            segments, _ = model.transcribe(audio, language="en", beam_size=1,
                                           word_timestamps=True)
            run[key] = [[w.word, float(w.probability)] for s in segments for w in s.words]
        Path(f"noise/{args.name}-{db}.json").write_text(json.dumps(run, indent=2))
