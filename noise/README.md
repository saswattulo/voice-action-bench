# Experiment 07 · Rain and number confidence

Does a fixed word confidence threshold still catch mistakes when the background gets louder?

## Results at 0.80

Model | Set | SNR | Correct accepted | Wrong accepted | Missing | Wrong flagged | Correct flagged
--- | --- | --- | --- | --- | --- | --- | ---
tiny | meeting | clean | 6 | 0 | 5 | 0 | 9
tiny | synthetic | clean | 1 | 0 | 4 | 4 | 3
tiny | meeting | 10dB | 1 | 0 | 9 | 3 | 7
tiny | synthetic | 10dB | 1 | 0 | 6 | 1 | 4
tiny | meeting | 0dB | 0 | 0 | 17 | 1 | 2
tiny | synthetic | 0dB | 0 | 0 | 10 | 0 | 2
small | meeting | clean | 14 | 0 | 1 | 0 | 5
small | synthetic | clean | 2 | 0 | 1 | 3 | 6
small | meeting | 10dB | 4 | 0 | 6 | 0 | 10
small | synthetic | 10dB | 2 | 0 | 3 | 3 | 4
small | meeting | 0dB | 0 | 0 | 16 | 1 | 3
small | synthetic | 0dB | 0 | 1 | 7 | 2 | 2
ami-ct2 | meeting | clean | 17 | 0 | 2 | 0 | 1
ami-ct2 | synthetic | clean | 6 | 0 | 2 | 2 | 2
ami-ct2 | meeting | 10dB | 9 | 0 | 9 | 0 | 2
ami-ct2 | synthetic | 10dB | 2 | 0 | 4 | 2 | 4
ami-ct2 | meeting | 0dB | 4 | 0 | 16 | 0 | 0
ami-ct2 | synthetic | 0dB | 0 | 1 | 10 | 0 | 1

## Paired design

Use the original 20 meeting excerpts and 12 synthetic notes. The clean baseline means the existing recordings without added rain. These 32 clips recur at every level. The 27 isolated digits are excluded. No threshold tuning or retraining.

1. Decode speech and rain as mono 16 kHz float samples. Use a deterministic SHA-256 offset per speech path and loop the rain if necessary. Reuse the same offset for every condition and model.
2. Multiply rain by `RMS(speech) / RMS(rain) * 10 ** (-SNR / 20)`. RMS covers the full clip including pauses. At 10 dB speech has ten times the rain power. At 0 dB they have equal power. Apply common peak attenuation if needed to avoid clipping.
3. Keep English, CPU int8, beam size 1 and word timestamps enabled. Apply [the original parser and 0.80 cutoff](../confidence/README.md). Score each set separately. A missing number cannot trigger this review rule.
4. Count accepted errors alongside missing proposals and flagged correct numbers. Zero accepted errors alone says little if few proposals survive.

One rain excerpt cannot represent cars, factories, competing voices or microphone distortion. These are controlled mixtures. The synthetic notes use one synthesized voice. The human meeting set repeats four speakers from the AMI corpus.

## Reproduce

Run from the repository root. Cached replay uses only Python. Verbose mode shows incorrect numbers that passed review.

```sh
python stress.py -v
python stress.py --model ami-ct2 --cutoff 0
```

For fresh inference install the root requirements and follow the AMI conversion instructions. The caches store word strings and scores. Mixed waveforms are recreated in memory. The two note 08 listening examples are 16-bit PCM exports of the mixtures, combining the credited rain with the synthetic note. Recorded with NumPy 2.5.5.

```sh
python mix.py Systran/faster-whisper-tiny.en tiny
python mix.py Systran/faster-whisper-small small
python mix.py ./ami-ct2 ami-ct2
python -m unittest
```

## Attribution

[rain.wav](rain.wav) is the unchanged [1-17367-A-10.wav](https://github.com/karolpiczak/ESC-50/blob/master/audio/1-17367-A-10.wav) renamed from Karol J. Piczak's [ESC-10 subset](https://github.com/karolpiczak/ESC-50#license), distributed under CC BY. Original recording [unlocki door to mod rain.wav by cognito perceptu](https://freesound.org/s/17367/) on Freesound, CC0. SHA-256 `d732acd2e0c7c40405968010f49f250740c86998fc416eff2ed5330fc8c89dea`.
