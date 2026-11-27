#!/usr/bin/env python3
"""Offline tests for the Market Intelligence core scripts and bundled modules.

  python tests/test_core.py
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILL = ROOT / "skills" / "market-intelligence"
S = SKILL / "scripts"
FX = Path(__file__).resolve().parent / "fixtures"
PY = sys.executable


def run(*args, cwd=None):
    p = subprocess.run([PY, *map(str, args)], capture_output=True, text=True, encoding="utf-8", cwd=cwd)
    return p.returncode, p.stdout + p.stderr


class SkillFormat(unittest.TestCase):
    def test_frontmatter_and_length(self):
        text = (SKILL / "SKILL.md").read_text(encoding="utf-8")
        m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
        self.assertTrue(m, "frontmatter must start on line 1")
        fm = dict(line.split(":", 1) for line in m.group(1).splitlines() if ":" in line)
        self.assertRegex(fm["name"].strip(), r"^[a-z0-9-]{1,64}$")
        self.assertNotRegex(fm["name"], r"anthropic|claude")
        self.assertLessEqual(len(fm["description"].strip()), 1024)
        self.assertLess(len(text.splitlines()), 500)

    def test_links_resolve(self):
        for md in [SKILL / "SKILL.md", *SKILL.glob("workflows/*.md"), *SKILL.glob("references/*.md")]:
            for ref in re.findall(r"\]\(([^)#\s]+\.md)\)", md.read_text(encoding="utf-8")):
                if ref.startswith("http"):
                    continue
                self.assertTrue((md.parent / ref).is_file(), f"{md.name} links missing {ref}")


class Modules(unittest.TestCase):
    def test_bundled_modules_lint(self):
        for mod in ("roblox", "saas"):
            code, out = run(S / "mi.py", "lint-module", SKILL / "modules" / mod)
            self.assertEqual(code, 0, out)

    def test_template_is_hidden_from_discovery(self):
        with tempfile.TemporaryDirectory() as d:
            cfg = Path(d) / "c.json"
            cfg.write_text(json.dumps({"research_root": "r"}), encoding="utf-8")
            code, out = run(S / "mi.py", "--config", cfg, "modules")
            self.assertEqual(code, 0, out)
            self.assertIn("roblox", out)
            self.assertIn("saas", out)
            self.assertNotIn("my-domain", out)

    def test_external_module_path(self):
        with tempfile.TemporaryDirectory() as d:
            ext = Path(d) / "ext" / "boardgames"
            ext.mkdir(parents=True)
            (ext / "MODULE.md").write_text("---\nid: boardgames\nname: Board games\nversion: 0.1.0\n"
                                           "domains: [board games]\ndescription: test\n---\n# x\n", encoding="utf-8")
            cfg = Path(d) / "c.json"
            cfg.write_text(json.dumps({"research_root": "r", "module_paths": ["ext"]}), encoding="utf-8")
            code, out = run(S / "mi.py", "--config", cfg, "modules")
            self.assertIn("boardgames", out, out)


class Finance(unittest.TestCase):
    def test_roblox_model_math(self):
        code, out = run(S / "model.py", SKILL / "modules/roblox/finance-model.json", FX / "roblox-assumptions.json")
        self.assertEqual(code, 0, out)
        # 100 CCU x10 DAU x3 MAU x5% payers x200 R$ = 30,000 gross; x0.7 = 21,000; x0.0038 = $80
        self.assertIn("30,000", out)
        self.assertIn("21,000", out)
        self.assertRegex(out, r"\|\s*80\s*\|")
        self.assertIn("[H]", out)

    def test_empty_basis_rejected(self):
        bad = json.loads((FX / "roblox-assumptions.json").read_text(encoding="utf-8"))
        bad["scenarios"]["A"]["basis"]["avg_ccu"] = ""
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8") as f:
            json.dump(bad, f)
        code, out = run(S / "model.py", SKILL / "modules/roblox/finance-model.json", f.name)
        self.assertEqual(code, 1)
        self.assertIn("basis", out)

    def test_saas_model_runs(self):
        code, out = run(S / "model.py", SKILL / "modules/saas/finance-model.json", FX / "saas-assumptions.json", "--lang", "tr")
        self.assertEqual(code, 0, out)
        self.assertIn("Varsayımsal", out)


class Metrics(unittest.TestCase):
    def test_diff(self):
        code, out = run(S / "diff_metrics.py", FX / "metrics-old.json", FX / "metrics-new.json")
        self.assertEqual(code, 0, out)
        self.assertIn("+10.0%", out)       # visits 1,000,000 -> 1,100,000
        self.assertIn("absent", out)       # entity only in new file
        self.assertRegex(out, r"\| Alpha \| visits .*\| 10,000 \|")   # counter: 100,000 over 10 days
        self.assertRegex(out, r"\| Alpha \| ccu .*\| — \|")          # level: no per-day rate


class Reports(unittest.TestCase):
    def test_good_report_passes(self):
        code, out = run(S / "check_report.py", FX / "study-good")
        self.assertEqual(code, 0, out)

    def test_bad_report_fails(self):
        code, out = run(S / "check_report.py", FX / "study-bad")
        self.assertEqual(code, 1)
        self.assertIn("number without evidence tag", out)
        self.assertIn("S9 cited", out)
        self.assertIn("without a source ID", out)
        self.assertIn("no limitations section", out)


class ReportEdgeCases(unittest.TestCase):
    def setUp(self):
        self.code, self.out = run(S / "check_report.py", FX / "study-edge")

    def test_paths_with_spaces_are_sources(self):
        self.assertNotIn("S1: no URL or file path", self.out)
        self.assertNotIn("S2: no URL or file path", self.out)

    def test_prose_is_not_a_path(self):
        self.assertIn("S4: no URL or file path", self.out)

    def test_verification_subsections_are_exempt(self):
        self.assertNotIn("Price is 12 USD | CONFIRMED", self.out)
        self.assertNotIn("Assert claim 1", self.out)
        self.assertNotIn("Result: 2 claims", self.out)

    def test_exemption_ends_at_next_section(self):
        self.assertIn("Re-read 33 games next week", self.out)
        self.assertEqual(self.code, 1)


class Studies(unittest.TestCase):
    def test_new_index_prior(self):
        with tempfile.TemporaryDirectory() as d:
            cfg = Path(d) / "c.json"
            cfg.write_text(json.dumps({"research_root": "research", "report_language": "tr"}), encoding="utf-8")
            code, out = run(S / "mi.py", "--config", cfg, "new", "Çok oyunculu kovalamaca", "--module", "roblox", "--date", "2026-01-02")
            self.assertEqual(code, 0, out)
            folder = Path(out.strip())
            self.assertTrue((folder / "report.md").is_file())
            self.assertEqual(folder.name, "2026-01-02-cok-oyunculu-kovalamaca")
            self.assertIn('language: "tr"', (folder / "report.md").read_text(encoding="utf-8"))
            code, out = run(S / "mi.py", "--config", cfg, "new", "Çok oyunculu kovalamaca", "--module", "roblox", "--date", "2026-01-02")
            self.assertTrue(out.strip().endswith("-v2"), out)
            code, out = run(S / "mi.py", "--config", cfg, "index")
            self.assertIn("2 studies", out)
            code, out = run(S / "mi.py", "--config", cfg, "prior", "kovalamaca")
            self.assertIn("2026-01-02", out)

    def test_score(self):
        code, out = run(S / "mi.py", "score", FX / "scores.json", "--module", "roblox")
        self.assertEqual(code, 0, out)
        self.assertIn("Weighted total", out)


class RobloxCollector(unittest.TestCase):
    def test_to_entity_shape(self):
        sys.path.insert(0, str(SKILL / "modules/roblox/collectors"))
        import roblox_snapshot as rs
        g = json.loads((FX / "roblox-game-raw.json").read_text(encoding="utf-8"))
        e = rs.to_entity(g, "2026-11-27T12:00:00Z")
        self.assertEqual(e["id"], "1")
        self.assertEqual(e["metrics"]["ccu"], 500)
        self.assertEqual(e["metrics"]["days_since_update"], 9)
        for k in e["metrics"]:
            self.assertIn(k, e["sources"], f"metric {k} has no source")
        snap = {"collected_at": "2026-11-27T12:00:00Z", "collector": "t", "entities": [e], "errors": []}
        self.assertIn("| [Test Tag]", rs.markdown(snap))


if __name__ == "__main__":
    unittest.main(verbosity=2)
