"""Render pages of the source PDF into overlapping slices for transcription.

Usage:
    python tools/render_pages.py START END [--dpi 300]

Writes work/renders/pNNN_1.png ... pNNN_3.png (300 dpi, full width, three
vertical slices with ~3% overlap so no line is cut in half).
"""

import argparse
import pathlib

import pymupdf
from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parents[1]
PDF = ROOT / "Meissner - Lateinische Phraseologie.pdf"
OUT = ROOT / "work" / "renders"

N_SLICES = 2
OVERLAP = 0.06


def content_box(im):
    """Vertical extent of the printed area, robust to scan speckles."""
    import numpy as np

    a = np.asarray(im.convert("L"))
    ink = (a < 128).sum(axis=1)
    rows = np.where(ink > 3)[0]
    if len(rows) == 0:
        return 0, im.height
    return int(rows[0]), int(rows[-1])


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("start", type=int, help="first PDF page (1-based)")
    ap.add_argument("end", type=int, help="last PDF page (inclusive)")
    ap.add_argument("--dpi", type=int, default=300)
    ap.add_argument("--slices", type=int, default=N_SLICES)
    args = ap.parse_args()

    doc = pymupdf.open(PDF)
    OUT.mkdir(parents=True, exist_ok=True)
    for page_no in range(args.start, args.end + 1):
        pix = doc[page_no - 1].get_pixmap(dpi=args.dpi)
        im = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
        top, bottom = content_box(im)
        height = bottom - top
        step = height / args.slices
        pad = int(step * OVERLAP)
        for i in range(args.slices):
            a = max(0, int(top + i * step) - pad)
            b = min(im.height, int(top + (i + 1) * step) + pad)
            im.crop((0, a, im.width, b)).save(OUT / f"p{page_no:03d}_{i + 1}.png")
        print(f"p{page_no:03d}", im.width, im.height)


if __name__ == "__main__":
    main()
