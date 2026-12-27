---
name: interface-scorecard
description: Score every type, field, JSON key, enum value, exported function, and parameter of an interface on need, name, and doc — independently by two models — before it becomes permanent. Use before shipping a wire shape, REST/MCP contract, public API, or enum set.
---

Read `../../../plugins/skyhook-skills/commands/interface-scorecard.md` relative to this skill's directory and follow it.

- From Antigravity, write your own scores to `gemini-scores.md` before reading the second model's scores (**Codex** or **Claude**, using the default models and CLI invocations in `../../../plugins/skyhook-skills/commands/cross-review.md`, launched first in the background so it is not anchored on yours).
- Merge both scorecards and triage every ≤3 score against the real code and sibling branches.
