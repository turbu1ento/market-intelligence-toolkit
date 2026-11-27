# Verification (every study)

**Output:** `verification.md` (from `templates/verification-log.md`), fixes in `report.md`.

Do this after the draft report exists, ideally with fresh eyes (a sub-agent given only the report
and sources works well) because the author of a conclusion is the worst judge of it.

1. **Key claims.** List the 5–10 claims the conclusion depends on (the report's Key claims table).
2. **Re-check each**: open the cited source, confirm it says what we claim, at the date we claim.
   Verdict: confirmed / partly / not supported / contradicted. Fix or downgrade the tag.
3. **Challenge assumptions**: for each, ask "what if the opposite were true?" and whether any
   evidence in the study already points there.
4. **Look for the missing**: a competitor we did not consider, a segment we ignored, survivorship
   bias (only studying winners), a platform change, seasonality.
5. **Numbers**: any number that is single-sourced, older than its freshness window, or an estimate
   presented without a range.
6. **Counterarguments**: write the best case against the main recommendation in two or three sentences.
7. If `storm-verify` is installed and the study is more than a quick check, run it on report.md as
   a second, independent pass, and reconcile its verdicts here.
8. Record what changed in the report because of verification. "Nothing changed" is suspicious;
   look again.
