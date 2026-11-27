# Roblox monetization and platform economics

Verified 2026-11-27 unless marked. Re-verify platform constants within 90 days of any finance model.

## Platform facts

| Item | Value | Status |
|---|---|---|
| DevEx standard rate | 0.0038 USD per earned Robux (30,000 earned Robux ≈ 114 USD) | `[V]` DevEx docs |
| DevEx higher rate | 0.0054 USD for certain earned Robux in eligible games, from purchases by age-verified U.S. 18+ players | `[V]` DevEx docs |
| Older balances | 0.0035 for Robux earned before 2025-09-05 | `[V]` DevEx docs |
| DevEx minimum | 30,000 earned Robux | `[V]` DevEx docs |
| Creator share of pass / developer product sales | 70% is the widely reported figure; the official passes and developer-products pages checked on 2026-11-27 do not state a percentage | `[E]` — confirm in Creator Dashboard sales data or current Roblox docs before relying on it |
| Engagement-based (Premium) payouts | Deprecated 2025-07-24, replaced by Creator Rewards | `[V]` docs; Creator Rewards terms not modelled here |
| Private servers | Creator sets the Robux price; Roblox Plus subscribers get paid private servers free and the creator earns up to 100 Robux per subscriber per month based on time spent | `[V]` private-servers docs |
| Cross-game sales | Disabled from 2026-05-30 per passes/dev-products docs | `[V]` |

URLs: see [sources.md](sources.md) §5.

## Monetization taxonomy

| Type | Examples | Recurring? | Fairness risk |
|---|---|---|---|
| Game passes (one-time) | VIP, double coins, extra slots, radio, special abilities | No | Power passes in competitive modes draw pay-to-win complaints |
| Developer products (consumable) | Currency packs, revives, skips, luck boosts, crates | Yes | Paid randomness — follow current Roblox policy on paid random items |
| Cosmetics | Skins, trails, emotes, kill/catch effects, animations, titles | Via rotation | Low |
| Season / battle pass | Tiered rewards over a season | Seasonal | Low–medium |
| Private servers | Paid servers for friend groups | Monthly | Low |
| Subscriptions | Recurring in-experience subscriptions where offered | Monthly | Medium |
| Ads / sponsorship | Immersive ads, sponsored experiences | — | Low |

For each competitor, separate what is **verified from the catalogue** (passes via collector) from
what is **seen in play or videos** (developer products, shop rotation).

## Finance model notes

`finance-model.json`: CCU → DAU → MAU → payers → gross Robux → creator Robux → DevEx USD.
- DAU per CCU, MAU per DAU, payer rate and Robux per payer have no public source for other games.
  Use ranges, cite where each came from (developer self-reports `[C]`, analytics vendors `[E]`), or
  call them guesses.
- DevEx cash is before taxes and requires eligibility; Robux spent on ads or kept as Robux is not cash.
- Creator Rewards are not included; add them only with current official terms.
