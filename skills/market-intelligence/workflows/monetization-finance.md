# Monetization and finance scenarios

**Output:** `monetization.md`, `finance/assumptions.json`, `finance/scenarios.md`.

## Monetization map
1. For each competitor list what is sold, at what price, and how it is presented (collector data
   for catalogues where available). Tag prices `[V]` when read from the store page or API.
2. Classify by the module's monetization taxonomy (e.g. game passes, consumables, cosmetics,
   subscriptions, ads, licences, usage-based). Note which are cosmetic vs power, one-time vs recurring.
3. Pull sentiment on value and fairness for each type.
4. Revenue of competitors: only third-party estimates `[E]` with their method, or the company's own
   disclosure `[V]`. If neither exists, write `[?] not publicly verifiable` — never derive a
   competitor's revenue from our own model and present it as theirs.

## Scenarios
1. Copy the module's `finance-model.json` as the model, and write `finance/assumptions.json`
   with three scenarios (conservative, moderate, successful — names in the report language).
2. Every driver value has a `basis`: a source ID, a comparable from this study, or "guess" with a
   reason. Platform constants (fees, payout rates) must be re-verified within 90 days; write the
   verification date.
3. Run `python ${CLAUDE_SKILL_DIR}/scripts/model.py <model.json> <assumptions.json> --lang <code>`.
   It prints inputs, formulas and results; paste or link that output in the report.
4. Under the table, state: these are hypotheses `[H]`, not forecasts or guaranteed income; the
   single assumption the result is most sensitive to; what evidence would raise or lower it.
