---
name: plan-loop
description: Use when the user asks to plan a task before coding (e.g. "plan-loop", "/plan-loop", "plan this out first"). Drafts a detailed plan, cross-reviews it with another model family, triages skeptically, iterates, and gates for sign-off.
---

# Plan Loop (Antigravity)

**Canonical procedure:** read `../../../plugins/skyhook-skills/commands/plan-loop.md` relative to this skill's directory and follow it (premise challenge, `file:line` evidence, Certain/Confident/Needs-input tiers, cross-review, skeptical triage, iterate, gate).

**Antigravity translations:**
- **Cross-review with a non-`agy` model family (nontrivial plans only):** write the plan (with a revision header) to a per-run temp dir (`PLAN_DIR="$(mktemp -d)"`, `"$PLAN_DIR/plan.md"`) and run the configured non-`agy` reviewer (default order: **Codex**, then **Claude**, announced — do not stall `--auto` to ask) using the canonical premise-first prompt from `plan-loop.md` and the exact model pins, CLI-enforced read-only flags, stdin-redirect, and macOS Keychain auth rules in `../../../plugins/skyhook-skills/commands/cross-review.md` (unsandboxed for network/Keychain auth).
- **Gate:** default mode stops for sign-off; `--auto` logs decisions to `NOTES.md` and stops only on the canonical autonomy ceiling.
