
from pathlib import Path
import numpy as np
import librosa
import matplotlib.pyplot as plt

BASE = Path(__file__).resolve().parent

AUDIO = BASE / "separated" / "htdemucs" / "song_sample" / "vocals.wav"
OUTPUT = BASE / "output" / "vocal_timing.png"

print("Analyzing vocal timing...")

y, sr = librosa.load(str(AUDIO), sr=16000, mono=True)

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

OUTPUT.parent.mkdir(parents=True, exist_ok=True)

plt.figure(figsize=(15, 5))

plt.plot(times, rms, label="Vocal energy")
plt.axhline(
    threshold,
    color="red",
    linestyle="--",
    label="Activity threshold"
)

for second in range(0, 21, 2):
    plt.axvline(
        second,
        color="gray",
        alpha=0.25
    )

plt.xlim(0, 20)
plt.xlabel("Time (seconds)")
plt.ylabel("Vocal energy (RMS)")
plt.title("Oru Devathai - Vocal Timing Analysis")
plt.legend()
plt.tight_layout()
plt.savefig(OUTPUT, dpi=150)

print(f"Saved graph: {OUTPUT}")

