"""pagemap.csv: PDF page -> book page (arithmetic minus known rescan leaves).

The scan interleaves rescan leaves (verified by OCR text similarity >= 0.98 and
by the printed numbers in the headers). Those pages repeat an earlier leaf and
must not be transcribed. Book page is therefore:

    book = pdf - 16 - (number of rescan leaves at or before this page)

Anchors checked against the printed headers: PDF 45 -> 29, 50 -> 32,
159 -> 139, 186 -> 160, 203 -> 167. Beyond the rescan block at 200-215 the
printed numbering itself repeats, so this table is advisory for traceability
only; `class` always comes from the printed section headings.

Usage: python tools/build_pagemap.py
"""

import csv
import pathlib

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / "pagemap.csv"
FIRST, LAST = 17, 254

RESCANS = {48, 49, 108, 109, 160, 161, 174, 175, 182, 183, 216, 217, 220, 221}


def main():
    rows, skipped, book, books = [], 0, 0, {}
    for p in range(FIRST, LAST + 1):
        if p in RESCANS:
            skipped += 1
            kind = f"rescan-of-{p - 2}"
            book = books[p - 2]
        else:
            kind = "normal"
            book = p - 16 - skipped
        books[p] = book
        rows.append([p, book, kind])
    with OUT.open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, quoting=csv.QUOTE_ALL)
        w.writerow(["pdf_page", "book_page", "kind"])
        w.writerows(rows)
    print(f"pages {len(rows)}, rescans {skipped}")


if __name__ == "__main__":
    main()
