
from pathlib import Path
import json
from faster_whisper import WhisperModel
import subprocess
import numpy as np

BASE = Path(__file__).resolve().parent

AUDIO = (
    BASE / "separated" / "htdemucs"
    / "song_sample" / "vocals.wav"
)

OUTPUT = BASE / "melodies"
OUTPUT.mkdir(parents=True, exist_ok=True)

print("Loading Tamil speech recognition model...")

model = WhisperModel(
    "small",
    device="cpu",
    compute_type="int8"
)

print("Transcribing Tamil singing...")
print("Decoding audio with FFmpeg...")

result = subprocess.run(
    [
        "ffmpeg",
        "-v", "error",
        "-i", str(AUDIO),
        "-f", "f32le",
        "-ac", "1",
        "-ar", "16000",
        "pipe:1"
    ],
    stdout=subprocess.PIPE,
    stderr=subprocess.PIPE,
    check=True
)

audio_array = np.frombuffer(
    result.stdout,
    dtype=np.float32
).copy()

if audio_array.size == 0:
    raise RuntimeError("FFmpeg returned empty audio")

segments, info = model.transcribe(
    audio_array,
    language="ta",
    beam_size=8,
    vad_filter=False,
    word_timestamps=True,
    condition_on_previous_text=False
)

results = []

for segment in segments:
    print(
        f"[{segment.start:.2f} - {segment.end:.2f}] "
        f"{segment.text}"
    )

    results.append({
        "start": round(segment.start, 3),
        "end": round(segment.end, 3),
        "text": segment.text.strip(),
        "words": [
            {
                "start": word.start,
                "end": word.end,
                "text": word.word
            }
            for word in (segment.words or [])
        ]
    })

with open(
    OUTPUT / "oru_devathai_lyrics.json",
    "w",
    encoding="utf-8"
) as file:
    json.dump(results, file, ensure_ascii=False, indent=2)

print("Lyrics extraction completed!")
