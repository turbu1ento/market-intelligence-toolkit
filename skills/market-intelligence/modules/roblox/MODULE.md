---
id: roblox
name: Roblox experiences
version: 1.0.0
domains: [roblox, roblox games, roblox experiences, ugc games, luau games]
description: Roblox experience markets — genres, competitors, players, monetization in Robux, DevEx economics and small-team feasibility.
collectors: [collectors/roblox_snapshot.py]
finance_model: finance-model.json
scoring: scoring.json
skills: [roblox-dev:roblox-architecture, roblox-dev:roblox-datastores, roblox-dev:roblox-security, roblox-dev:roblox-performance, roblox-simulator-economy]
freshness_days: {live: 7, counters: 30, catalogue: 30, platform_rules: 90}
---

# Roblox module

Use with the core workflows. This file says what changes for Roblox in each phase.

## Units and vocabulary

An *experience* (game) has one **universe ID** and a **root place ID** (the number in
`roblox.com/games/<placeId>/…`). Metrics are keyed by universe ID. Money is in **Robux**; cash only
exists through DevEx. Read [metrics.md](metrics.md) before interpreting any number — CCU, visits and
favorites are easy to misread.

## Phase guide

| Core workflow | Roblox specifics |
|---|---|
| landscape | Size a genre by summing live CCU of its top experiences from repeated snapshots at several times of day, not by one reading. Use Roblox charts/sorts and `genre_l1/genre_l2` from the API to define the boundary. Note seasonality (school holidays, weekends, time zones). |
| competitor-benchmark | Run the collector (below). Feature list for `market-research`: take it from [mechanics.md](mechanics.md) §3 for the genre. Profile update cadence from `updated` and the game's own update log. |
| sentiment | Sources and behaviour questions: [sources.md](sources.md) §3 and [mechanics.md](mechanics.md) §4. |
| monetization-finance | Catalogue from the collector (game passes). Developer products are not publicly listable; read them from the in-game shop via videos or play, and tag `[C]`/`[V]` accordingly. Model: [finance-model.json](finance-model.json); platform economics and caveats: [monetization.md](monetization.md). |
| opportunity-scoring | Weights: [scoring.json](scoring.json) (adds a virality criterion — Roblox discovery rewards shareable moments). |
| ideation | Card extras: recommended player count, round length, map concept, the "clip moment" (what players will record), session-to-session hook. Patterns: [mechanics.md](mechanics.md). |
| feasibility-mvp | Components and effort drivers: [feasibility.md](feasibility.md). Load the engineering skills listed in frontmatter only if installed. |
| refresh-compare | Re-run the collector with the same IDs; `diff_metrics.py`. Compare CCU only between readings at similar weekday/hour. |

## Collector

```
python ${CLAUDE_SKILL_DIR}/modules/roblox/collectors/roblox_snapshot.py \
  --place <placeId> --url <game URL> --search "<query>" --search-limit 10 \
  --badges 5 --servers 2 --out <study>/data/snapshot-<date>.json --markdown
```

- Writes `mi-metrics/1` with per-metric source URL and fetch time; prints a Markdown table.
- `--search` uses Roblox's own search (results are personalised and may include sponsored items;
  the JSON marks `is_sponsored`). Treat search results as candidates, not a ranking.
- Badge `past_day` awards are an engagement proxy: for a badge granted on first join it approximates
  new players per day. That reading is `[H]` unless the game states when the badge is awarded.
- Public server sampling (`--servers`) shows fill rate on the busiest servers only.
- Endpoints, what is not public, and verified dates: [sources.md](sources.md).

## Defaults for this module

- A Roblox study answers for the profile in config (team size, experience). Beginners: favour
  round-based, small-map, low-content-treadmill designs; flag designs that need constant content.
- Never use competitors' names, characters, art or branding in concepts.
