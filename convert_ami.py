"""Optional one-time conversion of the public AMI checkpoint."""
import json
import shutil
import subprocess
import tempfile
from pathlib import Path
from urllib.request import urlopen

MODEL = "saswattulo/whisper-small-ami"
REVISION = "9e6f62887fbf7956bc59acd992fb0b935cca8ade"
FILES = ("config.json", "tokenizer.json", "preprocessor_config.json",
         "generation_config.json", "tokenizer_config.json", "model.safetensors")


def adapt_config(path):
    # Transformers 4.49 expects the v5 list under a different key.
    config = json.loads(path.read_text())
    if isinstance(config.get("extra_special_tokens"), list):
        config["additional_special_tokens"] = config.pop("extra_special_tokens")
        path.write_text(json.dumps(config))


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as directory:
        for name in FILES:
            url = f"https://huggingface.co/{MODEL}/resolve/{REVISION}/{name}"
            with urlopen(url, timeout=120) as response, (Path(directory) / name).open("wb") as output:
                shutil.copyfileobj(response, output)
        adapt_config(Path(directory) / "tokenizer_config.json")
        subprocess.run([
            "ct2-transformers-converter", "--model", directory, "--output_dir", "ami-ct2",
            "--copy_files", "tokenizer.json", "preprocessor_config.json",
            "--quantization", "float16",
        ], check=True)
