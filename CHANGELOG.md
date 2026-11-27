# Changelog

## 0.1.1 — 2026-11-27

Fixes found by the first full study:
- `check_report.py` recognises local source paths that contain spaces (matched per table cell; prose without a file extension still fails).
- Subsections of method and verification sections stay exempt from evidence tagging (e.g. storm-verify's "### Verdicts"); the exemption ends at the next heading of the same or higher level.
- Evidence standard: values linked by a definition (visits/day, average CCU, session length) count as one line of evidence; quote real ranges. Roblox `metrics.md` documents the identity and the observed 76–347 visits-per-CCU spread.
- 4 new tests (18 in total).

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
