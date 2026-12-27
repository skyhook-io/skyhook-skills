---
name: review-loop
description: Use when the user wants the current code proactively reviewed and fixed (e.g. "review-loop", "/review-loop", "review what I have and fix it"). Self + cross-model review → triage → fix → update PR, loop until clean.
metadata:
  short-description: Proactive self + Claude review → triage → fix → update PR
---

# Review Loop (Codex)

Proactively review the current code and fix it, Codex-side — the proactive
counterpart to reacting to CI/Bugbot on a PR. Same workflow as Claude's
`/review-loop`.

**Canonical procedure:** read `~/.codex/skills/skyhook-skills-commands/review-loop.md` and follow it
(scope → review → triage → fix → update PR → loop; scenario ledger; fast-dev-loop; caps; safety; summary ledger).

**Codex translations:**
- **Self review** (`/review`, `/simple`) → follow `~/.codex/skills/skyhook-skills-commands/review.md` and `simple.md` inline.
- **Product review** (`/product-review`) → the **product-review** skill.
- **Cross-model review** (`/cross-review`) → the **claude-review** skill (Claude reviews your work). Only if the user explicitly asks (`consult agy` / `consult gemini`), run `agy` headlessly with `--model gemini-4-neon-high --sandbox --settings '{"toolPermission":"proceed-in-sandbox","enableTerminalSandbox":true}' --disable-slash-commands --output-format text --print-timeout 10m`.
- **Triage & fix** (`/triage-findings`, `/fix-findings`) → follow the canonical files inline (protect primary UI copy from edge-case bloat; cite evidence on every Skip).
- **`/qa`** → read the repo's `.claude/commands/qa.md` and follow it (fast tier while iterating; full suite once at the end, letting CI on the pushed head be that run).
- **Update PR** (`/pr`) → via `git` + `gh` per `~/.codex/skills/skyhook-skills-commands/pr.md` (relevant files only, `--force-with-lease`, re-derive the narrative instead of appending fix trivia). No PR yet ⇒ leave commits local and say so.
