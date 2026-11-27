# Market Intelligence Toolkit

An evidence-first market research framework for AI coding agents, packaged as a Claude Code
skill. One core research engine runs the same study lifecycle for any market; pluggable **domain
modules** add what is specific to a market: metrics, data sources, collectors, revenue models,
scoring weights and design knowledge.

- **Domain-agnostic core**: landscape, competitor benchmark, sentiment, monetization and
  scenario finance, opportunity scoring, ideation, feasibility/MVP, refresh-and-compare, verification.
- **Evidence tags on every claim**: `[V]` verified, `[E]` third-party estimate, `[C]` community
  report, `[H]` hypothesis, `[?]` unknown, each tied to a dated source.
- **Modules, not forks**: add a market by adding a folder. Bundled: `roblox` (full example with a
  public-API collector) and `saas` (minimal example).
- **Optional integrations**: uses other installed skills (web research, competitor matrices, claim
  verification) when present, and falls back to its own method when not. Nothing external is required.
- **No dependencies**: Python 3.10+ standard library only. No API keys.

## Install

As a Claude Code plugin from a clone:

```
/plugin marketplace add <path-or-git-url-of-this-repo>
/plugin install market-intelligence@market-intelligence-toolkit
```

Or copy the skill folder into your personal skills directory:

```
python tools/install_local.py            # copies skills/market-intelligence to ~/.claude/skills/
python tools/install_local.py --dry-run
```

Then ask in natural language, e.g. "research the market for multiplayer tag games on Roblox" or
"compare pricing of uptime-monitoring SaaS tools and score the gaps". `/market-intelligence <topic>`
also works.

## Configure

Create `.market-intel.json` in your project (or `~/.market-intel.json`):

```json
{
  "research_root": "market-research",
  "report_language": "en",
  "profile": {"team_size": "2", "experience": "beginner", "goals": ["first commercial release"]},
  "module_paths": []
}
```

`report_language` sets the language of user-facing reports; instructions, code and data stay in
English. `profile` describes who the research is for, so feasibility and recommendations fit the
team. Full reference: `skills/market-intelligence/references/config.md`.

## Layout

```
skills/market-intelligence/
  SKILL.md                 entry point: lifecycle and routing
  workflows/               one file per study type + verification
  references/              evidence standard, sources, scoring, config, integrations, module contract
  templates/               study files (brief, sources, report, matrices, cards, verification)
  scripts/                 mi.py (config/modules/studies/index/score/lint), model.py, diff_metrics.py, check_report.py
  modules/
    roblox/                full example module (collector, finance model, scoring, design knowledge)
    saas/                  minimal example module
    _template/             starting point for new modules
tests/test_core.py         offline tests for scripts and bundled modules
tools/install_local.py     copy the skill into ~/.claude/skills
```

## Data and limits

The toolkit only reads public pages and public APIs, politely and without bypassing logins,
paywalls or bot protection. Many business metrics (retention, revenue, conversion) are not public;
the toolkit marks them `[?]` instead of guessing. Revenue scenarios are labelled hypotheses and are
never presented as forecasts or as any real company's revenue.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) to add a module, data source, workflow or template.

## License

MIT — see [LICENSE](LICENSE).
