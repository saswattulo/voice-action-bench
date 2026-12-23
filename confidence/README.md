# When would we ask for clarification?

Each cache stores Whisper word strings and probabilities in order. Run from the repository root. Replay needs only Python.

```sh
python review.py --cutoff 0
python review.py
python review.py --cutoff 0.8 -v
```

On the [meeting clips](../meeting/README.md), propose the single detected number. On the 12 synthetic sales notes, propose the last number directly before “unit” or “units”. Missing or ambiguous meeting numbers and missing sales quantities stay unfilled. The parser handles simple number tokens only.

A proposed number goes to review if its word probability is below 0.80. This heuristic cutoff was chosen before the runs. Whisper's score is uncalibrated. A score of 0.80 does not imply an 80% chance of getting the action right. The simulator counts review requests without assuming that a user answers them correctly.

To regenerate, install the inference requirements from the main README and convert the AMI checkpoint first. Word timestamps are enabled to get probabilities. This is a separate decoding run, so the zero-cutoff comparison uses the same caches as the review policy.

```sh
python capture.py Systran/faster-whisper-tiny.en confidence/tiny.json
python capture.py Systran/faster-whisper-small confidence/small.json
python capture.py ./ami-ct2 confidence/ami-ct2.json
```
