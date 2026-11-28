"""Cross-check every page file against whole-page OCR.

For each page: render at 300 dpi, OCR the whole page (deu_latf), and flag rows
whose `la` words are mostly absent from the OCR text. That catches gross
problems (wrong column, missing/misaligned lines, badly misread phrases), not
subtle single-letter differences.

Usage: python tools/audit.py [--limit N]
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
PAGES = ROOT / "pages"

MACRONS = str.maketrans("āēīōūăĕĭŏŭ", "aeiouaeiou")


def norm_words(text):
    text = text.translate(MACRONS).lower()
    return set(re.findall(r"[a-zäöüß]{3,}", text))


def page_words(doc, page_no):
    pix = doc[page_no - 1].get_pixmap(dpi=300)
    with tempfile.TemporaryDirectory() as tmp:
        img = pathlib.Path(tmp) / "p.png"
        pix.save(img)
        r = subprocess.run(
            ["tesseract", str(img), "stdout", "--tessdata-dir", str(TESSDATA), "-l", "deu_latf", "--psm", "3"],
            capture_output=True,
        )
    return norm_words(r.stdout.decode("utf-8", "replace"))


def main():
    limit = None
    if "--limit" in sys.argv:
        limit = int(sys.argv[sys.argv.index("--limit") + 1])
    doc = pymupdf.open(PDF)
    files = sorted(PAGES.glob("p*.csv"))
    if limit:
        files = files[:limit]
    flagged = []
    for path in files:
        page_no = int(path.stem[1:])
        try:
            words = page_words(doc, page_no)
        except Exception as exc:  # noqa: BLE001
            print(f"{path.name}: OCR failed: {exc}")
            continue
        with path.open(encoding="utf-8", newline="") as f:
            rows = list(csv.DictReader(f))
        for r in rows:
            la_words = norm_words(r["la"])
            if len(la_words) < 2:
                continue
            missing = [w for w in la_words if w not in words]
            ratio = len(missing) / len(la_words)
            if ratio >= 0.5:
                flagged.append((page_no, r["id"], round(ratio, 2), r["la"][:70], " ".join(sorted(missing))[:60]))
    print(f"pages: {len(files)}  flagged rows: {len(flagged)}")
    for f in flagged:
        print("  p%03d id=%s missing=%.0f%% | %s | absent: %s" % (f[0], f[1], f[2] * 100, f[3], f[4]))


if __name__ == "__main__":
    main()
