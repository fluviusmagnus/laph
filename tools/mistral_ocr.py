"""Run Mistral OCR on scanned pages and save the returned Markdown.

Mistral OCR is API-only (no local weights), so this needs MISTRAL_API_KEY.
Usage: MISTRAL_API_KEY=... python tools/mistral_ocr.py 17 18
"""

import base64
import json
import os
import pathlib
import sys
import urllib.request

import pymupdf

ROOT = pathlib.Path(__file__).resolve().parents[1]
PDF = ROOT / "Meissner - Lateinische Phraseologie.pdf"
OUT = ROOT / "work" / "mistral"
API = "https://api.mistral.ai/v1/ocr"


KEY = ""


def ocr_page(doc, page_no, dpi=300):
    pix = doc[page_no - 1].get_pixmap(dpi=dpi)
    png = pix.tobytes("png")
    payload = {
        "model": "mistral-ocr-latest",
        "document": {
            "type": "image_url",
            "image_url": "data:image/png;base64," + base64.b64encode(png).decode(),
        },
        "include_image_base64": False,
    }
    req = urllib.request.Request(
        API,
        data=json.dumps(payload).encode(),
        headers={
            "Authorization": f"Bearer {KEY}",
            "Content-Type": "application/json",
        },
    )
    with urllib.request.urlopen(req, timeout=180) as resp:
        data = json.load(resp)
    return "\n\n---PAGE---\n\n".join(p.get("markdown", "") for p in data.get("pages", []))


def load_key():
    if os.environ.get("MISTRAL_API_KEY"):
        return os.environ["MISTRAL_API_KEY"]
    path = ROOT / "work" / ".mistral_key"
    if path.exists():
        return path.read_text(encoding="utf-8").strip()
    raise SystemExit("MISTRAL_API_KEY not set")


def main():
    global KEY
    KEY = load_key()
    start = int(sys.argv[1]) if len(sys.argv) > 1 else 17
    end = int(sys.argv[2]) if len(sys.argv) > 2 else start
    doc = pymupdf.open(PDF)
    OUT.mkdir(parents=True, exist_ok=True)
    for page in range(start, end + 1):
        text = ocr_page(doc, page)
        (OUT / f"p{page:03d}.md").write_text(text, encoding="utf-8")
        print(f"p{page:03d} chars={len(text)}")
        print(text[:400])


if __name__ == "__main__":
    main()
