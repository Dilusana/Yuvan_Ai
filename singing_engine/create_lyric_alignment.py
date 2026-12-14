
from pathlib import Path
import csv
import pretty_midi

BASE = Path(__file__).resolve().parent

MIDI_FILE = BASE / "melodies" / "oru_devathai_clean.mid"
OUTPUT_FILE = BASE / "melodies" / "oru_devathai_alignment.csv"

midi = pretty_midi.PrettyMIDI(str(MIDI_FILE))

notes = sorted(
    midi.instruments[0].notes,
    key=lambda note: note.start
)

with open(OUTPUT_FILE, "w", newline="", encoding="utf-8-sig") as file:
    writer = csv.writer(file)

    writer.writerow([
        "note_id",
        "start_seconds",
        "end_seconds",
        "duration_seconds",
        "midi_pitch",
        "note_name",
        "tamil_syllable"
    ])

    for index, note in enumerate(notes, start=1):
        writer.writerow([
            index,
            round(note.start, 3),
            round(note.end, 3),
            round(note.end - note.start, 3),
            note.pitch,
            pretty_midi.note_number_to_name(note.pitch),
            ""
        ])

print("Lyrics alignment template created!")
print("Total notes:", len(notes))
print("Saved:", OUTPUT_FILE)
