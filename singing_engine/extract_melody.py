
from pathlib import Path

import librosa
import numpy as np
import matplotlib.pyplot as plt

BASE_DIR = Path(__file__).resolve().parent

VOCAL_FILE = (
    BASE_DIR / "separated" / "htdemucs"
    / "song_sample" / "vocals.wav"
)

OUTPUT_DIR = BASE_DIR / "melodies"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

print("Loading vocal audio...")

audio, sr = librosa.load(VOCAL_FILE, sr=22050, mono=True)

print("Extracting melody...")

# Estimate fundamental frequency (F0) using pYIN
f0, voiced_flag, voiced_prob = librosa.pyin(
    audio,
    sr=sr,
    fmin=librosa.note_to_hz("C2"),
    fmax=librosa.note_to_hz("C6"),
    frame_length=2048,
    hop_length=256
)

times = librosa.times_like(
    f0, sr=sr, hop_length=256
)

# Convert frequency into MIDI pitch numbers
midi_notes = librosa.hz_to_midi(f0)

# Save timestamps and pitch values
output_csv = OUTPUT_DIR / "oru_devathai_pitch.csv"

data = np.column_stack((times, f0, midi_notes))
np.savetxt(
    output_csv,
    data,
    delimiter=",",
    header="time_seconds,frequency_hz,midi_pitch",
    comments=""
)

# Generate pitch graph
plt.figure(figsize=(12, 5))
plt.plot(times, midi_notes, linewidth=1)
plt.xlabel("Time (seconds)")
plt.ylabel("MIDI Pitch")
plt.title("Oru Devathai - Estimated Vocal Melody")
plt.grid(True)
plt.tight_layout()

graph_path = OUTPUT_DIR / "oru_devathai_pitch.png"
plt.savefig(graph_path, dpi=150)
plt.close()

print("Melody extraction completed!")
print("CSV:", output_csv)
print("Graph:", graph_path)
