# Changelog

## 0.1.0 — 2026-11-27

- Core skill `market-intelligence`: study lifecycle, eight workflows plus verification, evidence
  standard, source reliability, scoring, configuration, optional skill integrations.
- Scripts: `mi.py` (config, modules, prior, new, index, score, lint-module), `model.py`
  (driver-tree scenario finance), `diff_metrics.py` (mi-metrics/1 comparison), `check_report.py`.
- Modules: `roblox` 1.0.0 (public-API collector, Robux/DevEx model, scoring, design knowledge),
  `saas` 0.1.0 (minimal), `_template`.
- Fixes from the first validation runs: written-out dates no longer flagged as untagged numbers;
  verification sections exempt from tagging; unverified constants shown as UNVERIFIED; uniform
  sensitivity tables collapsed to one sentence; longer back-off on HTTP 429; `metric_kinds` so
  per-day rates are computed only for counters over windows of a day or more.
