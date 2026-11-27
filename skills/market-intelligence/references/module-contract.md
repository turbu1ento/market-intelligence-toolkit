# Module contract

A module teaches the core about one market or platform. It is a folder; the core discovers it by
its `MODULE.md`. Modules never change core rules (evidence tags, verification, boundaries).

## Folder

```
<module-id>/
├── MODULE.md            required: frontmatter + phase guide
├── sources.md           recommended: data sources, endpoints, access limits, verified dates
├── metrics.md           recommended: what each metric means and how not to misread it
├── finance-model.json   optional: driver model for scripts/model.py
├── scoring.json         optional: criteria and weights for scripts/mi.py score
├── collectors/          optional: scripts that write mi-metrics/1 JSON
└── *.md                 optional: domain knowledge (taxonomies, design patterns, feasibility)
```

## `MODULE.md` frontmatter

```yaml
---
id: roblox                  # lowercase, digits, hyphens; unique
name: Roblox experiences
version: 1.0.0
domains: [roblox, roblox games, ugc games]   # words that select this module
description: One sentence.
collectors: [collectors/roblox_snapshot.py] # paths relative to the module
finance_model: finance-model.json           # or omit
scoring: scoring.json                       # or omit
skills: [roblox-architecture]               # optional domain skills for feasibility, if installed
freshness_days: {live: 7, counters: 30}     # optional overrides of the evidence standard
---
```

Body: a short phase guide — for each core workflow that needs domain help, which module file to
read and what changes. Keep it under ~150 lines; put detail in the other files.

## Collector output: `mi-metrics/1`

```json
{
  "schema": "mi-metrics/1",
  "module": "roblox",
  "collector": "roblox_snapshot.py 1.1.0",
  "collected_at": "2026-11-27T13:41:53Z",
  "entities": [
    {
      "id": "383310974",
      "name": "Adopt Me!",
      "url": "https://...",
      "metrics": {"ccu": 269447, "visits": 45518691829},
      "details": {},
      "sources": {"ccu": {"url": "https://...", "fetched_at": "2026-11-27T13:41:53Z"}}
    }
  ],
  "errors": [{"step": "...", "url": "...", "error": "..."}]
}
```

`metrics` holds flat numbers only (so `scripts/diff_metrics.py` can compare any two files of any
module); nested lists go in `details`. Add a top-level `"metric_kinds": {"visits": "counter",
"ccu": "level"}` map: `diff_metrics.py` shows per-day rates only for counters (cumulative values)
and only across windows of at least a day. Every metric needs a `sources` entry. Collectors must:
use only public, permitted access; never need secrets in arguments or files; rate-limit politely;
report failures in `errors` instead of guessing values.

## `finance-model.json`

A driver tree evaluated per scenario by `scripts/model.py`:

```json
{
  "model": "subscription-saas",
  "currency": "USD",
  "constants": {"payment_fee": {"value": 0.03, "basis": "…", "source": "https://…", "verified_on": "YYYY-MM-DD"}},
  "drivers": ["visitors_month", "trial_rate", "trial_to_paid", "arpa_month", "monthly_churn"],
  "outputs": [
    {"id": "new_customers", "formula": "visitors_month * trial_rate * trial_to_paid", "label": "New paying customers / month"}
  ]
}
```

Formulas may use `+ - * / ( )`, numbers, `min(a,b)`, `max(a,b)`, drivers, constants and earlier
outputs. The study's assumptions file supplies driver values and a `basis` for each, per scenario.

## Testing a module

`python scripts/mi.py lint-module <path>` checks frontmatter, referenced files, the finance model
(formulas parse, names resolve) and scoring weights. Add a fixture collector output under the
module's `tests/` if it has a collector, and run `tests/test_core.py`.
