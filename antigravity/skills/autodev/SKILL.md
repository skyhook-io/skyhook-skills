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
| `/cross-review` | the `cross-review` skill (`../cross-review/SKILL.md`) — from Antigravity, cross-review with a non-`agy` family (default order: **Codex**, then **Claude**, announced — honor caller directives; never stall `--auto` to ask) |
| `/product-review` | the `product-review` skill (`../product-review/SKILL.md`) |
| `/interface-scorecard` | the `interface-scorecard` skill (`../interface-scorecard/SKILL.md`) |
| `/devils-advocate` | the `devils-advocate` skill (`../devils-advocate/SKILL.md`) |
| `/competitive-research` | the `competitive-research` skill (`../competitive-research/SKILL.md`) |
| `/qa` | read `.claude/commands/qa.md` and follow it, or fall back to detected repo build/test commands (fast tier while iterating; full suite once at the end, CI on pushed head counts) |
| `/pr` | follow `../../../plugins/skyhook-skills/commands/pr.md` via `git` + `gh` (relevant files only, `--force-with-lease`, re-derive body from final state) |
| `/fix-pr-loop` | follow `../../../plugins/skyhook-skills/commands/fix-pr-loop.md` inline (4-surface inventory, skeptical triage, close bot-only threads — leave human/human-replied and `Discuss` threads open) |
| `/request-approval` | follow `../../../plugins/skyhook-skills/commands/request-approval.md` inline |
| `/review-packet` | the `review-packet` skill (`../review-packet/SKILL.md`) |
| `/review`, `/simple`, `/triage-findings`, `/fix-findings` | follow the corresponding canonical files under `../../../plugins/skyhook-skills/commands/` |

**Antigravity-specific reminders** (all gates, scaling, freshness, ceiling, and DoD rules come from `autodev.md`):
- For multi-reviewer sign-off from Antigravity, pair a fresh-context `self` subagent review with an external reviewer (**Codex** or **Claude**; or both when requested).
- When running `claude -p`, `codex exec`, or `cursor-agent`, use the CLI-enforced read-only flags in `../../../plugins/skyhook-skills/commands/cross-review.md` and run unsandboxed (`BypassSandbox: true`) for network/Keychain auth (never fall back to `ANTHROPIC_API_KEY`).
- Never merge, deploy outside a designated permitted non-prod test env, push to `main`, hard-`--force`, or stage unrelated files.
