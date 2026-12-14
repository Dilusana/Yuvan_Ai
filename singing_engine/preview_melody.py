
from pathlib import Path

import numpy as np
import pretty_midi
import soundfile as sf

BASE = Path(__file__).resolve().parent

midi_path = BASE / "melodies" / "oru_devathai_clean.mid"
output_path = BASE / "output" / "melody_preview.wav"

output_path.parent.mkdir(parents=True, exist_ok=True)

midi = pretty_midi.PrettyMIDI(str(midi_path))
notes = midi.instruments[0].notes

sample_rate = 22050
duration = max(note.end for note in notes) + 0.5

audio = np.zeros(int(duration * sample_rate), dtype=np.float32)

for note in notes:
    start = int(note.start * sample_rate)
    end = int(note.end * sample_rate)

    length = end - start

    if length <= 0:
        continue

    frequency = pretty_midi.note_number_to_hz(note.pitch)

    t = np.arange(length) / sample_rate

    tone = 0.25 * np.sin(2 * np.pi * frequency * t)

    # Smooth beginning and ending to avoid clicks
    fade = min(int(0.01 * sample_rate), length // 2)

    if fade > 0:
        tone[:fade] *= np.linspace(0, 1, fade)
        tone[-fade:] *= np.linspace(1, 0, fade)

    audio[start:end] += tone

audio = np.clip(audio, -1, 1)

sf.write(output_path, audio, sample_rate)

print("Melody preview created!")
print("Saved:", output_path)
