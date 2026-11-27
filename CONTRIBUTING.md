# Contributing

The core (`SKILL.md`, `workflows/`, `references/`, `templates/`, `scripts/`) is domain-agnostic.
Anything specific to one market belongs in a module. A change that adds industry knowledge to
the core will be asked to move into a module.

## Add a module

1. Copy `skills/market-intelligence/modules/_template/` to `modules/<your-id>/` (or keep it in
   your own repo and point `module_paths` in `.market-intel.json` at its parent folder).
2. Fill `MODULE.md` frontmatter (`id`, `name`, `version`, `domains`, `description`) and the phase guide.
3. Add what your domain needs: `sources.md` (with verified dates), `metrics.md`,
   `finance-model.json`, `scoring.json`, `collectors/`.
4. Run `python skills/market-intelligence/scripts/mi.py lint-module modules/<your-id>`.
5. If you add a collector, add a fixture output under `modules/<your-id>/tests/` and a test.

Contract details: `skills/market-intelligence/references/module-contract.md`.

## Collector rules

- Public, permitted access only. No logins, no scraping behind paywalls, no CAPTCHA or bot-protection bypass.
- No secrets in code, arguments or output files. If a source needs a key, read it from an
  environment variable and document it as optional.
- Rate-limit politely and use a neutral User-Agent that names the toolkit, not a person.
- Emit `mi-metrics/1` with a source URL and fetch time for every metric; report failures in `errors`.
- Standard library only unless a dependency is unavoidable; if so, make the collector optional.

## Add a data source, workflow or template

- Data source for one domain → that module's `sources.md`.
- General method (applies to any market) → `workflows/` and a row in `SKILL.md`'s routing table.
- General integration with another skill → `references/integrations.md` (argument shape, gates,
  outputs, cost, fallback).
- Template → `templates/`, referenced by the workflow that uses it.

## Tests

```
python tests/test_core.py
```

Tests are offline. Keep them that way; live-API checks belong in a separate, manual script.

## Style

Instructions in English, imperative, and explain *why* a rule exists. Keep `SKILL.md` under 500
lines and module `MODULE.md` files under 200. Version modules with semver and note changes in CHANGELOG.md.
