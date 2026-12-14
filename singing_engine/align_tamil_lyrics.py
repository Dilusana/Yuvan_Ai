
from pathlib import Path
import numpy as np
import librosa
import csv

BASE = Path(__file__).resolve().parent

AUDIO = BASE / "separated" / "htdemucs" / "song_sample" / "vocals.wav"
LYRICS = BASE / "melodies" / "oru_devathai_sample_lyrics.txt"
OUTPUT = BASE / "melodies" / "oru_devathai_phrase_alignment.csv"

print("Loading separated vocals...")
y, sr = librosa.load(str(AUDIO), sr=16000, mono=True)

lines = [
    line.strip()
    for line in LYRICS.read_text(encoding="utf-8-sig").splitlines()
    if line.strip()
]

if not lines:
    raise ValueError("No lyrics found.")

duration = len(y) / sr

# Estimate vocal activity using short-time RMS energy.
hop_length = 160
rms = librosa.feature.rms(
    y=y,
    frame_length=1024,
    hop_length=hop_length
)[0]

times = librosa.frames_to_time(
    np.arange(len(rms)),
    sr=sr,
    hop_length=hop_length
)

threshold = max(float(np.max(rms)) * 0.12, 0.0001)
active = rms > threshold

# Identify regions with detectable vocal energy.
regions = []
start = None

for i, is_active in enumerate(active):
    if is_active and start is None:
        start = float(times[i])
    elif not is_active and start is not None:
        end = float(times[i])
        if end - start >= 0.15:
            regions.append((start, end))
        start = None

if start is not None:
    regions.append((start, duration))

print("Detected vocal regions:", len(regions))

# Produce a provisional timing map.
# These boundaries are evenly spaced, NOT word-level alignment.
boundaries = np.linspace(0, duration, len(lines) + 1)

OUTPUT.parent.mkdir(parents=True, exist_ok=True)

with OUTPUT.open("w", newline="", encoding="utf-8-sig") as f:
    writer = csv.writer(f)
    writer.writerow(["line_number", "start_seconds", "end_seconds", "lyrics", "status"])

    for i, line in enumerate(lines):
        writer.writerow([
            i + 1,
            round(float(boundaries[i]), 2),
            round(float(boundaries[i + 1]), 2),
            line,
            "provisional"
        ])

print(f"Audio duration: {duration:.2f} seconds")
print(f"Lyrics lines: {len(lines)}")
print(f"Saved: {OUTPUT}")
