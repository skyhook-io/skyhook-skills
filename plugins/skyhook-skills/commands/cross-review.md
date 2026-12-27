---
description: Cross-model review by the configured secondary reviewer (codex, claude, cursor, or opt-in agy), printed verbatim, then triaged skeptically
argument-hint: "[codex|claude|cursor|agy] [--base <ref>] [focus…]   (default: configured reviewer)"
---

# Cross-Review — canonical secondary reviewer & model defaults

Hand the current change to a **different model family** for an independent
review, print its findings verbatim, then stress-test them (never auto-accept).
This file is the **single source of truth** for secondary-model defaults,
read-only CLI invocation recipes, and framing rules across `/plan-loop`,
`/review-loop`, `/devils-advocate`, `/interface-scorecard`, and `/codex-review`.

## Step 1 — Resolve the reviewer + model
**Independence rule (applies to directives, env, config, and defaults):** never
select your own running host or active driving model family as the secondary
reviewer (e.g., if Cursor is driving on Claude, pick a non-Claude reviewer/model).

Pick the **reviewer** first (first valid non-self match wins):
1. **Directive in `$ARGUMENTS`** — `codex` / `claude` / `cursor` / `agy` (`gemini` → `agy`).
2. **Env** — `SKYHOOK_REVIEWER`.
3. **Config** — `~/.claude/skyhook-skills.json` (`reviewer`).
4. **Host default:** from Claude → `codex`; from Codex → `claude`; from Antigravity (`agy`) → first available of `codex`, then `claude` (announce the choice — do not stall `--auto` to ask).

Then resolve the **model** for the chosen reviewer (first match wins):
1. Explicit model override in `$ARGUMENTS` (`use <model>` or bare model id).
2. `SKYHOOK_REVIEW_MODEL` or config `model` — **only if** the resolved reviewer matches the env/config reviewer (never pass `codex`'s model to `claude` or `cursor` when overridden by a directive!).
3. Default model from the table below:

| Reviewer | Default model | Notes |
|---|---|---|
| `codex` *(default from Claude)* | **`gpt-6.3-astra`** | Latest Astra tier (do not use Sol; no moving alias — bump here when a newer Astra ships) |
| `claude` *(default from Codex)* | **`opus`** | Moving alias tracking latest Opus |
| `cursor` | **`gpt-5.6-high`** | Keep on a non-Claude model when driving from Claude |
| `agy` *(opt-in only)* | **`gemini-4-neon-high`** | Only when explicitly requested via directive, env, or config — never an implicit default |

Announce what resolved, e.g. `### 🔁 CROSS-REVIEW · codex (gpt-6.3-astra)`.

## Step 2 — Resolve scope
Default: **whole branch plus uncommitted work** — committed branch diff
(`git diff main...HEAD`) **plus** staged, unstaged, and relevant untracked
changes. `--base <ref>`, `--commit <sha>`, or `uncommitted` narrow it. Announce
the exact scope and reviewed SHA before invoking the reviewer.

## Step 3 — Run the reviewer (foreground, 10-min timeout)

**Don't brief the reviewer with your conclusions.** Give scope and focus
*areas*, never your summary of what the change does, why it is correct, or what
to sign off on. Final rounds use a full-scope adversarial review, not "verify
these fixes."

**Shared read-only review prompt** (used by CLI reviewers below; for zero-Bash
Claude replace *"Use git to inspect `<SCOPE>`"* with *"Read `$REVIEW_DIR/diff.patch`
(and `$REVIEW_DIR/untracked.txt` if present) covering `<SCOPE>`"*):
> *"You are doing a READ-ONLY code review. Do NOT modify files, run builds/tests, or commit. Use git to inspect `<SCOPE>` (committed branch diff plus any staged/unstaged/untracked changes unless narrowed), read the changed files, and report findings. FIRST judge at altitude: is this the right thing to build, is the design/approach sound, and is practical risk/blast radius mitigated — raise intent/design/risk problems first and loudest. THEN find correctness bugs, security issues, silent failures, races, logic errors, breaking API changes, and user-facing copy usability issues (per `/product-review` §4 and `/triage-findings`: flag walls of text, reviewer-footnote prose, or internal leaks while preserving an accuracy and irreversible-risk safety floor — suggest progressive disclosure or separate agent/API copy rather than stuffing rare caveats into primary UI text). For each finding: severity, `file:line`, what breaks, concrete fix. Skip pure style nits. Concise numbered list."*

Use enforced read-only modes/tool restrictions wherever the CLI supports them
(never describe prompt-only rules as OS-enforced isolation):

- **codex (from Claude, via official codex plugin):**
  ```bash
  SCRIPT="$(ls -t ~/.claude/plugins/cache/openai-codex/codex/*/scripts/codex-companion.mjs 2>/dev/null | head -1)"
  node "$SCRIPT" review --base <ref> --model "<model>"                          # branch mode (mergeBase..HEAD only)
  node "$SCRIPT" adversarial-review --base <ref> --model "<model>" "<focus…>"   # branch mode + focus prose
  node "$SCRIPT" review --scope working-tree --model "<model>"                  # uncommitted working-tree edits
  ```
  **Important scope note:** `--base <ref>` reviews `mergeBase..HEAD` only and
  **excludes** uncommitted edits; `--scope auto` on a dirty tree reviews the
  working tree only. When both committed and uncommitted changes exist, run
  **both** `--base <ref>` and `--scope working-tree` (do not commit user changes
  just to fit a single pass unless committing was independently authorized). For
  `--commit <sha>` (unsupported by the companion) or `spawnSync git ENOBUFS`
  (binary files), use `codex exec` below or `node "$SCRIPT" task "<prompt>"`.
- **codex (standalone CLI, e.g. from Antigravity, `/plan-loop`, `/devils-advocate`, `/interface-scorecard`):**
  ```bash
  codex exec -m "<model>" --effort high -s read-only "<prompt>" < /dev/null
  ```
  **Always redirect stdin** (`< /dev/null` or `< brief.md`), or `codex exec`
  hangs. Use `-o <file>` when capturing the final message directly to a report.
- **claude (from Codex / Antigravity — truly read-only, zero Bash/MCP):**
  Generate `"$REVIEW_DIR/diff.patch"` (`REVIEW_DIR="$(mktemp -d)"`) in the
  parent **per the resolved Step 2 scope**, aborting on any `git` failure (`set -euo pipefail`):
  - **Default (whole branch + uncommitted):** `git diff <base>...HEAD`, `git diff --cached`, `git diff`, plus `git ls-files --others --exclude-standard > "$REVIEW_DIR/untracked.txt"`.
  - **`uncommitted` / WIP:** `git diff --cached`, `git diff`, plus `untracked.txt`.
  - **`--commit <sha>`:** `git show <sha>` (run Claude from a detached worktree at `<sha>` when inspecting a historical commit so repo reads match).
  Then run Claude without `Bash`, user settings, or MCP servers (carrying any
  caller focus/scenario matrix in the prompt):
  ```bash
  claude -p "<prompt referencing $REVIEW_DIR/diff.patch and <SCOPE>>" --model "<model>" \
    --restricted --strict-mcp-config --permission-mode dontAsk \
    --tools "Read,Grep,Glob" --allowedTools "Read" "Grep" "Glob" \
    --add-dir "$REVIEW_DIR" --no-session-persistence \
    --output-format stream-json --include-partial-messages --verbose
  ```
  Run unsandboxed on macOS so `claude -p` can read Keychain auth; **never** fall
  back to `ANTHROPIC_API_KEY`. `--restricted --strict-mcp-config` ignores
  user/project settings and MCP servers, removes `Bash` and code-running tools,
  and confines `Read`/`Grep`/`Glob` to cwd plus `--add-dir "$REVIEW_DIR"`.
  Extract the final `result` text (or use `--output-format text` when redirecting
  directly to a report file).
- **cursor:**
  ```bash
  cursor-agent -p "<prompt>" --mode ask --sandbox enabled --output-format text --model "<model>"
  ```
  (`--mode ask` is read-only; do **not** pass `--force` / `--yolo`.)
- **agy (Antigravity CLI — opt-in only):**
  `agy --sandbox` mounts the workspace read-write; **always** run `agy` against
  a detached temporary git worktree (materializing any in-scope uncommitted
  changes into that worktree first, and removing the worktree afterward) rather
  than the live checkout:
  ```bash
  cd <detached-worktree> && agy -p "<prompt>" --model "<model>" --sandbox \
    --settings '{"toolPermission":"proceed-in-sandbox","enableTerminalSandbox":true}' \
    --disable-slash-commands --output-format text --print-timeout 10m
  ```

If a reviewer is missing, unauthenticated, or exits non-zero, surface the error
verbatim and stop — never fabricate findings.

## Step 4 — Print findings **verbatim**
Reproduce the reviewer's final text inside a fenced block with no summarizing,
rewording, or re-ranking:
```
## 🔁 <reviewer> (<model>) review — verbatim

<exact stdout / final result text>
```

## Step 5 — Triage skeptically (do NOT auto-accept)
Apply `/triage-findings`: verify every finding against the real code at
`file:line`, **cite evidence on every Skip**, protect primary UI copy from
edge-case bloat while keeping the accuracy/safety floor, and emit the
`Fix · Skip · Discuss` table + scoreboard. When invoked standalone, wait for
confirmation before editing; when invoked inside a parent loop (`/review-loop`,
`/plan-loop`, `/autodev`), return dispositions to the parent workflow.
