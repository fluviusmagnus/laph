"""German-column referee for a transcribed page.

Runs Tesseract (deu_latf) over the rendered page, keeps the right-hand column,
and compares its words with the `de` column of pages/pNNN.csv.

Usage: python tools/qa_de.py 17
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


def normalize(tokens):
    out = []
    for t in tokens:
        t = t.replace("\u017f", "s").lower()
        t = re.sub(r"^[^a-zäöüß]+", "", t)
        t = re.sub(r"[^a-zäöüß]+$", "", t)
        if t:
            out.append(t)
    return out


def tesseract_german(page_no, dpi=300):
    doc = pymupdf.open(PDF)
    pix = doc[page_no - 1].get_pixmap(dpi=dpi)
    with tempfile.TemporaryDirectory() as tmp:
        img = pathlib.Path(tmp) / "page.png"
        pix.save(img)
        base = pathlib.Path(tmp) / "out"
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
        rows = list(csv.DictReader((pathlib.Path(tmp) / "out.tsv").open(), delimiter="\t"))
    lines = {}
    for r in rows:
        if not r["text"].strip() or r["conf"] == "-1":
            continue
        key = (int(r["block_num"]), int(r["par_num"]), int(r["line_num"]))
        lines.setdefault(key, []).append((int(r["left"]), int(r["top"]), r["text"]))
    joined = [
        (min(x for x, _, _ in v), min(y for _, y, _ in v), " ".join(t for _, _, t in v))
        for v in lines.values()
    ]
    joined.sort(key=lambda t: (t[1], t[0]))
    # two columns: keep the right-hand cluster of line start positions
    xs = [x for x, _, _ in joined]
    mid = (min(xs) + max(xs)) / 2
    for _ in range(20):
        left = [x for x in xs if x <= mid] or [mid]
        right = [x for x in xs if x > mid] or [mid]
        mid = (sum(left) / len(left) + sum(right) / len(right)) / 2
    return [t for x, _, t in joined if x > mid]


def main():
    page = int(sys.argv[1])
    german = tesseract_german(page)
    print(f"--- tesseract German, page {page}")
    for line in german:
        print(line)

    path = ROOT / "pages" / f"p{page:03d}.csv"
    if not path.exists():
        return
    with path.open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    noise = set(normalize(" ".join(r["note"] for r in rows).split()))
    ours = [w for w in normalize(" ".join(r["de"] for r in rows).split()) if w not in noise]
    ref = [w for w in normalize(" ".join(german).split()) if w not in noise]
    ours = [w for w in ours if len(w) > 2]
    ref = [w for w in ref if len(w) > 2]
    missing = [w for w in ref if w not in ours]
    extra = [w for w in ours if w not in ref]
    print("\n--- diff (word sets)")
    print("tesseract 有、我们的 de 没有:", " ".join(missing) or "-")
    print("我们的 de 有、tesseract 没有:", " ".join(extra) or "-")


if __name__ == "__main__":
    main()
