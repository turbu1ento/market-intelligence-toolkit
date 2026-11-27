#!/usr/bin/env python3
"""Compare two mi-metrics/1 files (any module) and print a Markdown change table.

  python diff_metrics.py OLD.json NEW.json [--metrics a,b,c] [--out diff.md]

Per-day rates use the two collection times, so they are averages over that window; they are shown
only for metrics the collector marks as "counter" in `metric_kinds` and windows of at least one day.
Two readings are not a trend. Exit codes: 0 ok, 1 bad input.
"""
from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime


def load(p: str) -> dict:
    d = json.load(open(p, encoding="utf-8"))
    if d.get("schema") != "mi-metrics/1":
        raise SystemExit(f"error: {p} is not an mi-metrics/1 file")
    return d


def t(s: str) -> datetime:
    return datetime.fromisoformat(s.replace("Z", "+00:00"))


def num(v) -> str:
    if v is None:
        return "—"
    if isinstance(v, float) and abs(v) < 10:
        return f"{v:.3g}"
    return f"{v:,.0f}" if isinstance(v, (int, float)) else str(v)


def diff(old: dict, new: dict, only: list[str] | None) -> str:
    days = (t(new["collected_at"]) - t(old["collected_at"])).total_seconds() / 86400
    o = {e["id"]: e for e in old["entities"]}
    n = {e["id"]: e for e in new["entities"]}
    keys = only or sorted({k for e in [*o.values(), *n.values()] for k, v in e["metrics"].items()
                           if isinstance(v, (int, float))})
    out = ["# Metric changes", "",
           f"- Module: {new.get('module')} · baseline {old['collected_at']} → current {new['collected_at']} ({days:.1f} days)",
           "- Values are as collected (see each file's `sources`). Per-day = change ÷ days between readings.", ""]
    if days <= 0:
        out.append("> Warning: the current file is not newer than the baseline.\n")
    # Per-day rates only make sense for cumulative counters (visits, downloads) and windows of at
    # least a day; for levels such as live CCU or prices a "per day" number is an extrapolation artefact.
    kinds = {**old.get("metric_kinds", {}), **new.get("metric_kinds", {})}
    if days < 1:
        out.append("> Window under one day: per-day rates are not shown.\n")
    out += ["| Entity | Metric | Then | Now | Change | % | Per day |", "|---|---|---:|---:|---:|---:|---:|"]
    for eid in dict.fromkeys([*o, *n]):
        a, b = o.get(eid), n.get(eid)
        if not a or not b:
            out.append(f"| {(a or b)['name']} | — | {'present' if a else 'absent'} | {'present' if b else 'absent'} | | | |")
            continue
        for k in keys:
            x, y = a["metrics"].get(k), b["metrics"].get(k)
            if not isinstance(x, (int, float)) or not isinstance(y, (int, float)):
                continue
            d = y - x
            p = f"{d / x * 100:+.1f}%" if x else "—"
            pd = num(d / days) if days >= 1 and kinds.get(k) == "counter" else "—"
            out.append(f"| {b['name']} | {k} | {num(x)} | {num(y)} | {num(d)} | {p} | {pd} |")
    return "\n".join(out) + "\n"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("old"); ap.add_argument("new")
    ap.add_argument("--metrics", help="comma-separated metric names to include")
    ap.add_argument("--out")
    a = ap.parse_args()
    md = diff(load(a.old), load(a.new), a.metrics.split(",") if a.metrics else None)
    if a.out:
        open(a.out, "w", encoding="utf-8").write(md)
        print(f"wrote {a.out}", file=sys.stderr)
    else:
        sys.stdout.reconfigure(encoding="utf-8")
        print(md)
    return 0


if __name__ == "__main__":
    sys.exit(main())
