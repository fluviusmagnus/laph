"""Merge zh/pNNN.csv into zh.csv using pages/index.csv for global ids.

pages/index.csv is authoritative for which pages took part in the merge and how
many rows each contributed (it already drops duplicate scan leaves), so the
global id of page-internal row k is (sum of earlier rows) + k. Only translated
rows are written; untranslated ids stay absent until their page is done.
"""

import csv
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parents[1]
PAGES = ROOT / "pages"
ZH = ROOT / "zh"
OUT = ROOT / "zh.csv"
DE = ROOT / "de.csv"
NOTE = ROOT / "note"


def load_brace_translations(directory):
    path = directory / "brace.csv"
    if not path.exists():
        return {}
    translations = {}
    with path.open(encoding="utf-8", newline="") as file:
        reader = csv.DictReader(file)
        if reader.fieldnames != ["id", "zh"]:
            raise ValueError(f"{path.name}: expected id,zh header")
        for row in reader:
            gid, zh = row["id"], row["zh"]
            if None in row or not gid or not gid.isdecimal() or not zh or not zh.strip():
                raise ValueError(f"{path.name}:{reader.line_num}: invalid translation")
            if gid in translations:
                raise ValueError(f"{path.name}:{reader.line_num}: duplicate id {gid}")
            translations[gid] = zh
    return translations


def load_notes():
    """note/part*.csv then note/fix*.csv (fix wins), keyed by global id."""
    rows = {}
    for pattern in ("part*.csv", "fix*.csv"):
        for p in sorted(NOTE.glob(pattern)):
            with p.open(encoding="utf-8", newline="") as f:
                for r in csv.DictReader(f):
                    if r.get("note_zh", "").strip():
                        rows[r["id"]] = re.sub(r"\s+", " ", r["note_zh"]).strip()
    return rows


def main():
    notes = load_notes()
    try:
        brace_translations = load_brace_translations(ZH)
    except ValueError as error:
        raise SystemExit(str(error)) from error
    with (PAGES / "index.csv").open(encoding="utf-8", newline="") as f:
        index = list(csv.DictReader(f))
    de_info = {}
    with DE.open(encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            de_info[r["id"]] = r["info"].split(";")
    for gid in brace_translations:
        if "brace" not in de_info.get(gid, ()):
            raise SystemExit(f"brace.csv: id {gid} is not a brace entry")

    footnote = re.compile(r"\*+[\)）]|†[\)）]")

    def clean_note_marks(zh):
        zh = footnote.sub("", zh).replace("Anm.", "注")
        # book-internal refs keep the Roman numeral but use a full-width comma
        zh = re.sub(r"(见 [IVX]+), (\d+)", r"\1，\2", zh)
        # `nicht X` in the German column is a usage warning: render it as 不用
        zh = re.sub(r"并不是\s*(<la>)", r"不用 \1", zh)
        zh = re.sub(r"不是\s*(<la>)", r"不用 \1", zh)
        # stray Markdown backticks from the review pass
        return zh.replace("`", "")

    def strip_cross_column(zh, la, de):
        """Drop the cross-column parentheses (FORMAT.md 6.8): `(` in la, `)` in de."""
        if not (la.startswith("(") and de.endswith(")") and "(" not in de[:-1]):
            return zh
        if zh.startswith("（") and zh.endswith("）"):
            return zh[1:-1]
        if zh.endswith("）"):
            return zh[:-1]
        return zh

    out = []
    offset = 0
    missing_pages = []
    for item in index:
        page = int(item["pdf_page"])
        rows = int(item["rows"])
        path = ZH / f"p{page:03d}.csv"
        if path.exists():
            with path.open(encoding="utf-8", newline="") as f:
                rdr = list(csv.reader(f))
            if rdr and rdr[0] != ["id", "zh"]:
                raise SystemExit(f"{path.name}: bad header {rdr[0]}")
            src = {}
            with (PAGES / f"p{page:03d}.csv").open(encoding="utf-8", newline="") as f:
                for r in csv.DictReader(f):
                    src[r["id"]] = (r["la"], r["de"])
            for rid, zh in rdr[1:]:
                gid = str(offset + int(rid))
                if not zh.strip():
                    note = notes.get(gid, "")
                    if note:
                        out.append([gid, "", note])
                    continue
                if gid not in de_info:
                    raise SystemExit(f"{path.name}: id {rid} -> global {gid} missing in de.csv")
                la, de = src.get(rid, ("", ""))
                zh = brace_translations.pop(gid, zh)
                zh = clean_note_marks(strip_cross_column(zh, la, de))
                out.append([gid, zh, notes.get(gid, "")])
        else:
            missing_pages.append(page)
        offset += rows

    if brace_translations:
        raise SystemExit(f"brace.csv: ids without a shared translation: {', '.join(brace_translations)}")
    with OUT.open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, quoting=csv.QUOTE_ALL, lineterminator="\n")
        w.writerow(["id", "zh", "note_zh"])
        w.writerows(out)

    total = len(de_info)
    filled = sum(1 for r in out if r[2])
    print(f"zh.csv: {len(out)}/{total} rows ({len(out)/total:.1%}); note_zh: {filled}")
    if missing_pages:
        print(f"pages without zh: {len(missing_pages)}")


if __name__ == "__main__":
    main()
