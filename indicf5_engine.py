import sys
import io

sys.stdin = io.TextIOWrapper(
    sys.stdin.buffer,
    encoding="utf-8",
    errors="replace",
)
from pathlib import Path
from tracemalloc import start

import numpy as np
import soundfile as sf
from transformers import AutoModel
import time
import torch

PROJECT_DIR = Path(__file__).resolve().parent
REFERENCE_AUDIO = PROJECT_DIR / "reference_12sec_24k.wav"

REFERENCE_TEXT = (
    "வணக்கம் நண்பா, எப்படி இருக்க? "
    "Today we're going to talk about music. "
    "உனக்கு எந்த பாட்டு பிடிக்கும்?"
)

MODEL_ID = "ai4bharat/IndicF5"

print("Loading IndicF5...", file=sys.stderr, flush=True)
model = AutoModel.from_pretrained(
    MODEL_ID,
    trust_remote_code=True,
    local_files_only=True,
)
from huggingface_hub import hf_hub_download
from safetensors.torch import load_file

checkpoint_path = hf_hub_download(
    repo_id=MODEL_ID,
    filename="model.safetensors",
    local_files_only=True,
)

print("Loading trained IndicF5 weights...", file=sys.stderr, flush=True)

checkpoint = load_file(checkpoint_path, device="cpu")

result = model.load_state_dict(checkpoint, strict=False)

print(
    "Missing keys:", len(result.missing_keys),
    "Unexpected keys:", len(result.unexpected_keys),
    file=sys.stderr,
    flush=True,
)

print("Trained checkpoint loading completed.", file=sys.stderr, flush=True)
print("IndicF5 ready!", file=sys.stderr, flush=True)

import torch

device = "cuda" if torch.cuda.is_available() else "cpu"

model = model.to(device)

print("IndicF5 running on:", device, file=sys.stderr, flush=True)

def generate_indicf5(text: str, output_path: str):
    if not REFERENCE_AUDIO.is_file():
        raise FileNotFoundError(f"Reference audio missing: {REFERENCE_AUDIO}")


    print("CUDA available:", torch.cuda.is_available(), file=sys.stderr, flush=True)
    print("Model device:", next(model.parameters()).device, file=sys.stderr, flush=True)

    print("Starting speech synthesis...", file=sys.stderr, flush=True)
    start = time.perf_counter()

    audio = model(
        text,
        ref_audio_path=str(REFERENCE_AUDIO),
        ref_text=REFERENCE_TEXT,
    )

    print(
        f"Speech synthesis finished in {time.perf_counter() - start:.1f} seconds",
        file=sys.stderr,
        flush=True
    )

    audio = np.asarray(audio)

    if audio.dtype == np.int16:
        audio = audio.astype(np.float32) / 32768.0
    else:
        audio = audio.astype(np.float32)

    sf.write(output_path, audio, 24000)


if __name__ == "__main__":
    import json

    # Original one-time generation mode
    if len(sys.argv) == 3:
        generate_indicf5(sys.argv[1], sys.argv[2])
        print("Voice generated successfully!", flush=True)

    # Persistent worker mode
    elif len(sys.argv) == 2 and sys.argv[1] == "--worker":
        print("WORKER_READY", flush=True)

        try:
            for line in sys.stdin:
                try:
                    request = json.loads(line)

                    text = request["text"]
                    output_path = request["output_path"]

                    generate_indicf5(text, output_path)

                    print(
                        json.dumps({
                            "status": "success",
                            "output_path": output_path
                        }),
                        flush=True
                    )

                except Exception as exc:
                    print(
                        json.dumps({
                            "status": "error",
                            "message": str(exc)
                        }),
                        flush=True
                    )
        except KeyboardInterrupt:
            print("IndicF5 worker interrupted; shutting down.", file=sys.stderr, flush=True)

    else:
        print(
            "Usage: python indicf5_engine.py <text> <output.wav> "
            "or python indicf5_engine.py --worker",
            file=sys.stderr
        )
        sys.exit(2)