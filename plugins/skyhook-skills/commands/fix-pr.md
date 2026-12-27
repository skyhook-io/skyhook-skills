---
description: Fetch all PR feedback surfaces, triage skeptically by priority, and fix legitimate issues
---

# Fix PR Issues

Fetch PR feedback, triage skeptically by priority, and fix legitimate issues.

## Process

1. **Fetch all feedback surfaces & focus on latest state:** run `/fix-pr-loop`'s
   4-surface feedback inventory (unresolved inline review threads including
   **every** reply, review bodies, PR conversation comments, and check-run
   annotations). Prioritize each reviewer's most recent pass over obsolete
   earlier rounds, and read the actual code at every `file:line`.
2. **Categorize into priority buckets** (applying `/triage-findings` validity &
   Fix Evaluation — protecting primary UI copy from edge-case bloat while
   preserving the accuracy and safety floor):
   - **Must Fix:** real bugs, logic/race/data-corruption errors, realistic security issues, production-breaking changes, silent failures.
   - **Worth Considering:** confusing user-facing errors, copy bloat/leaks, resource leaks, clear perf/debugging issues.
   - **Quick Wins (<30s):** typos, unused imports, formatting, obvious naming fixes.
   - **Deprioritized (high bar):** generic test-coverage asks without concrete regression risk, theoretical bugs/security concerns, speculative refactors (YAGNI).
3. **Summarize & confirm:** output a compact triage table (`# | Reviewer | File:Line | Bucket | Verdict | Reasoning`) with your plan (fix Must Fix + Quick Wins + straightforward Worth Considering; skip Deprioritized with cited evidence) and ask *"Proceed with fixes, or adjust the plan?"* *(Skip confirmation when called inside `/fix-pr-loop` or `/autodev`.)*
4. **Apply confirmed fixes:** keep changes minimal and coherent (per `/fix-findings`), verify build/tests, and report what changed vs what was skipped.
