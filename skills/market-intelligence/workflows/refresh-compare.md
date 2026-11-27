# Refresh and compare with earlier research

**Output:** `report.md → Changes since <date>`, `data/diff-*.md`.

1. Find earlier studies: `python ${CLAUDE_SKILL_DIR}/scripts/mi.py prior "<words>"`.
2. Re-collect the same entities with the same collector; then
   `python ${CLAUDE_SKILL_DIR}/scripts/diff_metrics.py <old.json> <new.json> --out data/diff-<date>.md`.
3. Re-check claims whose freshness window has passed (evidence standard §4); mark each old key
   claim as still true / changed / no longer verifiable.
4. Re-run sentiment only on new posts since the last sample date.
5. Report what changed, what did not, and whether any earlier recommendation should change. Two
   readings are not a trend; say how many readings a trend claim rests on.
6. Keep the earlier study untouched. The new study links to it in frontmatter (`previous:`).
