# Reading Roblox metrics

| Metric | What it is | Common misreading |
|---|---|---|
| `ccu` (playing) | Players in the experience at the moment of the call | Treating one reading as average CCU. CCU swings strongly by hour, weekday, school term and region; compare like-for-like times and take several readings. |
| `visits` | Cumulative place visits since creation (a join counts; returning players count again) | Treating visits as unique players, or comparing an old game's total with a new one's. Use visits gained per day between snapshots. |
| `favorites` | Cumulative favorites | Comparing totals across ages. `favorites_per_1k_visits` is a better "did people like it enough to save it" signal, but it falls naturally as a game ages. |
| `like_ratio` | upVotes / (upVotes + downVotes) | Assuming a high ratio means retention; voters are a small, self-selected group. |
| `days_since_update` | Days since the experience was last published | Equating publish date with content updates; small fixes also bump it. Read the update log. |
| `age_days` | Days since creation | Old universes are sometimes repurposed; check the description. |
| `game_pass_*` | Count and prices of passes for sale | Assuming pass count = revenue; consumable developer products often earn more and are not listed publicly. |
| `top_badge_past_day_awards` | Awards of the most-awarded badge in the last 24 h | Treating it as DAU. If that badge is a first-join badge it approximates *new* players per day; otherwise it is an activity proxy. Tag `[H]` unless documented. |
| `server_sample_avg_fill` | Players / capacity on the sampled busiest servers | Generalising to all servers. |

Visits per day, average CCU and session length are tied by an identity (visits per day ≈ average
CCU × 1440 ÷ average session minutes). Third-party trackers that show all three may derive one from
the others, so their agreement confirms nothing; it only lets you fill a missing one. Across 27
round-based games on 2026-11-27 the visits-per-CCU ratio ranged 76–347 (median about 117), so do
not assume one ratio for a genre. DAU is not visits: one player can start several sessions a day,
and the sessions-per-user figure behind any DAU estimate is unknown for games you do not own.

Heuristics such as "DAU ≈ k × average CCU" or "revenue ≈ x per CCU" circulate in the developer
community. They vary widely by genre and audience; use them only as cited `[E]`/`[C]` inputs with
a range, never as facts, and say where the number came from.
