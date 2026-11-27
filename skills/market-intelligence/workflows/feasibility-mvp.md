# Feasibility and MVP plan

**Output:** `feasibility.md`.

1. Read the researcher `profile` from config. Feasibility is relative to that team.
2. Read the module's feasibility file (component list and typical effort drivers). If the module
   names domain skills (`skills:` in MODULE.md) and they are installed, load the relevant ones for
   the components you assess; they hold current engineering practice.
3. For each concept: list components, rate each low/med/high complexity with a reason, flag the
   two hardest, estimate effort as a range in weeks for the profile `[H]`, and list the main
   technical risk.
4. **MVP split**: the smallest version that tests the core promise (must-have), then expansions
   in priority order. The MVP should be testable with real users quickly.
5. **Validation plan**: what to measure in the first test (module metrics), the threshold that
   would mean "continue", and the threshold that means "rethink".
