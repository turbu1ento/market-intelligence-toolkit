# Sentiment: reviews, complaints, motives

**Output:** `sentiment.md` (from `templates/sentiment-log.md`).

1. **Sources.** The module's community list (e.g. Reddit subs, YouTube, store reviews, forums).
   Use `research` in pulse mode when installed; otherwise search each source with WebSearch and
   read threads with WebFetch. Respect blocks and logins; never bypass them.
2. **Sample deliberately.** Recent (default: last 12 months), across several competitors, positive
   and negative. Log each item: source ID, date, competitor, one-sentence paraphrase, code.
3. **Code** each item with one or more themes: why they start, why they return, why they leave,
   social/friends, competition, fairness/pay-to-win, bugs/performance, content exhaustion,
   onboarding/confusion, price/value, missing feature. Modules may add codes.
4. **Count independent mentions** per theme and competitor. A theme needs ≥3 independent posts to
   be called a pattern; fewer is an anecdote.
5. **Answer the module's behaviour questions** (e.g. what keeps it fresh after many sessions) with
   themes and counts, tagged `[C]`, plus your inference `[H]`.
6. Note sampling bias: who posts, which platforms were blocked, language coverage.
