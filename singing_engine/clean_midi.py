
from pathlib import Path
import pretty_midi

BASE_DIR = Path(__file__).resolve().parent

INPUT = BASE_DIR / "melodies" / "oru_devathai_melody.mid"
OUTPUT = BASE_DIR / "melodies" / "oru_devathai_clean.mid"

midi = pretty_midi.PrettyMIDI(str(INPUT))
instrument = midi.instruments[0]

notes = sorted(instrument.notes, key=lambda n: n.start)

# Remove very short notes that may be pitch artifacts.
# Keep a copy of the original MIDI for comparison.
MIN_DURATION = 0.12
MAX_GAP = 0.10

cleaned = []

for note in notes:
    if cleaned:
        previous = cleaned[-1]

        # Join repeated pitches separated by a very small gap.
        if (
            previous.pitch == note.pitch
            and 0 <= note.start - previous.end <= MAX_GAP
        ):
            previous.end = max(previous.end, note.end)
            continue

    if note.end - note.start >= MIN_DURATION:
        cleaned.append(note)

instrument.notes = cleaned
midi.write(str(OUTPUT))

print("Original notes:", len(notes))
print("Cleaned notes:", len(cleaned))
print("Saved:", OUTPUT)

