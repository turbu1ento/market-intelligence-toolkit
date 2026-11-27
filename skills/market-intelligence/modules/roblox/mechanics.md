# Roblox gameplay patterns

Contents: 1 Genre map · 2 Multiplayer round-based families · 3 Feature lists for competitor matrices · 4 Behaviour questions · 5 Combination space for ideation

This file is design vocabulary, not evidence. Any claim that a pattern "works" in a specific
market still needs `[V]`/`[E]`/`[C]` support from the study.

## 1. Genre map

Roblox's own API labels (`genre_l1` / `genre_l2`) define boundaries first; e.g. `Party & Casual /
Childhood Game`, `Roleplay & Avatar Sim / Pet Care`. Common player-facing families: simulator,
tycoon, obby/platformer, roleplay/life, tower defense, horror, fighting/battlegrounds, shooter,
survival, party/minigames, social hangout, racing, puzzle/escape, RNG/collection.

## 2. Multiplayer round-based families

| Family | Core loop | What keeps rounds different | Typical pitfalls |
|---|---|---|---|
| Tag / chase | One or more "it" players catch others; roles swap or rounds reset | Map variety, abilities, role swaps, catch streaks | Fast rounds feel samey; skill gaps snowball; camping |
| Infection | Caught players join the hunters until none are left | Rising pressure as hunters multiply; last-survivor drama | Early-caught players wait or feel useless |
| Freeze tag | Caught players freeze; teammates unfreeze them | Rescue moments, team play | Stalemates; griefing by refusing to rescue |
| Hide and seek | Hiders conceal, seekers search within a timer | Map secrets, disguises/props, seeker tools | Hiding spots get solved; long dull waits |
| Asymmetric 1vX | One strong player vs a team (hunter, beast, killer) | Objectives for the team, hunter abilities, map events | Balance; the solo role queue; one bad hunter ruins a round |
| Elimination / survival | Survive hazards; last ones standing win | Random hazards, shrinking areas, voting | Early elimination boredom; repetition |
| Obby race | Reach the end first / fastest | Procedural or rotating sections, sabotage | Content treadmill; cheating |
| Party minigames | Rotating short games with a points table | Variety of games, comeback mechanics | Each minigame is a separate build; quality varies |
| Team objectives | Teams capture, deliver or escort | Roles, map control | Needs full servers to be fun |

Cross-cutting systems: **dynamic maps** (moving or collapsing parts, weather, rotating layouts),
**random events or rule cards** each round, **abilities** (cooldown tools, class kits), **role
swaps**, **round modifiers voted by players**, **spectator interaction** for eliminated players.

## 3. Feature lists for competitor matrices

Pick 6–12 relevant ones and pass them to `market-research` or the competitor template:

Round-based multiplayer: role swap · abilities/kits · dynamic map elements · random round events ·
map rotation/voting · team mode · spectator interaction · ranked/elo · lobby minigames ·
progression levels · daily rewards/quests · cosmetics shop (skins, trails, emotes) · battle/season
pass · private servers · cross-play mobile controls · party/friends join · tutorial/onboarding.

## 4. Behaviour questions (sentiment workflow)

- Why do players start? (YouTube/TikTok clips, friends, front-page sorts, nostalgia, genre familiarity)
- Why do they return? (friends, progression, streaks, events, mastery, social status)
- Why do they leave? (repetition, unfair matchmaking, pay-to-win, bugs/lag, waiting, toxic players)
- How much does playing with friends matter? (party join, private servers, team modes)
- How do competition and social interaction affect engagement? (leaderboards, emotes, taunts, spectating)
- Which complaints recur across games? (count independent mentions)
- What keeps it interesting after 10, 50 and 100 rounds? (variety sources, mastery depth, goals)
- Who plays? (age rating, device mix if visible, language of comments)

## 5. Combination space for ideation

Generate by crossing one row from each column, then test against findings:

| Pressure source | Twist | Variety engine | Social hook |
|---|---|---|---|
| Chasers / hunters | Hunters reshape the map (obstacles, traps) | Random rule card per round | Rescue teammates |
| Rising hazard | Runners can become hunters temporarily | Map that changes mid-round | Team objectives under pressure |
| Timer / shrinking area | A "target" must finish objectives to escape | Player-voted modifiers | Spectators influence the round |
| Rival team | Player-built shortcuts and sabotage | Rotating minigame modes | Duos/trios with shared abilities |

Check each combination for: a memorable moment players would clip, an easy 10-second explanation,
whether it still works with 4 players (low-population servers), and mobile controls.
