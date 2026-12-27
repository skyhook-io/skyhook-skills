---
name: cross-review
description: Use when the user asks for an independent cross-model code review (e.g. "cross-review", "/cross-review", "have Codex or Claude review this"). Invokes another model family headlessly, prints findings verbatim, then triages them skeptically.
---

# Cross-Review (Antigravity)

**Canonical procedure:** read `../../../plugins/skyhook-skills/commands/cross-review.md` relative to this skill's directory and follow it — including independence rules, default model pins, the shared read-only review prompt, framing rules (never brief with conclusions), CLI-enforced read-only invocation recipes, verbatim printing, and skeptical triage.

**Antigravity specifics:**
- **Pick a non-`agy` secondary reviewer:** honor caller directive (`codex`, `claude`, `cursor`) or non-`agy` env/config (`SKYHOOK_REVIEWER` / `~/.claude/skyhook-skills.json`); if still unspecified, pick the first available of **Codex**, then **Claude**, and announce the choice (do not stall `--auto` to ask).
- **Execution:** run the headless reviewer CLI (`codex exec` with `< /dev/null` and `-s read-only`, `claude -p` with `--restricted --strict-mcp-config --permission-mode dontAsk --tools "Read,Grep,Glob" --add-dir "$REVIEW_DIR"`, or `cursor-agent` with `--mode ask --sandbox enabled`) unsandboxed (`BypassSandbox: true`, 10-min timeout) for network/Keychain auth — never fall back to `ANTHROPIC_API_KEY`.
