# Voice Action Bench

Does a more accurate transcript lead to a more accurate quantity update?

A Python experiment with one simulated CRM field. No API key, microphone or database needed. Run from this directory with Python 3.12.

## Replay in seconds

```sh
python bench.py
python bench.py tiny.json -v
python bench.py --review
python compare.py tiny.json small.json
python -m unittest
```

The JSON files are actual local model outputs. Replay uses only the standard library. Change one rule in `decide`, rerun both modes and inspect which clips changed. Keep the original transcripts fixed.

## What the averages hide

On [clip 01](synthetic/01.wav), the script says “Acme wants fifteen units.”

| Model | Transcript | Word edits | Proposed quantity |
| --- | --- | ---: | ---: |
| Tiny.en | That's exactly one to 15 units. | 5 | 15 |
| Small | Back me once, fifty units. | 4 | 50 |

Small made fewer word errors here yet changed a correct quantity to a wrong one. Across all 12 notes, Small fixed three wrong proposals and recovered three abstentions, but also broke two correct proposals. The net gain of four correct proposals hides both regressions.

Run `python compare.py tiny.json small.json` to see the changes. The first file is the baseline. `None` means the parser abstained. Add `--review` to apply the same review rule to both runs.

## First experiment

Listen to [07](synthetic/07.wav) and [08](synthetic/08.wav). One corrects 15 to 50, the other 50 to 15. Tiny.en produced the same transcript for both.

> 50 units. Sorry to make that 50 units.

Taking the final quantity works once and fails once. With `--review`, the word “sorry” sends both notes for review. On the 12 synthetic clips, Tiny.en moves from 4 correct / 4 wrong / 4 abstentions to 3 / 3 / 6. One fewer mistake costs one correct automatic update. The rule was chosen after seeing these examples. Test it on fresh examples before drawing conclusions.

## Data and scoring

* **Human** — 27 unchanged [Free Spoken Digit Dataset recordings](https://github.com/Jakobovski/free-spoken-digit-dataset/tree/26eb9aaf76e81b692f806f9140c2d2777410d7a1/recordings) by Jakobovski and FSDD contributors, [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Speakers jackson, nicolas and theo, digits 1–9, take 0. Filename supplies the label. This isolated digit check accepts a single numeric token only.
* **Synthetic** — 12 fictional scripts in [notes.csv](notes.csv), rendered with eSpeak NG en-us at default speed. Last number immediately before “unit” or “units” wins. This limited parser can miss compounds, negations and other phrasing. No real CRM writes occur.
* **WER** — sum of word edits divided by total reference words per set. Lowercase English letters and digit runs, strip punctuation, map number words zero through nineteen and multiples of ten to digits. This differs from Whisper's official normalizer. Correct means exact quantity match. Wrong means a different quantity was proposed. Abstain means no proposal.
* The reference transcripts pass all 39 cases under the default rule. Compare models within each set. Neither set measures real field sales performance.

## Refresh one model

Use a virtual environment. The first invocation downloads weights. To use a fine-tune, pass a local CTranslate2 Whisper directory in place of the model ID and choose a new output filename.

```sh
python -m pip install -r requirements.txt
python transcribe.py Systran/faster-whisper-tiny.en tiny.json
python transcribe.py Systran/faster-whisper-small small.json
python bench.py tiny.json small.json -v
```

Both runs use CPU int8, English, beam size 1. Tiny.en and multilingual Small differ in both size and training. This comparison cannot isolate the effect of fine-tuning.

## Next iterations

1. **Five minutes** — replay 07 and 08, toggle review and count the trade-off.
2. **Fifteen minutes** — freeze the rule. Add unseen correction phrases and ordinary apologies with a second synthetic voice. Track false alarms.
3. **One inference run** — compare Small with the exact AMI checkpoint once verified. Keep clips, decoding and parser fixed. Report paired gains and losses.
4. **Before the call** — pick one failure and one recovery. Play the audio and show the proposed quantity. Save the transcript output as backup. Defer a UI, CRM integration and additional fields until this loop yields a useful result.
