"""Merge note/part*.csv into note.csv (global ids)."""

import csv
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parents[1]
NOTE = ROOT / "note"
OUT = ROOT / "note.csv"
DE = ROOT / "de.csv"


def clean(text):
    text = text.replace("Anm.", "注").replace("`", "")
    return re.sub(r"\s+", " ", text).strip()


def main():
    de_ids = set()
    with (DE).open(encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            if r["note"].strip():
                de_ids.add(r["id"])

    rows = {}
    for pattern in ("part*.csv", "fix*.csv"):
        for p in sorted(NOTE.glob(pattern)):
            with p.open(encoding="utf-8", newline="") as f:
                for r in csv.DictReader(f):
                    if r.get("note_zh", "").strip():
                        rows[r["id"]] = clean(r["note_zh"])

    out = [[i, rows[i]] for i in sorted(rows, key=int) if i in de_ids]
    with OUT.open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, quoting=csv.QUOTE_ALL, lineterminator="\n")
        w.writerow(["id", "note_zh"])
        w.writerows(out)
    print(f"note.csv: {len(out)}/{len(de_ids)} rows")


if __name__ == "__main__":
    main()
