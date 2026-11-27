#!/usr/bin/env python3
"""Copy skills/market-intelligence into the personal Claude Code skills folder.

  python tools/install_local.py [--dest DIR] [--dry-run] [--force]

Refuses to overwrite a destination that was not installed by this script (no marker file),
unless --force is given. Exit codes: 0 ok, 1 refused, 2 usage.
"""
from __future__ import annotations

import argparse
import shutil
import sys
from pathlib import Path

SRC = Path(__file__).resolve().parent.parent / "skills" / "market-intelligence"
MARKER = ".installed-by-market-intelligence-toolkit"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--dest", type=Path, default=Path.home() / ".claude" / "skills" / "market-intelligence")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--force", action="store_true")
    a = ap.parse_args()
    if a.dest.exists() and not (a.dest / MARKER).exists() and not a.force:
        print(f"refused: {a.dest} exists and was not installed by this script (use --force to replace)")
        return 1
    print(f"{'would copy' if a.dry_run else 'copying'} {SRC} -> {a.dest}")
    if a.dry_run:
        return 0
    if a.dest.exists():
        shutil.rmtree(a.dest)
    shutil.copytree(SRC, a.dest, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
    (a.dest / MARKER).write_text("source: " + str(SRC) + "\n", encoding="utf-8")
    print("done")
    return 0


if __name__ == "__main__":
    sys.exit(main())
