# Roblox data sources

Contents: 1 First-party endpoints · 2 Not public · 3 Community sources · 4 Third-party analytics · 5 Official docs

Verified on 2026-11-27 from an unauthenticated client unless noted. Re-check when a call fails;
Roblox changes web APIs without notice.

## 1. First-party endpoints (grade A, `[V]`)

| Data | Endpoint | Notes |
|---|---|---|
| Place → universe | `https://apis.roblox.com/universes/v1/places/{placeId}/universe` | |
| Core stats | `https://games.roblox.com/v1/games?universeIds={ids}` | `playing` (live CCU), `visits`, `favoritedCount`, `created`, `updated`, `maxPlayers`, `genre_l1`, `genre_l2`, creator, `createVipServersAllowed`. Up to 50 IDs per call. |
| Votes | `https://games.roblox.com/v1/games/votes?universeIds={ids}` | `upVotes`, `downVotes` |
| Favorites | `https://games.roblox.com/v1/games/{universeId}/favorites/count` | Fallback for favorites |
| Game passes | `https://apis.roblox.com/game-passes/v1/universes/{universeId}/game-passes?passView=Full&pageSize=100` | Name, price, for-sale flag, created/updated. The older `games.roblox.com/v1/games/{id}/game-passes` returned 404. |
| Badges | `https://badges.roblox.com/v1/universes/{universeId}/badges?limit=100` | `statistics.awardedCount`, `pastDayAwardedCount`, `winRatePercentage` |
| Public servers | `https://games.roblox.com/v1/games/{placeId}/servers/Public?limit=100` | Players and capacity per server; partial sample |
| Search | `https://apis.roblox.com/search-api/omni-search?searchQuery=…&sessionId=<uuid>&pageType=all` | Candidates with `playerCount`, votes, `isSponsored` |
| Explore sorts | `https://apis.roblox.com/explore-api/v1/get-sorts?sessionId=<uuid>` | Discovery sorts; returned 200 |
| Game page | `https://www.roblox.com/games/{placeId}` | Description, update notes, age rating |

Be polite: the collector waits 0.35 s between calls and backs off on HTTP 429.

## 2. Not public (state as `[?]`)

- Retention (D1/D7/D30), session length, playtime, conversion, revenue, ARPPU — only the owner sees
  these in Creator Analytics. Any figure for another game is a third-party estimate at best.
- Developer product catalogue of another game (the list endpoint returned 404; place-details needs auth).
- Historical CCU from Roblox itself — use repeated snapshots or third-party trackers.

## 3. Community sources (grade D, `[C]`)

- Reddit: r/roblox, r/RobloxDevelopers, r/robloxgamedev, plus each game's own subreddit. The JSON
  API returns 403; RSS feeds and `old.reddit.com` pages are readable.
- YouTube: gameplay videos and comments (motives, clip moments, complaints); creator update videos.
- Roblox DevForum (`devforum.roblox.com`): developer post-mortems, platform changes, analytics
  discussions. Developer self-reports are `[C]` unless backed by screenshots of analytics (still `[C]`, note it).
- Game Discord servers and X/TikTok: only public pages; never join or log in on the user's behalf
  without asking.

## 4. Third-party analytics (grade B–C, `[E]`)

Check availability each study; some block automated access (HTTP 403 seen on 2026-11-27 for Rolimons and RTrack).

| Site | Typical data | Note |
|---|---|---|
| RoMonitor Stats (`romonitorstats.com`) | CCU history, visits growth, rankings | Reachable 2026-11-27; method not fully public → `[E]` |
| RoTrends (`rotrends.com`) | Genre and game trends | Reachable 2026-11-27 |
| Rolimons (`rolimons.com/games`) | Game stats lists | Blocked automated access (403) |
| RTrack (`rtrack.social`) | Game/creator analytics | Blocked automated access (403) |
| Revenue estimators of any kind | Revenue guesses | Always `[E]`, single-source unless two independent ones agree |

## 5. Official documentation (grade A)

- DevEx: `https://create.roblox.com/docs/production/monetization/developer-exchange`
- Game passes: `https://create.roblox.com/docs/production/monetization/passes`
- Developer products: `https://create.roblox.com/docs/production/monetization/developer-products`
- Private servers: `https://create.roblox.com/docs/production/monetization/private-servers`
- Engagement-based payouts (deprecated, replaced by Creator Rewards): `https://create.roblox.com/docs/production/monetization/engagement-based-payouts`
- Engine and platform docs for feasibility: `https://create.roblox.com/docs`
