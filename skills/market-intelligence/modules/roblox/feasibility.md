# Roblox feasibility guide

Rate each component for the config `profile`. Effort ranges are `[H]` guidance for a beginner
team and must be adjusted to the actual profile.

| Component | Low complexity when… | High complexity when… | Skill to load if installed |
|---|---|---|---|
| Round system (lobby → round → results) | Fixed timer, simple state machine on the server | Multiple modes, mid-round joins, voting, reconnection | roblox-dev:roblox-architecture |
| Roles and catching (tag logic) | Touch/proximity check validated on the server | Abilities with hit validation, lag compensation | roblox-dev:roblox-security |
| Movement and abilities | Default character + a few cooldown tools | Custom movement (wall-run, slide), many kits | — |
| Matchmaking | Roblox server fill + in-server teams | Skill-based, cross-server parties, reserved servers | roblox-dev:roblox-architecture |
| Dynamic maps | Pre-built variants swapped per round | Runtime-changing geometry, player-built objects | roblox-dev:roblox-performance |
| Data persistence | Level, currency, owned cosmetics | Trading, seasons, inventories with many items | roblox-dev:roblox-datastores |
| Monetization | A few passes and cosmetic products | Gacha, trading economy, season pass | roblox-simulator-economy, roblox-dev:roblox-security |
| UI/UX | HUD, shop, results screen; mobile-friendly | Many menus, custom controls per role | roblox-dev:roblox-ui |
| Animation / VFX | Library animations, simple particles | Custom rigs, many emotes, heavy effects | — |
| Performance | Small maps, few moving parts, ≤ ~20 players | Large maps, physics-heavy, many effects on mobile | roblox-dev:roblox-performance |
| Testing | Solo + 2–4 player local tests | Many-player balance, exploit testing | roblox-dev:roblox-testing |

MVP rule for round-based multiplayer: one map, one mode, the core catch/escape loop, results
screen, basic persistence (level/currency), one or two cosmetic items, mobile controls. Everything
else is expansion.

Validation metrics for a first test (from the owner's Creator Analytics, not public): D1/D7
retention, average session length, rounds per session, share of sessions in parties, conversion.
Set continue/rethink thresholds before testing.
