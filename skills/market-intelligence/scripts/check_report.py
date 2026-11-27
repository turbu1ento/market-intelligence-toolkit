#!/usr/bin/env python3
"""Check a study folder against the evidence standard (references/evidence-standard.md §6).

  python check_report.py STUDY_FOLDER [--strict]

Errors: missing frontmatter keys, cited source IDs absent from sources.md, sources without URL or
accessed date, untagged numeric lines, [V]/[E]/[C] without a source ID, missing Limitations or
Conflicts section. Warnings: stale data, few sources, no skill-run log.
--strict turns warnings into errors. Exit codes: 0 pass, 1 errors, 2 usage.
"""
from __future__ import annotations

import argparse
import re
import sys
from datetime import date
from pathlib import Path

REQUIRED_FM = ["title", "module", "research_date", "data_as_of", "language", "status"]
TAG = re.compile(r"\[(V|E|C|H|\?)\]")
NEEDS_SRC = re.compile(r"\[(V|E|C)\]")
SRC = re.compile(r"\bS(\d{1,4})\b")
# A local file reference inside one table cell: at least one path separator and a data/document
# extension. Spaces are allowed because note and report titles often contain them; matching per
# cell keeps a sentence elsewhere in the row from being mistaken for a path.
LOCAL_PATH = re.compile(r"(?:^|[\s(`])(?:[A-Za-z]:)?[^\s|`()][^|`()]*[/\\][^|`()]*\.(?:json|md|csv|ya?ml|txt|tsv)\b", re.I)
EXEMPT_HEADING = re.compile(r"mi:method|\bmethod\b|yöntem|verification|claim safety|doğrulama", re.I)
# Section markers (template) or localized heading aliases.
SECTIONS = {
    "limitations": ["limitations", "sınırlılıklar", "sınırlamalar", "kısıtlar", "limitaciones", "einschränkungen"],
    "conflicts": ["conflicts", "çelişkiler", "çatışan bulgular", "conflictos", "widersprüche"],
}
# Lines whose digits are only dates, IDs, versions, list numbers or URLs.
BENIGN = [r"\b\d{4}-\d{2}-\d{2}(T[\d:]+Z?)?\b", r"\b\d{1,2}\.?\s+[^\W\d_]{3,12}\s+(19|20)\d{2}\b",r"\bS\d+\b", r"https?://\S+", r"`[^`]*`", r"\bv?\d+\.\d+\.\d+\b",
          r"^\s*\d+[.)]\s", r"^\s*\|\s*\d+\s*\|", r"\b(19|20)\d{2}\b", r"\(\s*[\w./-]*\d[\w./-]*\s*\)"]


def frontmatter(text: str) -> tuple[dict, int]:
    m = re.match(r"^---\r?\n(.*?)\r?\n---\r?\n", text, re.S)
    if not m:
        return {}, 0
    fm = {}
    for line in m.group(1).splitlines():
        if ":" in line and not line.startswith((" ", "#")):
            k, _, v = line.partition(":")
            fm[k.strip()] = re.sub(r"\s+#.*$", "", v).strip().strip("'\"")
    return fm, m.group(0).count("\n")


def source_table(path: Path) -> tuple[dict[str, dict], list[str]]:
    rows, errs = {}, []
    if not path.is_file():
        return rows, ["sources.md missing"]
    in_main = True
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.startswith("## "):
            in_main = False
        if not in_main or not line.startswith("|"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if not cells or not re.fullmatch(r"S\d+", cells[0]):
            continue
        rows[cells[0]] = {"cells": cells}
        joined = " ".join(cells[1:])
        if not (re.search(r"https?://", joined) or any(LOCAL_PATH.search(c) for c in cells[1:])):
            errs.append(f"sources.md {cells[0]}: no URL or file path")
        if not re.search(r"\d{4}-\d{2}-\d{2}", joined):
            errs.append(f"sources.md {cells[0]}: no accessed date (YYYY-MM-DD)")
    return rows, errs


def has_section(text: str, key: str) -> bool:
    if f"<!-- mi:{key} -->" in text:
        return True
    heads = [h.lower() for h in re.findall(r"^#{2,3}\s+(.+?)\s*$", text, re.M)]
    return any(any(alias in h for alias in SECTIONS[key]) for h in heads)


def numeric_untagged(line: str) -> bool:
    s = line
    for pat in BENIGN:
        s = re.sub(pat, " ", s, flags=re.M)
    return bool(re.search(r"\d", s)) and not TAG.search(line)


def check(folder: Path) -> tuple[list[str], list[str]]:
    errs, warns = [], []
    rep = folder / "report.md"
    if not rep.is_file():
        return [f"{rep} missing"], []
    text = rep.read_text(encoding="utf-8")
    fm, fm_lines = frontmatter(text)
    for k in REQUIRED_FM:
        if not fm.get(k) or fm[k] in ("YYYY-MM-DD", '""'):
            errs.append(f"frontmatter '{k}' missing or placeholder")
    for k in ("limitations", "conflicts"):
        if not has_section(text, k):
            errs.append(f"no {k} section (heading or <!-- mi:{k} --> marker)")

    sources, serrs = source_table(folder / "sources.md")
    errs += serrs
    cited = set()
    lines = text.splitlines()
    in_code = False
    exempt_level = 0  # heading level of the exempt section we are inside; 0 = none
    for i, line in enumerate(lines, 1):
        if i <= fm_lines:
            continue
        if line.strip().startswith("```"):
            in_code = not in_code
            continue
        if in_code:
            continue
        heading = re.match(r"^\s*(#{1,6})\s", line)
        if heading:
            # Method and verification sections talk *about* claims (tools, paths, verdict tallies such as
            # storm-verify's appended section); they and all their subsections are exempt from tagging.
            # Source IDs there still count as citations.
            level = len(heading.group(1))
            if exempt_level and level > exempt_level:
                continue  # a subsection of an exempt section stays exempt
            exempt_level = level if EXEMPT_HEADING.search(line) else 0
            continue
        in_method = exempt_level > 0
        if line.strip().startswith("<!--") or re.fullmatch(r"\s*\|?[\s:|-]+\|?\s*", line):
            continue
        ids = {f"S{n}" for n in SRC.findall(line)}
        cited |= ids
        if in_method:
            continue
        prev = lines[i - 2].strip() if i > 1 else ""
        if line.strip().startswith("|") and not prev.startswith("|"):
            continue  # table header row
        if numeric_untagged(line):
            errs.append(f"report.md:{i}: number without evidence tag: {line.strip()[:90]}")
        if NEEDS_SRC.search(line) and not ids and "[?]" not in line:
            errs.append(f"report.md:{i}: [V]/[E]/[C] without a source ID: {line.strip()[:90]}")
    for s in sorted(cited - set(sources), key=lambda x: int(x[1:])):
        errs.append(f"{s} cited in report.md but not in sources.md")
    if len(sources) < 3:
        warns.append(f"only {len(sources)} sources listed")
    unused = set(sources) - cited
    if unused:
        warns.append(f"sources never cited in report.md: {', '.join(sorted(unused, key=lambda x: int(x[1:])))}")
    src_text = (folder / "sources.md").read_text(encoding="utf-8") if (folder / "sources.md").is_file() else ""
    if "## Skill runs" in src_text and not re.search(r"## Skill runs.*?\n\|[^|\n]*\w[^|\n]*\|.*\n\|[^-]", src_text, re.S):
        warns.append("no skill runs logged (fine if none were used; say so in Method)")
    try:
        age = (date.today() - date.fromisoformat(fm.get("data_as_of", ""))).days
        if age > int(fm.get("fresh_days") or 30):
            warns.append(f"data_as_of is {age} days old (fresh_days {fm.get('fresh_days') or 30})")
    except ValueError:
        pass
    return errs, warns


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("folder")
    ap.add_argument("--strict", action="store_true")
    a = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    errs, warns = check(Path(a.folder))
    for w in warns:
        print(f"warning: {w}")
    for e in errs:
        print(f"error: {e}")
    bad = len(errs) + (len(warns) if a.strict else 0)
    print(f"check_report: {'PASS' if not bad else 'FAIL'} — {len(errs)} error(s), {len(warns)} warning(s)")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
