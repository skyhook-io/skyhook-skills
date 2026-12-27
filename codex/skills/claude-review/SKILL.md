---
name: claude-review
description: Use when the user asks for a cross-review by Claude (e.g. types "claude-review", "/claude-review", or "have Claude review this"). Invokes Claude Code headlessly to review the current branch/changes, prints Claude's findings verbatim, then triages them skeptically instead of auto-agreeing.
metadata:
  short-description: Claude reviews this branch; you triage skeptically
---

# Cross-Review: Claude reviews, you triage

You are running **inside a Codex session**. This skill hands the current change
off to **Claude Code** (a different model + harness) for an independent review,
shows the user exactly what Claude said, and then makes you stress-test those
findings instead of rubber-stamping them.

The point is an adversarial second opinion: Claude is the reviewer, you are the
skeptic. Do **not** assume Claude is right, and do **not** assume it is wrong.
Verify against the actual code.

If the user passed a scope or focus argument with the invocation, use it (Step
1). Otherwise default to reviewing this branch vs `main`. For scenario-sensitive
work such as copy, diagnostics, remediation guidance, detector precision, error
classification, permissions/security posture, or UI states, include the scenario
list in Claude's prompt and ask Claude to validate each scenario explicitly.

---

## Step 1 — Resolve scope

```bash
git status --short
git log --oneline main..HEAD 2>/dev/null | head -20
git rev-parse HEAD
```

- no argument → review the **whole branch plus uncommitted work**: committed
  branch diff against `main` (fall back to `master`, then the default upstream
  if `main` is absent) **plus** staged, unstaged, and relevant untracked changes
- `uncommitted` / `wip` → review staged + unstaged + untracked changes
- a hex sha → review just that commit
- anything else → treat it as the base branch name

State the resolved scope and exact reviewed ref/SHA before invoking Claude:
branch reviews use `HEAD` plus any uncommitted working-tree changes present,
commit-scope reviews use the requested commit SHA, and uncommitted/WIP reviews
use `HEAD` plus the dirty worktree. Claude's verdict applies only to that
reviewed ref plus any uncommitted changes included in scope. If you later amend,
commit, or push fixes, do not say Claude reviewed the final head unless you
reran Claude on that new head (or carried forward prior full-scope sign-off over
a documented non-behavioral delta per `review-loop.md`).

## Step 2 — Run Claude's review (headless)

**Don't brief the reviewer with your conclusions.** Give scope and focus
*areas*, never your summary of what the change does, why it is correct, or what
to sign off on. Your assumptions are what is under review: an author's comment
stating an assumption gets accepted by every reviewer who reads it as context.
Final rounds use an adversarial review of the full scope, not "verify these
fixes." Run the review through the documented command; a hand-written prompt is
where framing creeps in.

Invoke Claude Code in strictly read-only print mode. Generate the exact diff
in the parent **for the resolved Step 1 scope** (aborting on any `git` error
via `set -euo pipefail`) so Claude needs **zero `Bash` access**, ignores
user/project settings (`--restricted`), and skips all MCP servers
(`--strict-mcp-config`). Build the `<SCOPE>` clause from Step 1 (e.g. "this
branch vs main plus uncommitted changes", "the uncommitted changes", "commit
<sha>") and preserve any user-specified focus or scenario matrix in the prompt
— do not collapse it into generic "review this PR" wording:

```bash
set -euo pipefail
REVIEW_DIR="$(mktemp -d)"
# Pick the diff command matching the resolved Step 1 scope:
# 1. Default (whole branch vs <base> + uncommitted):
{ git diff <base>...HEAD && git diff --cached && git diff; } > "$REVIEW_DIR/diff.patch"
git ls-files --others --exclude-standard > "$REVIEW_DIR/untracked.txt"
# 2. Uncommitted / WIP only:
# { git diff --cached && git diff; } > "$REVIEW_DIR/diff.patch"
# git ls-files --others --exclude-standard > "$REVIEW_DIR/untracked.txt"
# 3. Single commit <sha> (run Claude from a detached worktree at <sha> so file reads match):
# git show <sha> > "$REVIEW_DIR/diff.patch"

claude -p "You are doing a READ-ONLY code review of <SCOPE>. Read $REVIEW_DIR/diff.patch (and $REVIEW_DIR/untracked.txt if present) plus the full changed files in the repo, and report findings. Preserve any requested focus areas or scenario matrix: <FOCUS_OR_SCENARIOS>. FIRST judge the whole change at altitude: is this the right thing to build, is the design/approach sound (architecture, abstractions, and for UI the layout + user journey), and is the practical risk/blast radius understood and mitigated by tests or guardrails — a clean implementation of the wrong thing is still wrong, so raise design/intent/risk problems first and loudest. THEN find correctness bugs, security issues, silent failures, race conditions, logic errors, breaking API changes, and user-facing copy usability issues (per /product-review §4 and /triage-findings: flag walls of text, reviewer-footnote prose, or internal leaks while preserving an accuracy and irreversible-risk safety floor — suggest progressive disclosure or separate agent/API copy rather than stuffing rare caveats inline into primary UI text). For each finding give: severity, file:line, what actually breaks, and a concrete fix. Skip pure style nits. Output a concise numbered findings list." \
  --model opus \
  --restricted \
  --strict-mcp-config \
  --permission-mode dontAsk \
  --tools "Read,Grep,Glob" \
  --allowedTools "Read" "Grep" "Glob" \
  --add-dir "$REVIEW_DIR" \
  --no-session-persistence \
  --output-format stream-json \
  --include-partial-messages \
  --verbose
```

Notes:
- **Use streaming output.** Plain `claude -p` buffers until the final answer, so
  real reviews can look hung while Claude is reading, thinking, or running
  tools. With `stream-json`, treat streamed `tool_use`, `thinking_tokens`, and
  `ping` events as progress. Do not interrupt solely because no final prose has
  appeared. A healthy review can spend several minutes reading files and thinking
  before the final `result`; debug only if the process exits/errors or the stream
  produces no events for several minutes.
- **Allow several minutes** — a cross-model review is slow and consumes a full
  Claude turn. This runs in your sandbox; the network/process call may need
  escalation. If your shell enforces a short command timeout, raise it (5–10 min).
- **If you suspect auth/tooling, test the smallest case first:**
  `claude -p "Return exactly OK." --model opus --no-session-persistence`. If
  that works, a long review with no final prose is probably just buffering or an
  in-progress review, not a login failure.
- **Model:** pinned to `--model opus` (matching `/cross-review`) so the reviewer
  is always Claude's strong model regardless of the user's day-to-day default.
  Swap it only if the user asks for a specific model (and if driving from Cursor
  on Claude, pick a non-Claude reviewer instead).
- If Claude errors (not logged in, no diff, etc.), surface the raw error and
  stop — don't fabricate findings.
- `--restricted --strict-mcp-config --permission-mode dontAsk` paired with
  `--tools "Read,Grep,Glob"` and `--add-dir "$REVIEW_DIR"` removes `Bash` and
  all code-running tools, ignores `~/.claude/settings.json` and project
  settings, skips MCP servers, and confines read tools strictly to cwd +
  `"$REVIEW_DIR"` — genuine read-only isolation even when running unsandboxed
  for macOS Keychain auth. Clean up `"$REVIEW_DIR"` afterward.
- **Auth / sandbox (important):** `claude -p` reads its login from the macOS
  **Keychain** (`Claude Code-credentials`), which Codex's sandbox can't reach — so
  it reports `Not logged in · /login` **even though Claude is fully logged in**
  (a plain-shell `claude -p "ok"` proves it). Run this call **escalated /
  unsandboxed** (request approval) so it can read the Keychain and use the
  subscription. **Do NOT fall back to `ANTHROPIC_API_KEY`** — cross-review stays on
  the subscription, never billed via the API. If escalation is unavailable, **stop
  and tell the user the cross-review is blocked** (do a self-triaged pass, marked
  as a gap) rather than working around it. Never conclude Claude is logged out
  from this error — it's a sandbox-vs-Keychain gap.

## Step 3 — Print Claude's findings **as-is**

From the streamed JSON, extract the final `result` value and reproduce that text
**verbatim** in a fenced block — do not summarize, reword, re-rank, or drop
anything. Do not paste the JSON event stream, signed thinking metadata, or tool
event noise as the review. The user wants the raw second opinion first.

If you captured the stream to a JSONL file, extract the review with:

```bash
jq -r 'select(.type == "result") | .result' /tmp/claude-review.jsonl
```

If you did not capture it to a file, use the command runner's final `result`
object. Do not treat streamed `assistant` partial text, tool outputs, or
truncated event logs as the authoritative review.

```
## 🟣 Claude's review (verbatim)

<exact stdout from claude -p>
```

Verbatim means verbatim, even if long.

## Step 4 — Triage skeptically (do NOT auto-agree)

For **each** finding Claude raised:

1. **Understand the claim** — restate what Claude is actually asserting.
2. **Read the real code** at the referenced `file:line` yourself — don't trust
   the pasted snippet; it may be stale or out of context.
3. **Validity** — real, or a false positive? Did Claude misread control flow,
   miss a caller-side guarantee, miss validation elsewhere, or misunderstand the
   framework? Cross-model reviewers often flag things already handled.
4. **Severity** — practical or theoretical? Default to **Skip** for defensive
   guards against impossible states, redundant-with-framework checks, missing
   tests for trivial code, and speculative future concerns. Default to **Fix**
   when it's genuinely correct and clearly better — correctness matters, size
   doesn't.
5. **Fix** — if valid, the right fix (which may differ from Claude's suggestion).

Then emit the triage table:

| # | Claude finding | Verdict | Why (verified against code) | Action |
|---|----------------|---------|-----------------------------|--------|

Verdicts: **Fix** · **Skip** · **Discuss**.

For every **Skip**, name specifically what Claude missed (cite the file:line of
the mitigating code). A bare "disagree" is not acceptable — show the evidence.

## Step 5 — Confirm before changing anything (standalone only)

End with a one-line scoreboard ("Claude raised N · Fix X · Skip Y · Discuss Z").

- **Standalone:** ask **"Want me to apply the confirmed fixes?"** — do not edit,
  commit, or push until the user says go.
- **Inside a parent workflow** (`review-loop`, `plan-loop`, `fix-pr-loop`, or
  `autodev`): skip the confirmation prompt and return the verbatim findings +
  triage dispositions to the parent workflow, which owns whether to apply fixes
  or stop (never edit in `review only` or plan-critique mode).
