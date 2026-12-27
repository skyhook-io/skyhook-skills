---
name: devils-advocate
description: Adversarial design review — fan out skeptical cross-model reviewers, each attacking a different slice of a large design or multi-PR change, then judge their reports. Use when stress-testing a large design, architecture doc, or multi-PR feature before it locks in.
metadata:
  short-description: Fan out skeptical slice reviewers against a large design
---

Read `../skyhook-skills-commands/devils-advocate.md` relative to this skill's
installed directory and follow it. In this repository, the source is
`../../../plugins/skyhook-skills/commands/devils-advocate.md`.

**Codex translation:**
- Running in Codex, the other model family is **Claude** (`claude -p`, `--model opus`, read-only tools; run unsandboxed on macOS so it can read Keychain auth — never fall back to `ANTHROPIC_API_KEY`). Use opt-in `agy` (`gemini-4-neon-high`) as an additional family when requested.
- Triage every report skeptically against the real code and docs yourself.
