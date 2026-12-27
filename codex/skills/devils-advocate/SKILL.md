---
name: devils-advocate
description: Adversarial design review — fan out skeptical cross-model reviewers, each attacking a different slice of a large design or multi-PR change, then judge their reports. Use when stress-testing a large design, architecture doc, or multi-PR feature before it locks in.
metadata:
  short-description: Fan out skeptical slice reviewers against a large design
---

Read `../skyhook-skills-commands/devils-advocate.md` relative to this skill's
installed directory and follow it. In this repository, the source is
`../../../plugins/skyhook-skills/commands/devils-advocate.md`.

**Codex / Cursor translation:**
- Resolve a **different** model family, default model pin, and CLI-enforced
  read-only invocation recipe from `../skyhook-skills-commands/cross-review.md`
  (from Codex → **Claude** via `claude -p`, run unsandboxed on macOS for Keychain
  auth, never falling back to `ANTHROPIC_API_KEY`; from Cursor → pick a model
  family different from your active model; `agy` opt-in only).
- Default mode is assessment and recommendations — do not mutate design docs or
  code unless implementation was authorized. Triage every report skeptically
  against the real code and docs yourself.
