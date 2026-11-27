# Evidence standard

Contents: 1 Tags · 2 Source IDs · 3 Numbers · 4 Freshness · 5 Gaps · 6 What check_report.py enforces

The point of the standard is that a reader can tell, line by line, what is known, what someone
else estimated, what users say, and what we are guessing. Mixing those is the most common way
market research misleads.

## 1. Tags

Put one tag in front of every claim that carries a number, a ranking, a causal statement or a
recommendation.

| Tag | Meaning | Needs |
|---|---|---|
| `[V]` | Verified: read from a first-party source (the platform's page or API, official docs, filings, the company's own pricing page) or confirmed by two independent reliable sources | Source ID(s) |
| `[E]` | Third-party estimate: an analytics site, research firm, press figure, or any modelled number made by someone else | Source ID and the estimator's name |
| `[C]` | Community report: what users, players, reviewers or developers say (Reddit, YouTube comments, reviews, forums) | Source ID(s); say how many independent posts |
| `[H]` | Hypothesis or inference: our own reasoning, models, scores and concepts | The basis in a few words |
| `[?]` | Unknown or unavailable | What was tried and what would resolve it |

Rules of thumb:
- A number computed by us from `[V]` inputs is `[H]` unless the computation is trivial and shown
  (e.g. a like ratio from two verified vote counts may stay `[V]` with the formula).
- A single `[C]` post is an anecdote. Patterns need several independent posts; say the count.
- A `[V]` metric about the platform does not make a conclusion about it `[V]`. "CCU fell 40%
  between two readings" is `[V]`; "the game is declining" is `[H]`.
- Two numbers linked by a definition do not corroborate each other. If one can be computed from
  the other (for example visits per day ≈ average concurrent users × 1440 ÷ session minutes, by
  Little's law), their agreement is an identity, and a provider may even derive one from the other.
  Count them as one line of evidence and say so; corroboration needs an independent measurement.
- When quoting a range, give the actual spread across the sample (min–max and median), not the
  comfortable middle band.

## 2. Source IDs

Every source gets an ID in `sources.md` (`S1`, `S2`, …) with URL, title, publisher, type
(first-party / third-party / press / community / skill-output), reliability (A–D, see
source-reliability.md), accessed date (YYYY-MM-DD) and what it supports. Cite as `[V][S3]` or
`[E][S7,S9]`. Data files from collectors are sources too (`S4 = data/snapshot-2026-11-27.json`).

## 3. Numbers

- Give the unit, the date of the reading and, for point-in-time metrics, that it is a point reading.
- Prefer ranges for estimates. When sources disagree by more than ~30%, show the range and both sources.
- Never round a third-party estimate into something that looks measured.
- Revenue of a real company or game is `[E]` at best (unless it publishes it). Our scenarios are `[H]`.

## 4. Freshness

Default windows before a reading must be refreshed (modules may override):

| Data | Refresh after |
|---|---|
| Live usage (CCU, rankings, chart positions) | 7 days |
| Cumulative counters (visits, downloads, installs, reviews count) | 30 days |
| Prices, monetization catalogues | 30 days |
| Community sentiment samples | 90 days |
| Platform rules, fees, payout rates | 90 days and before any finance model |
| Market-size reports | 12 months |

## 5. Gaps

Every report has a `Limitations` section listing: data that is not public, sources that blocked
access, skills or keys not available, single-sourced numbers, and the biggest assumption the
conclusion depends on.

## 6. What check_report.py enforces

- `report.md` frontmatter has `title`, `module`, `research_date`, `data_as_of`, `language`, `status`.
- Every `S<n>` cited in `report.md` exists in `sources.md`; every source row has a URL or a local file path (spaces allowed) and an accessed date.
- Method and verification sections, including all their subsections, are exempt from tagging; source IDs there still count as cited.
- In report sections other than headings, frontmatter, the sources list and code blocks, any line
  with a digit that is not just a date, ID or list number carries a tag. `[V]`, `[E]` and `[C]` also carry a source ID.
- A `Limitations` section and a `Conflicts` section exist (they may say "none found").
- Warns when `data_as_of` is older than the freshness window given in frontmatter (`fresh_days`, default 30).
