
from pathlib import Path
import numpy as np
import pretty_midi

BASE_DIR = Path(__file__).resolve().parent

csv_path = BASE_DIR / "melodies" / "oru_devathai_pitch.csv"
midi_path = BASE_DIR / "melodies" / "oru_devathai_melody.mid"

data = np.loadtxt(csv_path, delimiter=",", skiprows=1)

times = data[:, 0]
pitches = data[:, 2]

midi = pretty_midi.PrettyMIDI()
instrument = pretty_midi.Instrument(program=53)

# Convert pitch samples into approximate notes.
# This is a first draft, not a verified transcription.
hop_duration = float(np.median(np.diff(times)))
minimum_duration = 0.08

active_pitch = None
start_time = None

def add_note(pitch, start, end):
    if pitch is not None and end - start >= minimum_duration:
        instrument.notes.append(
            pretty_midi.Note(
                velocity=90,
                pitch=int(pitch),
                start=float(start),
                end=float(end)
            )
        )

for time, pitch in zip(times, pitches):
    note = int(np.clip(np.rint(pitch), 0, 127)) if np.isfinite(pitch) else None

    if note != active_pitch:
        if active_pitch is not None:
            add_note(active_pitch, start_time, time)

        active_pitch = note
        start_time = time if note is not None else None

if active_pitch is not None:
    add_note(active_pitch, start_time, times[-1] + hop_duration)

midi.instruments.append(instrument)
midi.write(str(midi_path))

print("MIDI created:", midi_path)
print("Number of notes:", len(instrument.notes))

