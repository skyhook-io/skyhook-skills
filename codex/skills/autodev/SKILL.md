---
name: autodev
description: Use when the user asks to take a task end-to-end autonomously (e.g. "autodev", "/autodev", "build this on autopilot"). Runs the full chain — plan → implement → review → PR → converge — stopping only at real decisions.
metadata:
  short-description: Autopilot — plan, build, review, PR, converge
---

# Autodev (Codex)

Full-pipeline autopilot, Codex-side. Same workflow as Claude's `/autodev`; this
skill adapts it for a Codex cockpit.

**Canonical procedure:** read `~/.codex/skills/skyhook-skills-commands/autodev.md` and follow it
(chain, modes, plan gate, the `--auto` ceiling, hand-back). Apply these **Codex
translations** wherever it names a Claude command:

| Claude command | Codex equivalent |
|---|---|
| `/plan-loop` | the **plan-loop** skill |
| `/review-loop` | the **review-loop** skill |
| `/product-review` | the **product-review** skill |
| `/interface-scorecard` | the **interface-scorecard** skill |
| `/devils-advocate` | the **devils-advocate** skill |
| `/cross-review` (cross-model) | the **claude-review** skill — from Codex the secondary reviewer stays Claude (it reviews your work). Only if the user explicitly asks (`consult agy` / `consult gemini`), run `agy` headlessly with `--model gemini-4-neon-high --sandbox --settings '{"toolPermission":"proceed-in-sandbox","enableTerminalSandbox":true}' --disable-slash-commands --output-format text --print-timeout 10m` instead |
| `/competitive-research` (optional, when warranted) | the **competitive-research** skill |
| `/qa` | read the repo's `.claude/commands/qa.md` and follow it (fast tier while iterating; full suite once at the end, and CI on the pushed head counts) |
| `/pr` (verify + open/update PR) | inline via `git` + `gh`: run `/qa`, then create/update the PR (stage relevant files only, `--force-with-lease`). Write the body per `~/.codex/skills/skyhook-skills-commands/pr.md` — lead with motivation + design, re-derive don't append review-fix trivia |
| `/fix-pr-loop` (converge) | follow `~/.codex/skills/skyhook-skills-commands/fix-pr-loop.md` inline (full feedback inventory, skeptical triage, fix, push, close every bot thread — leave human and Discuss threads open; don't block on CodeQL >~2 min — note `CodeQL pending`) |
| `/request-approval` (after a `done` audit) | follow `~/.codex/skills/skyhook-skills-commands/request-approval.md` inline (only when `REVIEW_REQUIRED`; print the line if no Slack connector is available) |
| `/review-packet` | the **review-packet** skill |
| `/triage-findings`, `/fix-findings`, `/simple` | follow the canonical discipline inline from `~/.codex/skills/skyhook-skills-commands/` |

**Codex-specific reminders** (all canonical gates, Rigor Escalation Matrix, Definition of Done, ceiling, and honest-answer test come from `autodev.md`):
- Evaluate every triggered escalation gate (`product-review`, `interface-scorecard`, `devils-advocate`, multi-reviewer final-head sign-off, live-fixture testing) — an unrun triggered gate is `✗` (`not done`), never `✓`; use `⏸` only when a named user decision or missing access/env grant blocks it. For multi-reviewer sign-off from Codex, pair a fresh-context `codex exec` review (or fresh subagent) with the **claude-review** skill.
- For Codex's `claude-review` / `interface-scorecard` / `devils-advocate` calls to Claude on macOS, request unsandboxed execution so `claude -p` can read Keychain auth (never fall back to `ANTHROPIC_API_KEY`).
- Never merge, deploy to prod, push to `main`, hard-`--force`, or stage unrelated files.
