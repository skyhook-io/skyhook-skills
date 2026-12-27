---
name: autodev
description: Use when the user asks to take a task end-to-end autonomously (e.g. "autodev", "/autodev", "build this on autopilot"). Runs the full chain — plan → implement → review → PR → converge — stopping only at real decisions.
metadata:
  short-description: Autopilot — plan, build, review, PR, converge
---

# Autodev (Codex)

Full-pipeline autopilot, Codex/Cursor-side. Same workflow as Claude's `/autodev`.

**Canonical procedure:** read `../skyhook-skills-commands/autodev.md` relative
to this skill's installed directory (repo source:
`../../../plugins/skyhook-skills/commands/autodev.md`) and follow it. Apply
these **Codex/Cursor translations** wherever it names a Claude command:

| Claude command | Codex / Cursor equivalent |
|---|---|
| `/plan-loop` | the **plan-loop** skill |
| `/review-loop` | the **review-loop** skill |
| `/product-review` | the **product-review** skill |
| `/interface-scorecard` | the **interface-scorecard** skill |
| `/devils-advocate` | the **devils-advocate** skill |
| `/cross-review` (cross-model) | resolve a non-self reviewer per `../skyhook-skills-commands/cross-review.md` (from Codex → **claude-review** skill; from Cursor → pick a model family different from your active model; `agy` opt-in only) |
| `/competitive-research` | the **competitive-research** skill |
| `/qa` | read `.claude/commands/qa.md` and follow it, or fall back to detected repo build/test commands (fast tier while iterating; full suite once at the end, CI on pushed head counts) |
| `/pr` | inline via `git` + `gh` per `../skyhook-skills-commands/pr.md` (relevant files only, `--force-with-lease`, re-derive body from full diff) |
| `/fix-pr-loop` | follow `../skyhook-skills-commands/fix-pr-loop.md` inline (4-surface inventory, skeptical triage, close bot-only threads — leave human/human-replied and `Discuss` threads open; CodeQL >~2 min cap) |
| `/request-approval` | follow `../skyhook-skills-commands/request-approval.md` inline (only when `done` and `REVIEW_REQUIRED`; print the line if no Slack connector) |
| `/review-packet` | the **review-packet** skill |
| `/review`, `/simple`, `/triage-findings`, `/fix-findings` | follow the canonical files under `../skyhook-skills-commands/` inline |

**Host reminders** (all gates, scaling, freshness, ceiling, and DoD rules come from `autodev.md`):
- For multi-reviewer sign-off from Codex, pair a fresh-context `codex exec` review (or fresh subagent) with the configured cross-model reviewer (**claude-review**). From Cursor, pair a fresh-context review with a different model family.
- On macOS, run `claude -p` escalated/unsandboxed so it can read Keychain auth (using the read-only tool flags in `cross-review.md`; never fall back to `ANTHROPIC_API_KEY`).
- Never merge, deploy outside a designated permitted non-prod test env, push to `main`, hard-`--force`, or stage unrelated files.
