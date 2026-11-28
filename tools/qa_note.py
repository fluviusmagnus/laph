"""Validate note.csv against de.csv."""

import csv
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
DE = ROOT / "de.csv"


def main():
    de = {r["id"]: r for r in csv.DictReader((DE).open(encoding="utf-8", newline=""))}
    want = {i: r for i, r in de.items() if r["note"].strip()}
    with (ROOT / "note.csv").open(encoding="utf-8", newline="") as f:
        got = {r["id"]: r["note_zh"] for r in csv.DictReader(f)}

    problems = []
    for gid, r in want.items():
        zh = got.get(gid, "").strip()
        if not zh:
            problems.append(f"{gid}: missing")
            continue
        m = re.match(r"(\*+\))", r["note"])
        if m and not zh.startswith(m.group(1)):
            problems.append(f"{gid}: prefix {m.group(1)} lost")
        for tag in ("la", "gr", "de"):
            if zh.count(f"<{tag}>") != zh.count(f"</{tag}>"):
                problems.append(f"{gid}: unbalanced <{tag}>")
        if "\t" in zh or "\n" in zh:
            problems.append(f"{gid}: tab/newline")
        if re.search(r"[\u4e00-\u9fff][,;:?!]", zh):
            problems.append(f"{gid}: half-width punctuation")
    extra = set(got) - set(want)
    if extra:
        problems.append(f"extra ids: {sorted(extra)[:5]}")

    print(f"translated: {sum(1 for v in got.values() if v.strip())}/{len(want)}")
    if problems:
        print(f"problems: {len(problems)}")
        for p in problems[:25]:
            print("  -", p)
        sys.exit(1)
    print("problems: none")


if __name__ == "__main__":
    main()
