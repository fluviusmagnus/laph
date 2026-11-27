"""Coverage report: which toc classes already have rows in de.csv.

Usage: python tools/coverage.py
"""

import csv
import pathlib

ROOT = pathlib.Path(__file__).resolve().parents[1]


def main():
    toc = list(csv.DictReader((ROOT / "toc.csv").open(encoding="utf-8")))
    index = list(csv.DictReader((ROOT / "pages/index.csv").open(encoding="utf-8")))
    counts = {}
    with (ROOT / "de.csv").open(encoding="utf-8") as f:
        for row in csv.DictReader(f):
            counts[row["class"]] = counts.get(row["class"], 0) + 1

    covered_to = max((int(r["book_page"]) for r in index), default=0)
    covered_from = min((int(r["book_page"]) for r in index), default=0)
    print(f"transcribed book pages: {covered_from}..{covered_to}, rows: {sum(counts.values())}")

    classes = [r["class"] for r in toc]
    missing = []
    for r in toc:
        cls, page = r["class"], int(r["page"])
        n = counts.get(cls, 0)
        if n or page > covered_to:
            continue
        if cls.isdigit() and any(c.startswith(cls + ".") for c in classes):
            continue  # chapter row: entries live in its subsections
        missing.append((cls, page, r["de"]))
    print(f"classes with no rows yet inside covered range: {len(missing)}")
    for cls, page, de in missing:
        print(f"  {cls:>8}  p{page:<4} {de}")


if __name__ == "__main__":
    main()
