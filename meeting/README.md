# Meeting excerpt sources

Audio and reference text from the [AMI Meeting Corpus](https://groups.inf.ed.ac.uk/ami/corpus/), AMI Consortium, distributed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) via [Edinburgh CSTR on Hugging Face](https://huggingface.co/datasets/edinburghcstr/ami/tree/46f28f2503e2ec48f8867a84eef356c70476beab/ihm).

Each filename is the zero-based row index in `ihm/test-00000-of-00004.parquet` at the linked revision. [References](references.json) preserve the audio ID, meeting, speaker and transcript. Audio was re-exported as mono 16 kHz PCM WAV with FFmpeg. No noise was added.

I selected 20 short excerpts by reading references before inference. Each contains a single number, such as “two days” or “seven percent”. Four people recur across EN2002a, EN2002b and EN2002c. The clips are related and the distribution favors small numbers. The test measures number extraction given that a number is expected. It cannot measure how often a system invents quantities on unrelated turns.

This is meeting speech from the same corpus used for the AMI fine-tune. Training overlap for the public checkpoint has not been independently ruled out. Treat these as diagnostic examples.
