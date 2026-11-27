"""Merge pages/pNNN.csv into de.csv and rebuild pages/index.csv.

Validates each page file against docs/FORMAT.md and reports problems instead of
silently fixing them. Existing de.csv is overwritten.
"""

import csv
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parents[1]
PAGES = ROOT / "pages"
DE = ROOT / "de.csv"
INDEX = PAGES / "index.csv"
TOC = ROOT / "toc.csv"
PAGEMAP = ROOT / "pagemap.csv"

HEADER = ["id", "class", "la", "de", "note", "info"]
INFO_VALUES = {"brace", "no-de", "xref", "page-brk", "check"}
# German abbreviations that must carry <de> tags inside the la column
DE_TOKENS = ("Ggs.", "sprichw.", "Vgl.")


def wrap_german(text):
    if not text or "<de>" in text and False:
        return text
    for tok in DE_TOKENS:
        pattern = re.compile(r"(?<!<de>)" + re.escape(tok))
        # only wrap if the token is not already between <de> and </de>
        out, pos = [], 0
        for m in pattern.finditer(text):
            inside = text.rfind("<de>", 0, m.start()) > text.rfind("</de>", 0, m.start())
            out.append(text[pos:m.start()])
            out.append(tok if inside else f"<de>{tok}</de>")
            pos = m.end()
        out.append(text[pos:])
        text = "".join(out)
    return text


def load_pagemap():
    if not PAGEMAP.exists():
        return {}
    with PAGEMAP.open(encoding="utf-8", newline="") as f:
        return {int(r["pdf_page"]): (int(r["book_page"]) if r["book_page"] else None, r["kind"])
                for r in csv.DictReader(f)}


def load_toc_classes():
    if not TOC.exists():
        return None
    with TOC.open(encoding="utf-8", newline="") as f:
        rows = list(csv.reader(f))
    return {r[0] for r in rows[1:] if r}


def main():
    toc = load_toc_classes()
    pagemap = load_pagemap()
    page_files = sorted(
        (int(m.group(1)), p)
        for p in PAGES.glob("p*.csv")
        if (m := re.fullmatch(r"p(\d{3})\.csv", p.name))
    )
    if not page_files:
        raise SystemExit("no pages/pNNN.csv found")

    problems = []
    merged = []
    stripped_parens = 0
    seen_la = []  # (page, [la...]) for duplicate detection
    index_rows = []
    next_id = 1

    for page, path in page_files:
        with path.open(encoding="utf-8", newline="") as f:
            rows = list(csv.reader(f))
        if not rows:
            problems.append(f"{path.name}: empty file")
            continue
        if rows[0] != HEADER:
            problems.append(f"{path.name}: header is {rows[0]}")
        body = rows[1:]
        la_list = [re.sub(r"\s+", " ", r[2]).strip() for r in body if len(r) == 6]
        for prev_page, prev_la in seen_la:
            if not la_list or not prev_la or abs(len(la_list) - len(prev_la)) > 2:
                continue
            same = sum(1 for a, b in zip(la_list, prev_la) if a == b)
            if same >= 0.9 * max(len(la_list), len(prev_la)):
                problems.append(
                    f"{path.name}: duplicate of p{prev_page:03d} "
                    f"({same}/{len(la_list)} identical la) — skipped"
                )
                dup = True
                break
        else:
            dup = False
        if dup:
            continue
        seen_la.append((page, la_list))
        seen_ids = []
        classes = []
        checks = 0
        for lineno, r in enumerate(body, 2):
            if len(r) != 6:
                problems.append(f"{path.name}:{lineno}: {len(r)} fields")
                continue
            rid, cls, la, de, note, info = r
            if not la.strip():
                problems.append(f"{path.name}:{lineno}: empty la")
            if "\u017f" in la + de + note:
                problems.append(f"{path.name}:{lineno}: long s U+017F left")
            for v in filter(None, (s.strip() for s in info.split(";"))):
                if v not in INFO_VALUES:
                    problems.append(f"{path.name}:{lineno}: bad info value {v!r}")
                if v == "check":
                    checks += 1
            for col_name, value in (("la", la), ("de", de), ("note", note)):
                if "\n" in value or "\t" in value:
                    problems.append(f"{path.name}:{lineno}: {col_name} has newline/tab")
                for tag in ("de", "la", "gr"):
                    if value.count(f"<{tag}>") != value.count(f"</{tag}>"):
                        problems.append(f"{path.name}:{lineno}: unbalanced <{tag}> in {col_name}")
            la = wrap_german(la)
            if la.startswith("(") and de.endswith(")") and "(" not in de[:-1]:
                la, de = la[1:].strip(), de[:-1].strip()
                stripped_parens += 1
            if toc is not None and cls and cls not in toc:
                problems.append(f"{path.name}:{lineno}: class {cls!r} not in toc.csv")
            seen_ids.append(rid)
            if cls:
                classes.append(cls)
            merged.append([str(next_id), cls, la, de, note, info])
            next_id += 1
        expected = [str(i) for i in range(1, len(body) + 1)]
        if seen_ids != expected:
            problems.append(f"{path.name}: id sequence broken")
        book_page, kind = pagemap.get(page, (page - 16, "unmapped"))
        if kind in ("duplicate", "repeat"):
            problems.append(f"{path.name}: page is a duplicate scan leaf of book page {book_page}")
        index_rows.append(
            [
                str(page),
                str(book_page) if book_page else "",
                classes[0] if classes else "",
                classes[-1] if classes else "",
                str(len(body)),
                str(checks),
            ]
        )

    with DE.open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, quoting=csv.QUOTE_ALL)
        w.writerow(HEADER)
        w.writerows(merged)

    with INDEX.open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, quoting=csv.QUOTE_ALL)
        w.writerow(["pdf_page", "book_page", "class_from", "class_to", "rows", "checks"])
        w.writerows(index_rows)

    print(f"pages: {len(index_rows)}  rows: {len(merged)}  -> {DE.relative_to(ROOT)}")
    if stripped_parens:
        print(f"cross-column parentheses stripped: {stripped_parens}")
    if problems:
        print(f"problems: {len(problems)}")
        for p in problems:
            print("  -", p)
    else:
        print("problems: none")


if __name__ == "__main__":
    main()
