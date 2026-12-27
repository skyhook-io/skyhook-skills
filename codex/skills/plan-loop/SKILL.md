---
name: plan-loop
description: Use when the user asks to plan a task before coding (e.g. "plan-loop", "/plan-loop", "plan this out first"). Draft a detailed plan, cross-review it with another model family, triage skeptically, iterate, then gate for sign-off.
metadata:
  short-description: Plan → cross-review → triage → gate
---

# Plan Loop (Codex)

Settle a plan before any code, Codex/Cursor-side. Same workflow as Claude's
`/plan-loop`.

**Canonical procedure:** read `../skyhook-skills-commands/plan-loop.md` relative
to this skill's installed directory (repo source:
`../../../plugins/skyhook-skills/commands/plan-loop.md`) and follow it (premise
challenge, `file:line` evidence, Certain/Confident/Needs-input tiers,
cross-review, skeptical triage, iterate, gate).

**Codex / Cursor translations:**
- **Cross-review with a DIFFERENT model family (nontrivial plans only):** resolve
  the non-self secondary reviewer, model pin, and CLI-enforced read-only flags
  from `../skyhook-skills-commands/cross-review.md` (from Codex → **Claude** via
  `claude -p`; from Cursor → pick a different model family from your active
  model; `agy` opt-in only).
  Write the plan (with a revision header) to a per-run temp dir
  (`PLAN_DIR="$(mktemp -d)"`, `"$PLAN_DIR/plan.md"`) and pass the canonical
  premise-first critique prompt from `plan-loop.md` telling the reviewer to read
  `"$PLAN_DIR/plan.md"`.
  On macOS, run `claude -p` escalated/unsandboxed for Keychain auth (never fall
  back to `ANTHROPIC_API_KEY`); use `stream-json` to monitor progress and triage
  the final `result` text.
- **Triage inline** per `../skyhook-skills-commands/triage-findings.md` (do not
  edit repo code during plan critique; cap at 2 cross-review cycles).
- **Gate:** default mode **stops for sign-off** before coding; `--auto` resolves
  Needs-input with best judgment, logs each call to `NOTES.md`, and proceeds —
  except a ceiling decision (**prod deploys or any deploy outside a designated
  permitted non-prod test env** · data migrations · external publish/money ·
  security/auth/secrets · breaking public API or destructive file ops) stops
  regardless.

Narrate phases with the canonical glyph banners and close with the short summary
ledger. When invoked by **autodev**, the approved/assumed plan flows straight
into implementation.
