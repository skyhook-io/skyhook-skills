---
name: devils-advocate
description: Adversarial design review — fan out skeptical cross-model reviewers, each attacking a different slice of a large design or multi-PR change, then judge their reports. Use when stress-testing a large design, architecture doc, or multi-PR feature before it locks in.
---

Read `../../../plugins/skyhook-skills/commands/devils-advocate.md` relative to this skill's directory and follow it.

- From Antigravity, fan out reviewers across other model families — **Codex** (stdin redirected) and/or **Claude** (unsandboxed on macOS for Keychain auth), using the default models and CLI invocations in `../../../plugins/skyhook-skills/commands/cross-review.md` — or include Antigravity `research`/`self` subagents alongside external reviewers when split coverage is requested.
- Triage every report yourself against the real code and docs; never auto-accept or dismiss without evidence.
