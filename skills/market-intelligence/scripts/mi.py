#!/usr/bin/env python3
"""Market Intelligence core helper: config, modules, studies, index, scoring, module lint.

  python mi.py config                      resolved settings
  python mi.py modules                     list modules found
  python mi.py prior "words"               earlier studies matching words
  python mi.py new "Title" --module ID     scaffold a dated study folder
  python mi.py index                       rebuild <research_root>/INDEX.md
  python mi.py score scores.json --module ID
  python mi.py lint-module PATH            check a module folder

Standard library only. Exit codes: 0 ok, 1 problem found, 2 usage error.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import sys
import unicodedata
from datetime import date
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent.parent
DEFAULTS = {
    "research_root": "market-research",
    "report_language": "",
    "profile": {},
    "module_paths": [],
    "integrations": {"prefer": [], "avoid": []},
}
CORE_WEIGHTS = {"demand": 0.20, "competition_gap": 0.20, "growth": 0.10, "monetization": 0.15,
                "reach": 0.10, "feasibility": 0.15, "risk": 0.10}
STUDY_TEMPLATES = ["brief.md", "sources.md", "report.md", "verification-log.md"]


# ---------- config ----------
def find_config(explicit: str | None) -> Path | None:
    if explicit:
        return Path(explicit)
    if os.environ.get("MI_CONFIG"):
        return Path(os.environ["MI_CONFIG"])
    d = Path.cwd().resolve()
    for p in [d, *d.parents]:
        if (p / ".market-intel.json").is_file():
            return p / ".market-intel.json"
    home = Path.home() / ".market-intel.json"
    return home if home.is_file() else None


def load_config(explicit: str | None = None) -> dict:
    path = find_config(explicit)
    cfg = json.loads(json.dumps(DEFAULTS))
    base = Path.cwd()
    if path:
        with open(path, encoding="utf-8") as f:
            user = json.load(f)
        for k, v in user.items():
            if isinstance(v, dict) and isinstance(cfg.get(k), dict):
                cfg[k].update(v)
            else:
                cfg[k] = v
        base = path.parent
    root = Path(cfg["research_root"])
    cfg["research_root"] = str(root if root.is_absolute() else (base / root).resolve())
    cfg["module_paths"] = [str(p if Path(p).is_absolute() else (base / p).resolve()) for p in cfg["module_paths"]]
    cfg["_config_file"] = str(path) if path else None
    return cfg


# ---------- frontmatter ----------
def frontmatter(text: str) -> dict:
    """Tiny YAML-subset reader: key: value, key: [a, b], {a: 1}. Enough for our files."""
    m = re.match(r"^---\r?\n(.*?)\r?\n---", text, re.S)
    if not m:
        return {}
    out: dict = {}
    for line in m.group(1).splitlines():
        if not line.strip() or line.lstrip().startswith("#") or line.startswith((" ", "\t")):
            continue
        k, _, v = line.partition(":")
        v = re.sub(r"\s+#.*$", "", v).strip()
        if v.startswith("[") and v.endswith("]"):
            out[k.strip()] = [x.strip().strip("'\"") for x in v[1:-1].split(",") if x.strip()]
        elif v.startswith("{") and v.endswith("}"):
            d = {}
            for part in v[1:-1].split(","):
                if ":" in part:
                    a, _, b = part.partition(":")
                    b = b.strip()
                    d[a.strip()] = int(b) if b.isdigit() else b
            out[k.strip()] = d
        else:
            out[k.strip()] = v.strip("'\"")
    return out


# ---------- modules ----------
def module_dirs(cfg: dict) -> list[Path]:
    roots = [SKILL_DIR / "modules", *map(Path, cfg["module_paths"])]
    found = []
    for r in roots:
        if r.is_dir():
            found += sorted(p for p in r.iterdir() if (p / "MODULE.md").is_file() and not p.name.startswith("_"))
    return found


def modules(cfg: dict) -> dict[str, dict]:
    out = {}
    for d in module_dirs(cfg):
        fm = frontmatter((d / "MODULE.md").read_text(encoding="utf-8"))
        mid = fm.get("id", d.name)
        if mid in out:
            print(f"warning: duplicate module id {mid} at {d} (keeping {out[mid]['path']})", file=sys.stderr)
            continue
        fm["path"] = str(d)
        out[mid] = fm
    return out


# ---------- studies ----------
def slugify(s: str, n: int = 50) -> str:
    s = unicodedata.normalize("NFKD", s.replace("ı", "i").replace("İ", "I"))
    s = "".join(c for c in s if not unicodedata.combining(c)).lower()
    s = re.sub(r"[^a-z0-9]+", "-", s).strip("-")
    return s[:n].rstrip("-") or "study"


def studies(cfg: dict) -> list[dict]:
    root = Path(cfg["research_root"])
    out = []
    if not root.is_dir():
        return out
    for rep in root.glob("*/*/report.md"):
        fm = frontmatter(rep.read_text(encoding="utf-8"))
        out.append({"path": str(rep.parent), "rel": rep.parent.relative_to(root).as_posix(),
                    "title": fm.get("title", rep.parent.name), "module": fm.get("module", rep.parent.parent.name),
                    "research_date": fm.get("research_date", ""), "status": fm.get("status", ""),
                    "data_as_of": fm.get("data_as_of", "")})
    return sorted(out, key=lambda s: (s["research_date"], s["rel"]), reverse=True)


def cmd_new(cfg: dict, title: str, module: str | None, when: str | None) -> int:
    mods = modules(cfg)
    if module and module not in mods and module != "core":
        print(f"error: unknown module '{module}'. Known: {', '.join(mods) or 'none'} (or 'core')", file=sys.stderr)
        return 2
    mod = module or "core"
    day = when or date.today().isoformat()
    base = Path(cfg["research_root"]) / mod / f"{day}-{slugify(title)}"
    folder, n = base, 2
    while folder.exists():
        folder = base.with_name(f"{base.name}-v{n}")
        n += 1
    (folder / "data").mkdir(parents=True)
    (folder / "skill-runs").mkdir()
    lang = cfg.get("report_language", "")
    for t in STUDY_TEMPLATES:
        text = (SKILL_DIR / "templates" / t).read_text(encoding="utf-8")
        text = (text.replace('title: ""', f'title: "{title}"').replace('module: ""', f'module: "{mod}"')
                .replace("YYYY-MM-DD", day).replace('language: ""', f'language: "{lang}"'))
        name = "verification.md" if t == "verification-log.md" else t
        (folder / name).write_text(text, encoding="utf-8")
    print(folder)
    return 0


def cmd_index(cfg: dict) -> int:
    root = Path(cfg["research_root"])
    root.mkdir(parents=True, exist_ok=True)
    rows = studies(cfg)
    lines = ["# Market research index", "", "Generated by `mi.py index`. Newest first.", "",
             "| Date | Module | Study | Status | Data as of |", "|---|---|---|---|---|"]
    for s in rows:
        lines.append(f"| {s['research_date']} | {s['module']} | [{s['title']}]({s['rel']}/report.md) | "
                     f"{s['status']} | {s['data_as_of']} |")
    (root / "INDEX.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"{root / 'INDEX.md'}: {len(rows)} studies")
    return 0


def cmd_prior(cfg: dict, words: str) -> int:
    terms = [slugify(w) for w in words.split() if len(w) > 2]
    hits = []
    for s in studies(cfg):
        hay = slugify(s["title"] + " " + s["rel"], 500)
        score = sum(t in hay for t in terms)
        if score:
            hits.append((score, s))
    if not hits:
        print("no earlier studies match")
        return 0
    for score, s in sorted(hits, key=lambda x: (-x[0], x[1]["research_date"])):
        print(f"{s['research_date']}  [{s['module']}]  {s['title']}  ->  {s['path']}  (data as of {s['data_as_of']})")
    return 0


# ---------- scoring ----------
def weights_for(cfg: dict, module: str | None) -> tuple[dict, dict]:
    labels = {k: k.replace("_", " ").title() for k in CORE_WEIGHTS}
    if module:
        mods = modules(cfg)
        if module not in mods:
            raise SystemExit(f"error: unknown module {module}")
        sc = mods[module].get("scoring")
        if sc:
            data = json.loads((Path(mods[module]["path"]) / sc).read_text(encoding="utf-8"))
            return ({c["id"]: c["weight"] for c in data["criteria"]},
                    {c["id"]: c.get("label", c["id"]) for c in data["criteria"]})
    return dict(CORE_WEIGHTS), labels


def cmd_score(cfg: dict, path: str, module: str | None) -> int:
    w, labels = weights_for(cfg, module)
    if abs(sum(w.values()) - 1) > 1e-6:
        print(f"error: weights sum to {sum(w.values()):.3f}, not 1", file=sys.stderr)
        return 1
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    opts = data.get("options", {})
    problems = []
    for name, sc in opts.items():
        for k in w:
            v = sc.get(k)
            if not isinstance(v, (int, float)) or not 1 <= v <= 5:
                problems.append(f"{name}: '{k}' must be 1-5 (got {v!r})")
        for k in sc:
            if k not in w:
                problems.append(f"{name}: unknown criterion '{k}'")
    if problems:
        print("\n".join(problems), file=sys.stderr)
        return 1
    totals = {n: sum(w[k] * sc[k] for k in w) for n, sc in opts.items()}
    order = sorted(totals, key=totals.get, reverse=True)
    head = "| Criterion | Weight | " + " | ".join(order) + " |"
    out = [head, "|---|---:|" + "---:|" * len(order)]
    for k in w:
        out.append(f"| {labels[k]} | {w[k]:.2f} | " + " | ".join(str(opts[n][k]) for n in order) + " |")
    out.append("| **Weighted total [H]** | 1.00 | " + " | ".join(f"**{totals[n]:.1f}**" for n in order) + " |")
    ties = [(a, b) for i, a in enumerate(order) for b in order[i + 1:] if abs(totals[a] - totals[b]) < 0.3]
    if ties:
        out += ["", "Ties (within 0.3): " + "; ".join(f"{a} ≈ {b}" for a, b in ties)]
    sys.stdout.reconfigure(encoding="utf-8")
    print("\n".join(out))
    return 0


# ---------- module lint ----------
def cmd_lint_module(path: str) -> int:
    d = Path(path)
    errs, warns = [], []
    mm = d / "MODULE.md"
    if not mm.is_file():
        print(f"error: {mm} missing")
        return 1
    fm = frontmatter(mm.read_text(encoding="utf-8"))
    for k in ("id", "name", "version", "domains", "description"):
        if not fm.get(k):
            errs.append(f"frontmatter '{k}' missing")
    if fm.get("id") and not re.fullmatch(r"[a-z][a-z0-9-]{1,40}", fm["id"]):
        errs.append("id must be lowercase letters, digits, hyphens")
    for c in fm.get("collectors", []) or []:
        if not (d / c).is_file():
            errs.append(f"collector not found: {c}")
    if fm.get("finance_model"):
        fp = d / fm["finance_model"]
        if not fp.is_file():
            errs.append(f"finance_model not found: {fm['finance_model']}")
        else:
            sys.path.insert(0, str(Path(__file__).parent))
            from model import check_model  # noqa: E402
            errs += [f"finance model: {e}" for e in check_model(json.loads(fp.read_text(encoding="utf-8")))]
    if fm.get("scoring"):
        sp = d / fm["scoring"]
        if not sp.is_file():
            errs.append(f"scoring not found: {fm['scoring']}")
        else:
            crit = json.loads(sp.read_text(encoding="utf-8")).get("criteria", [])
            s = sum(c.get("weight", 0) for c in crit)
            if abs(s - 1) > 1e-6:
                errs.append(f"scoring weights sum to {s:.3f}")
    body = mm.read_text(encoding="utf-8")
    for ref in re.findall(r"\]\(([^)#\s]+\.(?:md|json|py))\)", body):
        if not (d / ref).is_file():
            errs.append(f"MODULE.md links missing file: {ref}")
    if len(body.splitlines()) > 200:
        warns.append("MODULE.md over 200 lines; move detail into other files")
    for w in warns:
        print(f"warning: {w}")
    for e in errs:
        print(f"error: {e}")
    print(f"{d.name}: {'OK' if not errs else f'{len(errs)} error(s)'}")
    return 1 if errs else 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--config")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("config")
    sub.add_parser("modules")
    p = sub.add_parser("prior"); p.add_argument("words")
    p = sub.add_parser("new"); p.add_argument("title"); p.add_argument("--module"); p.add_argument("--date")
    sub.add_parser("index")
    p = sub.add_parser("score"); p.add_argument("file"); p.add_argument("--module")
    p = sub.add_parser("lint-module"); p.add_argument("path")
    a = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    if a.cmd == "lint-module":
        return cmd_lint_module(a.path)
    cfg = load_config(a.config)
    if a.cmd == "config":
        safe = {k: v for k, v in cfg.items()}
        safe["modules_found"] = sorted(modules(cfg))
        print(json.dumps(safe, ensure_ascii=False, indent=2))
        return 0
    if a.cmd == "modules":
        mods = modules(cfg)
        if not mods:
            print("no modules found")
        for mid, m in mods.items():
            print(f"{mid}  v{m.get('version', '?')}  domains={m.get('domains')}  ->  {m['path']}")
        return 0
    if a.cmd == "prior":
        return cmd_prior(cfg, a.words)
    if a.cmd == "new":
        return cmd_new(cfg, a.title, a.module, a.date)
    if a.cmd == "index":
        return cmd_index(cfg)
    if a.cmd == "score":
        return cmd_score(cfg, a.file, a.module)
    return 2


if __name__ == "__main__":
    sys.exit(main())
