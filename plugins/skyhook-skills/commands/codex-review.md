---
description: Run the native Codex review (codex plugin), print findings verbatim, then triage them skeptically
argument-hint: "[--base <ref>] [--scope auto|working-tree|branch] [--commit <sha>] [focus…]  (default: whole branch + working tree)"
allowed-tools: Bash(node:*), Bash(ls:*), Bash(git status:*), Bash(git log:*), Bash(git diff:*), Bash(git rev-parse:*), Read, Grep, Glob
---

# Codex Review — native `codex` plugin + skeptical triage

Thin wrapper forcing the **`codex`** route of `/cross-review` through the
official `codex` plugin's companion (`codex-companion.mjs`). Follow
`/cross-review` for default model (`gpt-6.3-astra`), framing rules (never brief
with conclusions), verbatim printing, and `/triage-findings` skeptical triage.

## Step 1 — Locate `codex-companion.mjs`
```bash
SCRIPT="$(ls -t ~/.claude/plugins/cache/openai-codex/codex/*/scripts/codex-companion.mjs 2>/dev/null | head -1)"
echo "$SCRIPT"
```
If empty, tell the user to install `codex` from the `openai-codex` marketplace
— do **not** fall back to a hand-rolled `codex exec review`. If setup is needed,
run `node "$SCRIPT" setup` once and retry.

## Step 2 — Resolve scope & run (foreground, 10-min Bash timeout)
Use the default model from `/cross-review` (`gpt-6.3-astra`) unless overridden.
Check `git status --short` first: the companion's `--base <ref>` covers
`mergeBase..HEAD` only (skipping uncommitted edits), while `--scope working-tree`
covers only uncommitted edits. If both exist, run **both** passes (do not commit
user changes just to fit one pass unless committing was independently
authorized); for `--commit <sha>` (not supported by the companion), use
`codex exec` from `/cross-review`.

- **Scope flags only (no prose)** — `review` rejects custom focus text:
  ```bash
  node "$SCRIPT" review --base <ref> --model gpt-6.3-astra                  # committed branch vs <ref>
  node "$SCRIPT" review --scope working-tree --model gpt-6.3-astra          # uncommitted working tree
  ```
- **Design/intent lens or focus areas** — `adversarial-review` accepts trailing
  focus text (prefer this on substantive changes):
  ```bash
  node "$SCRIPT" adversarial-review --base <ref> --model gpt-6.3-astra "Focus on: <areas>. Challenge design/approach first, then correctness bugs, silent failures, races, and copy usability (preserving the accuracy and safety floor)."
  ```

Default `--base main` (honor `--scope auto|working-tree|branch` when passed).
For an async review with no triage, point the user to `/codex:review --background`.
Surface any error verbatim and stop.

## Step 3 — Print verbatim & triage skeptically
Reproduce stdout verbatim under `## 🔵 Codex's review (verbatim)`, then run
`/triage-findings` (verify every `file:line`, cite evidence on every **Skip**,
emit the `Fix · Skip · Discuss` table + scoreboard; confirm before editing when
standalone, or return dispositions to the calling loop).
