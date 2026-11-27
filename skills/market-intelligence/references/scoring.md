# Opportunity scoring

A score is a structured opinion. It is `[H]` by definition; its value is that every criterion is
argued with evidence and can be challenged.

## Default criteria

Each scored 1–5 with a one-line justification and source IDs. Modules may rename, add or reweight
criteria in their `scoring.json`; the core weights are used otherwise.

| Criterion | 1 | 5 | Default weight |
|---|---|---|---|
| Demand | Little evidence anyone wants it | Strong, repeated, recent demand signals | 0.20 |
| Competition gap | Saturated by strong incumbents | Clear unmet need or weak incumbents | 0.20 |
| Growth | Shrinking or flat | Clearly growing segment | 0.10 |
| Monetization | No proven way to earn | Proven, repeatable spend in this segment | 0.15 |
| Reach / distribution | Expensive or closed channels | Organic or viral channels that work for newcomers | 0.10 |
| Feasibility for the profile | Beyond the team in config `profile` | Comfortably buildable by them | 0.15 |
| Risk (inverted) | Many severe risks | Few, manageable risks | 0.10 |

Total = Σ weight × score, shown with one decimal. Always show the full table, never only totals.

## Rules

- Score against the researcher profile in config, not an abstract team.
- A criterion with no evidence gets the score you would defend *and* a `[?]` note; do not default to 3.
- Report a sensitivity line: which single criterion, moved by ±1, would change the ranking.
- Two options within 0.3 of each other are a tie; say so instead of ranking them.

## `scoring.json` format (modules)

```json
{
  "criteria": [
    {"id": "demand", "label": "Demand", "weight": 0.2, "guide": "What 1 and 5 mean in this domain"}
  ]
}
```

`scripts/mi.py score <scores.json> --module <id>` checks that weights sum to 1 and prints the
weighted table. Input format: `{"options": {"Option A": {"demand": 4, ...}}}`.
