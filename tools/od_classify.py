"""Classify every `od.`/`ob.` token as d or b by template matching.

Templates are the second glyph of `ad` and `ab` on page 60, whose shapes were
verified against the printed type. Usage: python tools/od_classify.py
"""

import csv
import pathlib
import re
import subprocess
import sys
import tempfile

import numpy as np
import pymupdf
from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parents[1]
PDF = ROOT / "Meissner - Lateinische Phraseologie.pdf"
PAGES = ROOT / "pages"


def render(doc, page, dpi):
    pix = doc[page - 1].get_pixmap(dpi=dpi)
    return Image.frombytes("RGB", (pix.width, pix.height), pix.samples).convert("L")


def token_boxes(img, dpi=300):
    with tempfile.TemporaryDirectory() as tmp:
        p = pathlib.Path(tmp) / "p.png"
        img.save(p)
        subprocess.run(
            ["tesseract", str(p), str(pathlib.Path(tmp) / "out"), "--tessdata-dir", str(ROOT / "work" / "tessdata"),
             "-l", "deu_latf", "--psm", "3", "-c", "tessedit_create_tsv=1"],
            capture_output=True,
        )
        rows = list(csv.DictReader(open(pathlib.Path(tmp) / "out.tsv"), delimiter="\t"))
    out = []
    for r in rows:
        t = r["text"].strip()
        if float(r["conf"]) > 20 and (re.fullmatch(r"[oO][bd][.,]?", t) or t.lower() in ("ab", "ad")):
            out.append((t.lower(), int(r["left"]), int(r["top"]), int(r["width"]), int(r["height"])))
    return out


def components(im, min_w=4):
    arr = np.array(im) < 128
    cols = arr.any(axis=0)
    groups, start = [], None
    for i, v in enumerate(cols):
        if v and start is None:
            start = i
        elif not v and start is not None:
            if i - start >= min_w:
                groups.append((start, i))
            start = None
    if start is not None:
        groups.append((start, len(cols)))
    return groups


def middle_glyph(im):
    groups = components(im)
    if not groups:
        return None
    if len(groups) < 2:
        x0, x1 = groups[0]
        cut = x0 + int((x1 - x0) * 0.45)
        return im.crop((cut, 0, x1, im.height))
    # the tallest component after the first is the d/b
    best, best_h = None, 0
    for x0, x1 in groups[1:]:
        sub = im.crop((x0, 0, x1, im.height))
        arr = np.array(sub) < 128
        rows = np.where(arr.any(axis=1))[0]
        h = rows.max() - rows.min() if len(rows) else 0
        if h > best_h:
            best, best_h = sub, h
    return best


def norm64(im):
    arr = np.array(im) < 128
    rows = np.where(arr.any(axis=1))[0]
    cols = np.where(arr.any(axis=0))[0]
    if not len(rows) or not len(cols):
        return None
    crop = im.crop((cols.min(), rows.min(), cols.max() + 1, rows.max() + 1))
    return np.array(crop.resize((48, 64)), dtype=np.float32) / 255.0


def score(a, b):
    a, b = a - a.mean(), b - b.mean()
    denom = (np.linalg.norm(a) * np.linalg.norm(b)) or 1
    return float((a * b).sum() / denom)


def main():
    doc = pymupdf.open(PDF)
    # templates from page 60: "ad" (d) and "ab" (b)
    img300 = render(doc, 60, 300)
    boxes = token_boxes(img300)
    img600 = render(doc, 60, 600)
    tpl = {}
    for text, x, y, w, h in boxes:
        if text not in ("ab", "ad"):
            continue
        crop = img600.crop((2 * x - 6, 2 * y - 10, 2 * x + 2 * w + 6, 2 * y + 2 * h + 6))
        glyph = middle_glyph(crop)
        if glyph is None:
            continue
        tpl.setdefault("d" if text == "ad" else "b", norm64(glyph))
    if "d" not in tpl or "b" not in tpl:
        raise SystemExit(f"templates incomplete: {list(tpl)}")
    results = []
    for path in sorted(PAGES.glob("p*.csv")):
        page = int(path.stem[1:])
        rows = list(csv.DictReader(path.open(encoding="utf-8")))
        if not any(re.search(r"\bod\.", r["la"] + r["de"]) for r in rows):
            continue
        img300 = render(doc, page, 300)
        img600 = render(doc, page, 600)
        for _text, x, y, w, h in token_boxes(img300):
            if not re.fullmatch(r"[oO][bd][.,]?", _text):
                continue
            crop = img600.crop((2 * x - 6, 2 * y - 10, 2 * x + 2 * w + 6, 2 * y + 2 * h + 6))
            glyph = middle_glyph(crop)
            if glyph is None:
                continue
            n = norm64(glyph)
            if n is None:
                continue
            sd, sb = score(n, tpl["d"]), score(n, tpl["b"])
            results.append((page, y, round(sd, 3), round(sb, 3), "b" if sb > sd else "d"))
    votes = sum(1 for r in results if r[4] == "b")
    print(f"tokens: {len(results)}  classified b: {votes}  d: {len(results) - votes}")
    for r in results:
        if r[4] == "b":
            print(f"  p{r[0]:03d} y={r[1]}  d={r[2]} b={r[3]}")


if __name__ == "__main__":
    main()
