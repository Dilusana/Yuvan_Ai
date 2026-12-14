
from pathlib import Path
import csv
import tkinter as tk
from tkinter import messagebox

BASE = Path(__file__).resolve().parent
CSV_PATH = BASE / "melodies" / "oru_devathai_phrase_alignment.csv"

with CSV_PATH.open(encoding="utf-8-sig", newline="") as f:
    rows = list(csv.DictReader(f))

root = tk.Tk()
root.title("Yuvan AI - Lyric Timing Editor")
root.geometry("650x440")

tk.Label(
    root,
    text="Tamil Lyric Timing Editor",
    font=("Arial", 18, "bold")
).pack(pady=12)

tk.Label(
    root,
    text="Enter the start time of each new lyric line (seconds).",
    font=("Arial", 11)
).pack(pady=6)

entries = []

for i, row in enumerate(rows):
    frame = tk.Frame(root)
    frame.pack(fill="x", padx=20, pady=7)

    tk.Label(
        frame,
        text=f"Line {i + 1}: {row['lyrics']}",
        width=45,
        anchor="w"
    ).pack(side="left")

    entry = tk.Entry(frame, width=10)
    entry.insert(0, row["start_seconds"])
    entry.pack(side="right")

    entries.append(entry)

def save():
    try:
        starts = [float(entry.get()) for entry in entries]

        if abs(starts[0]) > 0.01:
            raise ValueError("The first line must start at 0 seconds.")

        if any(a >= b for a, b in zip(starts, starts[1:])):
            raise ValueError("Start times must be strictly increasing.")

        if starts[-1] >= 20:
            raise ValueError("The final line must start before 20 seconds.")

        for i, row in enumerate(rows):
            row["start_seconds"] = f"{starts[i]:.2f}"
            row["end_seconds"] = (
                f"{starts[i + 1]:.2f}"
                if i + 1 < len(starts)
                else "20.00"
            )
            row["status"] = "manually_reviewed"

        with CSV_PATH.open("w", encoding="utf-8-sig", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=rows[0].keys())
            writer.writeheader()
            writer.writerows(rows)

        messagebox.showinfo("Saved", "Lyric timing updated successfully!")

    except ValueError as e:
        messagebox.showerror("Invalid timing", str(e))

tk.Button(
    root,
    text="Save Lyric Timing",
    command=save,
    font=("Arial", 12, "bold"),
    padx=15,
    pady=8
).pack(pady=20)

root.mainloop()
