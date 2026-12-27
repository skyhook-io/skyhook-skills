---
name: autodev
description: Use when the user asks to take a task end-to-end autonomously (e.g. "autodev", "/autodev", "build this on autopilot"). Runs the full chain — plan, implement, review, PR, converge — stopping only at real decisions.
---

# Autodev (Antigravity)

Full-pipeline autopilot adapted for Antigravity (`agy`).

**Canonical procedure:** read `../../../plugins/skyhook-skills/commands/autodev.md` relative to this skill's directory and follow it (chain, modes, plan gate, the `--auto` ceiling, definition of done, hand-back). Apply these **Antigravity translations** wherever it names a command:

| Canonical command | Antigravity equivalent |
|---|---|
| `/plan-loop` | the `plan-loop` skill (`../plan-loop/SKILL.md`) |
| `/review-loop` | the `review-loop` skill (`../review-loop/SKILL.md`) |
| `/cross-review` | the `cross-review` skill (`../cross-review/SKILL.md`) — from Antigravity, cross-review with another model family (**Codex** or **Claude**; honor the user's directive, or ask which second model to use if unspecified) |
| `/product-review` | the `product-review` skill (`../product-review/SKILL.md`) |
| `/interface-scorecard` | the `interface-scorecard` skill (`../interface-scorecard/SKILL.md`) |
| `/devils-advocate` | the `devils-advocate` skill (`../devils-advocate/SKILL.md`) |
| `/competitive-research` | the `competitive-research` skill (`../competitive-research/SKILL.md`) |
| `/qa` | read the repo's `.claude/commands/qa.md` and follow it (fast tier while iterating; full suite once at the end, and CI on the pushed head counts) |
| `/pr` | follow `../../../plugins/skyhook-skills/commands/pr.md` via `git` + `gh` (relevant files only, `--force-with-lease`, re-derive body from final state) |
| `/fix-pr-loop` | follow `../../../plugins/skyhook-skills/commands/fix-pr-loop.md` inline (full feedback inventory, skeptical triage, fix, push, close every bot thread — leave human and Discuss threads open) |
| `/request-approval` | follow `../../../plugins/skyhook-skills/commands/request-approval.md` inline |
| `/review-packet` | the `review-packet` skill (`../review-packet/SKILL.md`) |
| `/review`, `/simple`, `/triage-findings`, `/fix-findings` | follow the corresponding canonical files under `../../../plugins/skyhook-skills/commands/` |

**Antigravity-specific reminders** (all canonical gates, Rigor Escalation Matrix, Definition of Done, ceiling, and honest-answer test come from `autodev.md`):
- Evaluate every row of `autodev.md`'s Rigor Escalation Matrix (`product-review`, `interface-scorecard`, `devils-advocate`, multi-reviewer final-head sign-off, live-fixture testing) — an unrun triggered gate is `✗` (`not done`), never `✓`; use `⏸` only when a named user decision or missing access/env grant blocks it. For multi-reviewer sign-off from Antigravity, pair a fresh-context `self` subagent review with an external reviewer (**Codex** or **Claude**; or both when requested).
- When running `claude -p` or `codex exec` for cross-review / scorecard / devil's advocate, run unsandboxed (`BypassSandbox: true`) for network/Keychain auth (never fall back to `ANTHROPIC_API_KEY`).
- Never merge, deploy to prod, push to `main`, hard-`--force`, or stage unrelated files.
