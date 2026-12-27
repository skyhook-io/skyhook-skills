---
name: interface-scorecard
description: Score every type, field, JSON key, enum value, exported function, and parameter of an interface on need, name, and doc — independently by two models — before it becomes permanent. Use before shipping a wire shape, REST/MCP contract, public API, or enum set.
metadata:
  short-description: Independently score every element of an interface before it ships
---

Read `../skyhook-skills-commands/interface-scorecard.md` relative to this skill's
installed directory and follow it. In this repository, the source is
`../../../plugins/skyhook-skills/commands/interface-scorecard.md`.

**Codex / Cursor translation:**
- Resolve a **different** model family, default model pin, and CLI-enforced
  read-only invocation recipe from `../skyhook-skills-commands/cross-review.md`
  (from Codex → **Claude** via `claude -p`, run unsandboxed on macOS for Keychain
  auth, never falling back to `ANTHROPIC_API_KEY`; from Cursor → pick a model
  family different from your active model; `agy` opt-in only).
- Write your own scores to `<workdir>/self/` before reading `<workdir>/other/`,
  validate exit codes and full inventory coverage, and default to recommendations
  unless implementation was authorized.
