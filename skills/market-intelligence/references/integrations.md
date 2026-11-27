# Optional skill integrations

Contents: 1 How integration works · 2 Adapter table · 3 Per-skill briefs · 4 Skills not to invoke · 5 Adding an adapter

## 1. How integration works

Claude Code lets the model invoke any skill listed in the session's available skills (the Skill
tool). An invoked skill's instructions load into the same turn and Claude follows them, so
"integration" here means: this skill decides **when** another skill is worth it, gives it a
complete brief, and folds its output back into the study's evidence format.

Limits that follow from that design:
- A skill cannot call a skill that is not installed. Check the available-skills list every session.
- Skills with `disable-model-invocation: true` cannot be invoked by the model at all.
- Sub-skills keep their own rules (output folders, gates, follow-up offers). The brief below
  pre-answers them; if one still stops to ask, answer from the study plan.
- Nested sub-agents may be unavailable inside a sub-agent. Invoke research skills from the main
  conversation, not from inside a spawned agent.
- None of these skills is required. Each row lists the core fallback.
- Claude Code substitutes `$0`, `$1`, `$ARGUMENTS` inside an invoked skill's text. Skills that
  contain literal dollar amounts (e.g. "$0.10/1000") show garbled text after substitution;
  read around it.
- A sub-skill's summary can misquote its sources. Treat skill output as a grade C source and
  re-open the primary source for any claim the conclusion depends on (verification does this).

Observed in the 2026-11-27 validation runs (re-check on your machine):
- `research`: Reddit RSS returned 404/429 and old.reddit returned 302 from a residential Windows
  machine, so Reddit coverage fell back to search snippets; DevForum's Discourse JSON
  (`<thread-url>.json`) and the HN Algolia API worked.
- `market-research`: its script is called with `python3`, which is a Microsoft Store alias on
  Windows; run it with `py -3` instead.
- `storm-verify`: appends a "Verification & Claim Safety" section; `check_report.py` treats
  verification sections like Method (exempt from tagging), so the report still passes.

## 2. Adapter table

| Need | Preferred skill (if installed) | Use when | Core fallback |
|---|---|---|---|
| Community sentiment (Reddit, YouTube, forums, HN) | `research` (pulse or landscape mode) | Any study with a sentiment step | WebSearch + WebFetch with workflow sentiment.md |
| Broad multi-source landscape | `anthropic-skills:deep-research`, or another deep-research skill | Full studies with 5+ independent questions | Plan sub-questions yourself, search sequentially |
| Structured competitor matrix (3–5 rivals) | `market-research` | A clear target or archetype exists | templates/competitor-matrix.md |
| Adversarial claim check | `storm-verify` | After report.md exists | workflows/verification.md only |
| Heavy market sizing with refutation panels | `market:market-analysis` (plugin) | Only when the user asks for a deep dive and accepts the cost | landscape.md |
| Domain build feasibility | Module-named skills (e.g. Roblox engineering skills) | feasibility-mvp.md | Module feasibility file |

## 3. Per-skill briefs

### `research`
- **Argument:** one prompt of more than 50 words that names topic, mode, scope, region and
  timeframe, and ends with "go" (this skips its clarifying gate). Pass `--topic-area=<Module>`.
- **Before first use on a machine:** it requires `~/Documents/AI/CONVENTIONS.md` and stops without
  it. If missing, tell the user and offer to create one from its own SKILL.md rules; do not
  create it silently. `_research-lib/contexts/self.md` is optional for it.
- **Writes:** `~/Documents/AI/Content extraction/topics/<TopicArea>/<slug>-<date>/REPORT.md`
  plus `_raw/`, `recipe.yaml`, and appends to two INDEX files. Record that path as a source
  (type skill-output).
- **Follow-ups to pre-answer:** "long-form or TL;DR" → long-form; topic-area question → the
  module name; "Storm protocol" offer → decline (this skill runs its own verification).
- **Network etiquette:** if it builds a Reddit User-Agent naming a specific person's account,
  replace it with a neutral one such as `market-intelligence-research/1.0`.
- **Keys:** works without keys (falls back to WebSearch/WebFetch, Reddit RSS, HN Algolia);
  paid search keys only widen coverage.

### `market-research`
- **Argument:** target (a real product or a named archetype), category, and a feature list of
  3–12 domain features (the module supplies these), plus "save to <study>/skill-runs/market-research".
- **Gates:** none. It writes `research_data.json`, `comparison_table.md`, `roadmap.mmd`, `report.md`
  in a `market-research-<slug>/` folder under the current directory; move or copy it into
  `<study>/skill-runs/`.
- **Script:** `build_report.py` validates exactly 3–5 competitors, feature values
  `yes|partial|no|unknown`, and http(s) sources. On Windows call it with `python`/`py` if `python3` fails.
- **Fit note:** its schema has no numeric metrics. Keep metrics in the module's collector data and
  join by name in the study's own competitor matrix.

### `anthropic-skills:deep-research`
- **Argument:** the research question plus the sub-questions you want covered and the report language.
- **Writes:** `research_notes/<Title>/` and `reports/<Title>.md` in the current directory. Run it from
  the study folder or move the output there.
- **Cost:** several research sub-agents. Use for full studies, not quick checks.

### `storm-verify`
- **Argument:** always an explicit path to the study's `report.md` (without one it picks the newest
  report on disk and asks).
- **Works best** when report.md has a "Key claims" table (templates/report.md includes one).
- **Writes:** appends a "Verification & Claim Safety" section to report.md and adds frontmatter keys.
  Decline the HTML briefing unless the user asked for one.

### `market:market-analysis` (Trinity "market" plugin)
- **Only with an explicit user request.** Headless use needs a brief starting `MODE: dispatched`
  with slug, absolute outDir, date, numbered facts, category boundary, competitors to profile,
  ambition, target, provisional verdict and phases. It runs dozens of sub-agents and writes to
  `~/Documents/go-to-market/<slug>/`. It is SaaS-shaped; translate its TAM/ARPU language into the
  module's metrics when importing.

## 4. Skills not to invoke from a study

| Skill | Why |
|---|---|
| `deep-research` (security/CVE variant) | Built for vulnerability exposure analysis; halts without a personal stack file |
| `content-research` / `content-update` | Full content dossiers of one target; heavy downloads and transcription. Only if the user asks for a dossier |
| `market:business-plan` | Mandatory interactive grill, creates a git vault, SaaS finance tracks |
| `superpowers:brainstorming` or similar | Takes over the conversation with its own Q&A loop and hand-offs; use it before a study to settle goals, not inside one |

## 5. Adding an adapter

Add a row to the table and a brief section with: argument shape, gates and how to pre-answer them,
output location, cost, and fallback. Keep adapters here (core) only for general-purpose skills;
domain skills belong in the module's `MODULE.md`.
