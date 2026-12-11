"""Validate zh/pNNN.csv against docs/ZH.md and report coverage per chapter."""

import csv
import pathlib
import re
import sys

if __package__:
    from .merge_zh import load_brace_translations
else:
    from merge_zh import load_brace_translations

ROOT = pathlib.Path(__file__).resolve().parents[1]
PAGES = ROOT / "pages"
ZH = ROOT / "zh"
DE = ROOT / "de.csv"
TAGS = ("la", "gr", "de")


def translation_problems(zh):
    if "\t" in zh or "\n" in zh:
        yield "has tab/newline"
    if "\u017f" in zh:
        yield "keeps long s"
    for tag in TAGS:
        if zh.count(f"<{tag}>") != zh.count(f"</{tag}>"):
            yield f"unbalanced <{tag}>"
    if re.search(r"</?[a-z]{2,}>", zh) and not re.search(r"</?(la|gr|de)>", zh):
        yield "illegal tag"
    plain = re.sub(r"<[a-z]{2}>.*?</[a-z]{2}>", "", zh)
    latin = sum(1 for ch in plain if ch.isascii() and ch.isalpha())
    if plain and latin / len(plain) > 0.4:
        yield f"looks untranslated: {zh[:40]!r}"


def main():
    with (PAGES / "index.csv").open(encoding="utf-8", newline="") as f:
        index = list(csv.DictReader(f))
    de = {}
    with DE.open(encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            de[r["id"]] = r

    problems = []
    try:
        brace_translations = load_brace_translations(ZH)
    except ValueError as error:
        raise SystemExit(str(error)) from error
    seen = {}  # global id -> zh
    translated = 0
    by_class = {}  # class -> [translated, total]
    for r in de.values():
        c = r["class"]
        by_class.setdefault(c, [0, 0])
        if "no-de" not in r["info"] and "xref" not in r["info"]:
            by_class[c][1] += 1

    offset = 0
    for item in index:
        page = int(item["pdf_page"])
        rows = int(item["rows"])
        path = ZH / f"p{page:03d}.csv"
        if path.exists():
            with path.open(encoding="utf-8", newline="") as f:
                recs = list(csv.reader(f))
            if not recs or recs[0] != ["id", "zh"]:
                problems.append(f"{path.name}: header must be id,zh")
                recs = recs[1:] if recs else []
            else:
                recs = recs[1:]
            ids = [int(r[0]) for r in recs if len(r) == 2]
            if ids != list(range(1, rows + 1)):
                problems.append(f"{path.name}: ids != 1..{rows} (got {len(ids)} rows)")
            for r in recs:
                if len(r) != 2:
                    problems.append(f"{path.name}: {len(r)} fields")
                    continue
                rid, zh = r
                gid = str(offset + int(rid))
                d = de.get(gid)
                if d is None:
                    problems.append(f"{path.name}: id {rid} has no de.csv row")
                    continue
                if not zh.strip():
                    if d["de"].strip():
                        problems.append(f"{path.name}: id {rid} empty zh (de is not empty)")
                    continue
                seen[gid] = zh
                problems.extend(f"{path.name}: id {rid} {issue}" for issue in translation_problems(zh))
                if "no-de" not in d["info"] and "xref" not in d["info"]:
                    translated += 1
                    by_class[d["class"]][0] += 1
        offset += rows

    # brace groups: identical German must yield identical Chinese
    groups = {}
    for gid, r in de.items():
        if "brace" in r["info"] and r["de"].strip():
            groups.setdefault(r["de"], []).append(gid)
    for src, gids in groups.items():
        vals = {seen[g] for g in gids if g in seen}
        if len(vals) > 1:
            problems.append(f"brace {src!r}: inconsistent zh {sorted(vals)}")

    translatable = sum(
        1 for r in de.values() if "no-de" not in r["info"] and "xref" not in r["info"]
    )
    with (ROOT / "zh.csv").open(encoding="utf-8", newline="") as f:
        zc = {r["id"]: r for r in csv.DictReader(f)}
    for gid, zh in brace_translations.items():
        problems.extend(f"brace.csv: id {gid} {issue}" for issue in translation_problems(zh))
        if "brace" not in de.get(gid, {}).get("info", "").split(";") or gid not in seen:
            problems.append(f"brace.csv: id {gid} has no shared brace translation")
        if zc.get(gid, {}).get("zh") != zh:
            problems.append(f"brace.csv: id {gid} differs from zh.csv")
    for gid, d in de.items():
        if not d["note"].strip():
            continue
        note = zc.get(gid, {}).get("note_zh", "").strip()
        if not note:
            problems.append(f"note_zh missing for id {gid}")
            continue
        m = re.match(r"(\*+\))", d["note"])
        if m and not note.startswith(m.group(1)):
            problems.append(f"id {gid}: note prefix {m.group(1)} lost")
        for tag in TAGS:
            if note.count(f"<{tag}>") != note.count(f"</{tag}>"):
                problems.append(f"id {gid}: note unbalanced <{tag}>")
        if re.search(r"[\u4e00-\u9fff][,;:?!]", note):
            problems.append(f"id {gid}: note half-width punctuation")

    print(f"translated: {translated}/{translatable} ({translated/translatable:.1%})")
    gaps = [(c, t, n) for c, (t, n) in sorted(by_class.items()) if t < n]
    if gaps:
        print("chapters with gaps (class, done/total):")
        for c, t, n in gaps[:30]:
            print(f"  {c}: {t}/{n}")
        if len(gaps) > 30:
            print(f"  ... {len(gaps) - 30} more")
    if problems:
        print(f"problems: {len(problems)}")
        for p in problems:
            print("  -", p)
        sys.exit(1)
    print("problems: none")


if __name__ == "__main__":
    main()
