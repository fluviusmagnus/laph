"""Diff our transcription against Mistral OCR output, page by page.

Two signals per row:
  * token: content words (len>=6) absent from the whole page text;
  * line:  similarity between the row text and the best matching Mistral cell,
           after de-hyphenating and splitting table cells.
Rows failing either are written to work/mistral_diff/pNNN.txt for adjudication.

Usage: python tools/mistral_diff.py
"""

import csv
import difflib
import pathlib
import re
import sys
import unicodedata

ROOT = pathlib.Path(__file__).resolve().parents[1]
PAGES = ROOT / "pages"
MISTRAL = ROOT / "work" / "mistral"
OUT = ROOT / "work" / "mistral_diff"


def norm(text):
    text = text.replace("\u017f", "s").replace("f", "s").lower()
    text = unicodedata.normalize("NFD", text)
    text = "".join(c for c in text if not unicodedata.combining(c))
    return re.sub(r"[^a-zäöüß]+", "", text)


def cells(text):
    text = re.sub(r"-\s*\n\s*", "", text)
    out = []
    for raw in text.splitlines():
        for piece in raw.split("|"):
            piece = piece.strip()
            n = norm(piece)
            if len(n) >= 8:
                out.append((piece, n))
    return out


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    pages = [int(r["pdf_page"]) for r in csv.DictReader((PAGES/"index.csv").open(encoding="utf-8"))]
    total = flagged = 0
    summary = []
    for page in pages:
        md = MISTRAL / f"p{page:03d}.md"
        if not md.exists():
            continue
        text = md.read_text(encoding="utf-8")
        plain = re.sub(r"(\w)-\s+", r"\1", text)
        words = {norm(w) for w in re.findall(r"[A-Za-zÄÖÜäöüß]+", plain)}
        cands = cells(text)
        page_flags = []
        for r in csv.DictReader((PAGES/f"p{page:03d}.csv").open(encoding="utf-8")):
            for field in ("la", "de"):
                value = re.sub(r"<[^>]+>", "", r[field]).strip()
                nv = norm(value)
                if len(nv) < 10:
                    continue
                total += 1
                toks = [norm(w) for w in re.findall(r"[A-Za-zÄÖÜäöüß]+", value)]
                toks = [w for w in toks if len(w) >= 6]
                missing = sorted({w for w in toks if w not in words})
                best = max((difflib.SequenceMatcher(None, nv, nc).ratio() for _, nc in cands), default=0.0)
                if missing:
                    flagged += 1
                    page_flags.append((r["id"], field, round(best, 2), value, " ".join(missing)))
        if page_flags:
            summary.append((page, len(page_flags)))
            with (OUT/f"p{page:03d}.txt").open("w", encoding="utf-8") as f:
                for rid, field, best, value, missing in page_flags:
                    f.write(f"id={rid}\t{field}\tline={best:.0%}\t{value}\n\tabsent: {missing}\n")
    print(f"compared: {total}  flagged: {flagged}  pages: {len(summary)}")
    print(" ".join(f"p{p:03d}:{n}" for p, n in summary[:40]))


if __name__ == "__main__":
    main()
