"""Read the printed page number of each scanned page and build pagemap.csv.

The scan contains duplicate leaves (e.g. PDF 48 repeats book page 30), so the
book page cannot be derived by arithmetic. Each page is OCRed once; a standalone
number in the header or footer band is taken as the printed page number.

Usage: python tools/build_pagemap.py [START END]
"""

import csv
import pathlib
import re
import subprocess
import sys
import tempfile

import pymupdf

ROOT = pathlib.Path(__file__).resolve().parents[1]
PDF = ROOT / "Meissner - Lateinische Phraseologie.pdf"
TESSDATA = ROOT / "work" / "tessdata"
OUT = ROOT / "pagemap.csv"


def page_words(doc, page_no, dpi=300):
    pix = doc[page_no - 1].get_pixmap(dpi=dpi)
    with tempfile.TemporaryDirectory() as tmp:
        img = pathlib.Path(tmp) / "p.png"
        pix.save(img)
        base = pathlib.Path(tmp) / "o"
        subprocess.run(
            [
                "tesseract",
                str(img),
                str(base),
                "--tessdata-dir",
                str(TESSDATA),
                "-l",
                "deu_latf",
                "--psm",
                "3",
                "-c",
                "tessedit_create_tsv=1",
            ],
            check=True,
            capture_output=True,
        )
        rows = list(csv.DictReader((pathlib.Path(tmp) / "o.tsv").open(), delimiter="\t"))
    out = []
    for r in rows:
        t = r["text"].strip()
        try:
            conf = float(r["conf"])
        except ValueError:
            continue
        if t and conf >= 60:
            out.append((int(r["top"]), int(r["left"]), t, r["height"]))
    return out, pix.height, pix.width


def find_number(words, height):
    """Standalone integer in the top or bottom band, preferring the header."""
    band = height * 0.10
    top_hits = [w for w in words if w[0] < band and re.fullmatch(r"\d+", w[2])]
    bot_hits = [w for w in words if w[0] > height - band and re.fullmatch(r"\d+", w[2])]
    for hits in (top_hits, bot_hits):
        vals = [int(w[2]) for w in hits if 1 <= int(w[2]) <= 300]
        if vals:
            # header may carry a chapter number and a page number; prefer the last
            return max(vals)
    return None


def main():
    start = int(sys.argv[1]) if len(sys.argv) > 1 else 17
    end = int(sys.argv[2]) if len(sys.argv) > 2 else 254
    doc = pymupdf.open(PDF)
    rows = []
    prev = 0
    for p in range(start, end + 1):
        words, h, w = page_words(doc, p)
        n = find_number(words, h)
        kind = "normal"
        if n is None:
            kind = "unknown"
        elif n == prev:
            kind = "duplicate"
        elif n < prev:
            kind = "repeat"
        elif n > prev + 1:
            kind = "gap"
        rows.append([p, "" if n is None else n, kind])
        prev = n if n is not None else prev
        print(f"{p} {n} {kind}", flush=True)
    with OUT.open("w", encoding="utf-8", newline="") as f:
        wr = csv.writer(f, quoting=csv.QUOTE_ALL)
        wr.writerow(["pdf_page", "book_page", "kind"])
        wr.writerows(rows)


if __name__ == "__main__":
    main()
