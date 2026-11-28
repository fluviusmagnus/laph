"""Print a side-by-side listing of our transcription and Mistral OCR for pages.

Usage: python tools/compare_page.py 60 62
"""

import csv
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
PAGES = ROOT / "pages"
MISTRAL = ROOT / "work" / "mistral"


def main():
    start, end = int(sys.argv[1]), int(sys.argv[2])
    for page in range(start, end + 1):
        csv_path = PAGES / f"p{page:03d}.csv"
        md_path = MISTRAL / f"p{page:03d}.md"
        if not csv_path.exists():
            print(f"\n##### p{page:03d}: 没有页文件（可能是重扫叶）")
            continue
        print(f"\n##### p{page:03d}")
        print("--- 我们的 CSV ---")
        for r in csv.DictReader(csv_path.open(encoding="utf-8")):
            note = f"  [note] {r['note'][:60]}" if r["note"] else ""
            info = f"  [{r['info']}]" if r["info"] else ""
            print(f"{r['id']:>3} {r['class']:<7} {r['la']}  ||  {r['de']}{info}{note}")
        print("--- Mistral OCR ---")
        if md_path.exists():
            print(md_path.read_text(encoding="utf-8").strip())
        else:
            print("(缺少 OCR 结果)")


if __name__ == "__main__":
    main()
