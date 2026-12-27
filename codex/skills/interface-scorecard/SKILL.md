---
name: interface-scorecard
description: Score every type, field, JSON key, enum value, exported function, and parameter of an interface on need, name, and doc — independently by two models — before it becomes permanent. Use before shipping a wire shape, REST/MCP contract, public API, or enum set.
metadata:
  short-description: Two-model scorecard on need, name, and doc for interfaces
---

Read `../skyhook-skills-commands/interface-scorecard.md` relative to this skill's
installed directory and follow it. In this repository, the source is
`../../../plugins/skyhook-skills/commands/interface-scorecard.md`.

**Codex translation:**
- Running in Codex, the second model is **Claude** (`claude -p`, `--model opus`, read-only tools; run unsandboxed on macOS so it can read Keychain auth — never fall back to `ANTHROPIC_API_KEY`).
- Write your own scores to `codex-scores.md` before reading `claude-scores.md`, then merge and triage against the real code.
