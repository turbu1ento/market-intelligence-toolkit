#!/usr/bin/env python3
"""Evaluate a module's driver-tree finance model for several hypothetical scenarios.

  python model.py MODEL.json ASSUMPTIONS.json [--lang tr|en] [--out scenarios.md]

MODEL.json (from a module): constants with sources, driver names, ordered outputs with formulas.
ASSUMPTIONS.json (per study): {"scenarios": {"Name": {"values": {driver: n}, "basis": {driver: "..."}}},
                               "constants": {name: n}}   # optional overrides of model constants
Formulas allow + - * / ( ), numbers, min(), max(), and names of drivers, constants, earlier outputs.
Every result is a hypothesis [H]. Exit codes: 0 ok, 1 invalid input.
"""
from __future__ import annotations

import argparse
import ast
import json
import sys

ALLOWED_FUNCS = {"min": min, "max": max}
TEXT = {
    "en": {"title": "Hypothetical scenarios", "warn": "All results are hypotheses [H] computed from the stated "
           "assumptions. They are not forecasts, not guaranteed income and not any real company's or game's revenue.",
           "consts": "Constants", "inputs": "Assumptions", "outputs": "Results", "basis": "Basis of each assumption",
           "item": "Item", "formula": "Formula", "sens": "Sensitivity (result change when one driver moves +10%)",
           "linear": "Every non-zero driver moves the result one-to-one (+10% → +10%): the model is a product of "
                     "drivers, so the least certain driver is the biggest risk."},
    "tr": {"title": "Varsayımsal senaryolar", "warn": "Tüm sonuçlar belirtilen varsayımlardan hesaplanmış "
           "hipotezlerdir [H]. Tahmin değildir, garanti gelir değildir ve hiçbir gerçek şirketin veya oyunun geliri değildir.",
           "consts": "Sabitler", "inputs": "Varsayımlar", "outputs": "Sonuçlar", "basis": "Her varsayımın dayanağı",
           "item": "Kalem", "formula": "Formül", "sens": "Duyarlılık (bir sürücü %10 artınca sonuçtaki değişim)",
           "linear": "Sıfır olmayan her sürücü sonucu bire bir etkiliyor (+%10 → +%10): model sürücülerin çarpımı, "
                     "bu yüzden en belirsiz sürücü en büyük risk."},
}


def names_in(expr: str) -> set[str]:
    return {n.id for n in ast.walk(ast.parse(expr, mode="eval")) if isinstance(n, ast.Name)} - set(ALLOWED_FUNCS)


def safe_eval(expr: str, env: dict) -> float:
    def ev(n):
        if isinstance(n, ast.Expression):
            return ev(n.body)
        if isinstance(n, ast.Constant) and isinstance(n.value, (int, float)):
            return n.value
        if isinstance(n, ast.Name):
            if n.id not in env:
                raise ValueError(f"unknown name '{n.id}'")
            return env[n.id]
        if isinstance(n, ast.BinOp) and isinstance(n.op, (ast.Add, ast.Sub, ast.Mult, ast.Div)):
            a, b = ev(n.left), ev(n.right)
            if isinstance(n.op, ast.Add):
                return a + b
            if isinstance(n.op, ast.Sub):
                return a - b
            if isinstance(n.op, ast.Mult):
                return a * b
            return a / b if b else 0.0
        if isinstance(n, ast.UnaryOp) and isinstance(n.op, ast.USub):
            return -ev(n.operand)
        if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id in ALLOWED_FUNCS and not n.keywords:
            return ALLOWED_FUNCS[n.func.id](*[ev(x) for x in n.args])
        raise ValueError(f"disallowed expression: {ast.dump(n)[:60]}")
    return float(ev(ast.parse(expr, mode="eval")))


def check_model(m: dict) -> list[str]:
    errs = []
    consts = m.get("constants", {})
    drivers = m.get("drivers", [])
    if not drivers:
        errs.append("no drivers")
    for k, c in consts.items():
        if not isinstance(c, dict) or not isinstance(c.get("value"), (int, float)):
            errs.append(f"constant {k} needs a numeric 'value'")
        elif not c.get("source") and not c.get("basis"):
            errs.append(f"constant {k} needs a source or basis")
    known = set(drivers) | set(consts)
    for o in m.get("outputs", []):
        try:
            missing = names_in(o["formula"]) - known
        except (SyntaxError, KeyError) as e:
            errs.append(f"output {o.get('id')}: bad formula ({e})")
            continue
        if missing:
            errs.append(f"output {o['id']}: unknown names {sorted(missing)}")
        known.add(o["id"])
    if not m.get("outputs"):
        errs.append("no outputs")
    return errs


def run(m: dict, values: dict, consts: dict) -> dict:
    env = {**consts, **values}
    res = {}
    for o in m["outputs"]:
        env[o["id"]] = res[o["id"]] = safe_eval(o["formula"], env)
    return res


def fmt(v: float, kind: str = "") -> str:
    if kind == "rate":
        return f"{v * 100:.2f}%"
    if kind == "money":
        return f"{v:,.0f}"
    if abs(v) < 10 and v != int(v):
        return f"{v:,.4g}"
    return f"{v:,.0f}"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("model")
    ap.add_argument("assumptions")
    ap.add_argument("--lang", default="en")
    ap.add_argument("--out")
    a = ap.parse_args()
    T = TEXT.get(a.lang, TEXT["en"])
    m = json.load(open(a.model, encoding="utf-8"))
    s = json.load(open(a.assumptions, encoding="utf-8"))
    errs = check_model(m)
    consts = {k: c["value"] for k, c in m.get("constants", {}).items()}
    consts.update(s.get("constants", {}))
    scen = s.get("scenarios", {})
    if not scen:
        errs.append("assumptions: no scenarios")
    kinds = m.get("driver_kinds", {})
    for name, sc in scen.items():
        vals, basis = sc.get("values", {}), sc.get("basis", {})
        for d in m.get("drivers", []):
            v = vals.get(d)
            if not isinstance(v, (int, float)) or v < 0:
                errs.append(f"{name}: driver '{d}' needs a non-negative number")
            if kinds.get(d) == "rate" and isinstance(v, (int, float)) and v > 1:
                errs.append(f"{name}: '{d}' is a fraction (0.02 = 2%), got {v}")
            if not str(basis.get(d, "")).strip():
                errs.append(f"{name}: basis for '{d}' is empty (cite a source ID, a comparable, or say 'guess: why')")
    if errs:
        print("problems:\n  " + "\n  ".join(errs), file=sys.stderr)
        return 1

    names = list(scen)
    results = {n: run(m, scen[n]["values"], consts) for n in names}
    head = f"| {T['item']} | " + " | ".join(names) + " |\n|---|" + "---:|" * len(names)
    out = [f"## {T['title']} — {m.get('model', '')}", "", f"> {T['warn']}", "", f"### {T['consts']}", ""]
    for k, c in m.get("constants", {}).items():
        val = consts[k]
        ver = c.get("verified_on") or "?"
        ver_txt = "UNVERIFIED — confirm before relying on it" if ver.lower() == "unverified" else f"verified {ver}"
        out.append(f"- `{k}` = {val} — {c.get('label', '')} · {c.get('source') or c.get('basis')} "
                   f"({ver_txt}){' · overridden by study' if k in s.get('constants', {}) else ''}")
    out += ["", f"### {T['inputs']}", "", head]
    for d in m["drivers"]:
        out.append(f"| {m.get('driver_labels', {}).get(d, d)} | " +
                   " | ".join(fmt(scen[n]["values"][d], kinds.get(d, "")) for n in names) + " |")
    out += ["", f"### {T['outputs']} ({m.get('currency', '')}, {m.get('period', 'per month')})", "",
            f"| {T['item']} | {T['formula']} | " + " | ".join(names) + " |", "|---|---|" + "---:|" * len(names)]
    for o in m["outputs"]:
        out.append(f"| {o.get('label', o['id'])} | `{o['formula']}` | " +
                   " | ".join(fmt(results[n][o['id']], o.get('kind', '')) for n in names) + " |")
    final = m["outputs"][-1]["id"]
    sens_rows = []
    for d in m["drivers"]:
        cells = []
        for n in names:
            base = results[n][final]
            bumped = dict(scen[n]["values"]); bumped[d] *= 1.1
            new = run(m, bumped, consts)[final]
            cells.append(f"{(new - base) / base * 100:+.1f}%" if base else "—")
        sens_rows.append((d, cells))
    distinct = {c for _, cells in sens_rows for c in cells if c not in ("+0.0%", "—")}
    out += ["", f"### {T['sens']}", ""]
    if len(distinct) <= 1:
        # A pure product of drivers moves 1:1 with each one; a table of identical rows says nothing.
        out.append(T["linear"])
    else:
        out += [f"| Driver | " + " | ".join(names) + " |", "|---|" + "---:|" * len(names)]
        out += [f"| {d} | " + " | ".join(cells) + " |" for d, cells in sens_rows]
    out += ["", f"### {T['basis']}", ""]
    for n in names:
        out.append(f"**{n}**")
        out += [f"- `{d}`: {scen[n]['basis'][d]}" for d in m["drivers"]]
        out.append("")
    md = "\n".join(out)
    if a.out:
        open(a.out, "w", encoding="utf-8").write(md + "\n")
        print(f"wrote {a.out}", file=sys.stderr)
    else:
        sys.stdout.reconfigure(encoding="utf-8")
        print(md)
    return 0


if __name__ == "__main__":
    sys.exit(main())
