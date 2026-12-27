---
name: review-packet
description: Use when the user wants work packaged for guided human review (e.g. "review packet", "/review-packet", "prepare this for review", "make this easy to review"). Builds a right-sized review document with visual evidence/aides and clear open calls.
---

Read `../../../plugins/skyhook-skills/commands/review-packet.md` relative to this skill's directory and follow it.

- **Delivery default:** self-contained local HTML with a clickable absolute path for most PRs (especially when visual aides, screenshots, diagrams, or side-by-side diffs make review faster), concise Markdown when purely small/textual, or an available publishing integration when explicitly asked to publish/share (otherwise local HTML).
- Pick the visual aides that actually make this change fast to judge; never pad a small PR into a long essay.
