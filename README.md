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

## When rain makes the wrong number sound more certain

The speaker corrects **50 units to 15**. The public AMI checkpoint proposes 50 in all three recordings. Listen to each version and run `python demo.py` to replay the cached scores.

| Audio | Word score for 50 | Decision at 0.80 |
| --- | ---: | --- |
| [Original](synthetic/08.wav) | 0.765 | Review |
| [Rain at 10 dB](noise/08-10.wav) | 0.650 | Review |
| [Rain at 0 dB](noise/08-0.wav) | 0.936 | Accept wrong quantity |

Whisper Small also accepted 50 at 0 dB (0.914). These are two models failing on the same synthetic example. The score measures recognition of a word and gives no guarantee that the final action matches the speaker's intent.

On 20 human meeting clips the AMI model automatically accepted 17 correct numbers without added rain, 9 at 10 dB and 4 at 0 dB. At 0 dB the other 16 yielded no proposal. A confidence check alone cannot recover missing values.

Run `python stress.py -v` for all three models. [Full results, rain attribution and method](noise/README.md).

## What does a confidence cutoff cost?

Run `python review.py --cutoff 0` and then `python review.py`. The second run flags proposed numbers below 0.80 word confidence. The last two columns count what would be sent for review, before any human answers.

| Clips | Model | Correct accepted | Wrong accepted | Missing | Wrong flagged | Correct flagged |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| 20 meeting excerpts | Tiny.en | 6 | 0 | 5 | 0 | 9 |
| 20 meeting excerpts | Small | 14 | 0 | 1 | 0 | 5 |
| 20 meeting excerpts | Small AMI | 17 | 0 | 2 | 0 | 1 |
| 12 synthetic notes | Tiny.en | 1 | 0 | 4 | 4 | 3 |
| 12 synthetic notes | Small | 2 | 0 | 1 | 3 | 6 |
| 12 synthetic notes | Small AMI | 6 | 0 | 2 | 2 | 2 |

On [note 08](synthetic/08.wav), all three models heard 50 instead of the corrected 15. All three flagged the final number. Small AMI scored it 0.765. Try `python review.py --cutoff 0.75 -v` to see the same wrong quantity pass through.

On the [human meeting excerpts](meeting/README.md), every proposed number was already correct. Review only delayed correct decisions. No threshold can recover numbers the parser failed to propose. These four recurring speakers and short clips give us no evidence about catching wrong proposals in live meetings.

[Review method, limitations and cache regeneration](confidence/README.md)

## Lower word error rate, same number of correct quantities

Results on the **12 synthetic notes** with the default rule. All three models heard the same files.

| Model | WER | Correct | Wrong | Abstained |
| --- | ---: | ---: | ---: | ---: |
| Tiny.en | 43.6% | 4 | 4 | 4 |
| Small | 17.9% | 8 | 3 | 1 |
| Small AMI (public checkpoint) | 12.8% | 8 | 2 | 2 |

The AMI run fixed two mistakes but lost two previously correct quantities. Replay with `python compare.py small.json ami.json`.

| Clip | Expected | Small | Small AMI |
| --- | ---: | ---: | ---: |
| [01](synthetic/01.wav) | 15 | 50 | 15 |
| [03](synthetic/03.wav) | 13 | 13 | 30 |
| [05](synthetic/05.wav) | 16 | 416 | 16 |
| [10](synthetic/10.wav) | 80 | 80 | abstained |

On clip 10, AMI transcribed “eighty units” as “a deal it's”. The parser could extract no quantity. On clip 03, “thirteen” became “thirty” and the parser proposed the wrong number. The distinction matters when deciding what to send for review.

The separate **27 isolated human digits** went in the other direction. WER rose from 40.7% to 44.4% while correct quantities rose from 16 to 18. One clip can contribute several word edits but only one decision. These small sets illustrate failure modes and cannot establish which model works better for field sales.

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

All runs use CPU int8, English, beam size 1. Tiny.en and multilingual Small differ in both size and training. This comparison cannot isolate the effect of fine-tuning.

## Next iterations

1. **Five minutes** — replay 07 and 08, toggle review and count the trade-off.
2. **Fifteen minutes** — freeze the rule. Add unseen correction phrases and ordinary apologies with a second synthetic voice. Track false alarms.
3. **Checkpoint comparison** — the public AMI run is recorded above. Repeat with v2 if its weights become available.
4. **Before the call** — pick one failure and one recovery. Play the audio and show the proposed quantity. Save the transcript output as backup. Defer a UI, CRM integration and additional fields until this loop yields a useful result.

## Reproduce the AMI run

The public [whisper-small-ami checkpoint](https://huggingface.co/saswattulo/whisper-small-ami/tree/9e6f62887fbf7956bc59acd992fb0b935cca8ade) is pinned to revision `9e6f628`. Its identity as the separately reported v2 model is unverified. This experiment only covers the linked weights.

Skip conversion for cached replay. To rebuild, use a separate Python 3.12 environment for conversion. The script downloads about 1 GB, adapts the Transformers 5 special-token list for Transformers 4.49 in a temporary copy and exports float16 weights. The tokenizer JSON stays unchanged.

```sh
python -m pip install torch==2.6.0 --index-url https://download.pytorch.org/whl/cpu
python -m pip install transformers==4.49.0 ctranslate2==4.6.0 'numpy<2' protobuf
python convert_ami.py
```

Return to the inference environment with `requirements.txt` installed. The recorded inference runs used CTranslate2 4.9.4.

```sh
python transcribe.py ./ami-ct2 ami.json --label saswattulo/whisper-small-ami@9e6f628
python compare.py small.json ami.json
```
