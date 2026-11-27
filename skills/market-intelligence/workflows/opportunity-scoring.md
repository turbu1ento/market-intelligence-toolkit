# Opportunity scoring

**Output:** `opportunities.md` (from `templates/opportunity-scorecard.md`).

1. **List candidate opportunities** from the earlier phases: unmet asks in sentiment, gaps in the
   competitor matrix, segments the leaders ignore, platform changes that open space, weak
   incumbents with real demand. Each candidate cites the findings behind it.
2. **Score** each with `references/scoring.md` and the module's `scoring.json`. Write the scores
   JSON and run `python ${CLAUDE_SKILL_DIR}/scripts/mi.py score <file> --module <id>`.
3. **Counter-case** for the top three: the strongest argument that the opportunity is not real
   (e.g. demand exists but nobody pays; gap exists because it is hard; incumbents will copy fast).
4. **Risks**: market, execution, platform/policy, monetization, reputational. One line each with likelihood and impact (low/med/high).
5. Rank, mark ties, and give the sensitivity line.
