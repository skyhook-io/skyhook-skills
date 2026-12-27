---
name: review-loop
description: Use when the user wants the current code proactively reviewed and fixed (e.g. "review-loop", "/review-loop", "review what I have and fix it"). Self + cross-model review → triage → fix → update PR, loop until clean.
metadata:
  short-description: Proactive self + cross-model review → triage → fix → update PR
---

# Review Loop (Codex)

Proactively review the current code and fix it, Codex/Cursor-side. Same workflow
as Claude's `/review-loop`.

**Canonical procedure:** read `../skyhook-skills-commands/review-loop.md`
relative to this skill's installed directory (repo source:
`../../../plugins/skyhook-skills/commands/review-loop.md`) and follow it (mode
contract, whole-PR scope, two-altitude review, skeptical triage, fix, update PR,
loop until clean, verification contract, caps, safety, summary ledger).

**Codex / Cursor translations:**
- **Self review** (`/review`, `/simple`) → follow `../skyhook-skills-commands/review.md` and `../skyhook-skills-commands/simple.md` inline (respect `review only` mode).
- **Product review** (`/product-review`) → the **product-review** skill.
- **Cross-model review** (`/cross-review`) → resolve a non-self reviewer per `../skyhook-skills-commands/cross-review.md` (from Codex → **claude-review** skill; from Cursor → pick a different model family from your active model; `agy` opt-in only).
- **Triage & fix** (`/triage-findings`, `/fix-findings`) → follow the canonical files under `../skyhook-skills-commands/` inline (return dispositions to this loop; skip fixes in `review only` mode).
- **`/qa`** → read `.claude/commands/qa.md` and follow it, or fall back to detected repo build/test commands (fast tier while iterating; full suite once at the end, CI on pushed head counts).
- **Update PR** (`/pr`) → via `git` + `gh` per `../skyhook-skills-commands/pr.md` (skip in `review only` or `no PR` mode; relevant files only, `--force-with-lease`, re-derive body from full diff).
