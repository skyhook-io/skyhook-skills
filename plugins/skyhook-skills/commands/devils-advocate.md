---
description: Adversarial design review — fan out skeptical cross-model reviewers, each attacking a different slice of a large design or multi-PR change, then judge their reports yourself
argument-hint: "[design doc, PR, or path] [focus…] [number of reviewers]"
---

# Devil's Advocate: try to knock the design down

Use this when a design or large change is mostly settled, and the cheapest
remaining risk is a flaw nobody has looked for: a wrong premise, an overlooked
angle, or an alternative never weighed.

**Default mode is assessment and recommendations — do not mutate the design doc,
code, or PR unless the caller authorized implementation** (e.g. explicit user
go-ahead, or post-plan-approval inside `/autodev`; pre-plan-gate calls stay
assessment-only and only fold accepted design adjustments into the plan).

**Altitude: decisions, not implementation.** Reviewers attack the high-level
choices — approach and architecture, data model and contracts, scale assumptions,
failure semantics, security/multi-tenancy, product/UX shape, alternatives, and
verification coverage. Line-level scrutiny happens on PRs (`/review-loop`); here
a code finding counts only when it exposes a design flaw.

## 1. Gather the material

- **The design or change surface.** Export docs to a local file reviewers can
  read (they cannot open authenticated links), or point them at the PRs/branches/diff.
- **Read-only code snapshot.** When launching parallel reviewers against a live
  checkout, prefer a detached read-only git worktree (remove afterward) so
  reviewers inspect a stable snapshot separate from active edits.
- **The evidence a skeptic needs:** measurements, earlier reviews/research, the
  code at the target head, and the baseline it replaces.
- **What is decided vs open.** Write down which decisions the user has already
  locked in and which are still open. Reviewers may challenge either, but should
  know which is which.

## 2. Carve the design into slices

- **Size by distinct risks:** 2–4 reviewers for a focused feature design or
  multi-component rollout; up to 6–8 for a broad architecture doc. Don't pad
  slices just to hit a headcount.
- **Each reviewer gets the whole context** plus a **distinct focus** (one major
  decision or closely related cluster). Cover every major decision once; overlap
  only at boundaries.
- **Typical slices:**
  - premise and alternatives;
  - data model, storage, or wire contracts;
  - consistency, concurrency, and failure semantics;
  - scale, latency, and cost model;
  - security, auth, and multi-tenancy;
  - how external/upstream systems actually behave;
  - product, UX, operator copy, and user journeys;
  - verification strategy: does the test/live proof actually establish the claims?
- For each slice, list seed claims to test — treat them as starting points, not a ceiling.

## 3. Brief each reviewer

Give each reviewer a common brief plus its slice:

- **The whole stack.** Name every PR/branch in the design. Before calling
  anything unused, redundant, or unreachable, check all of them.
- **Stance.** Be skeptical and try to knock the design down. Challenge premises,
  not only details.
- **Evidence bar.** Each finding states: claim, concrete failure scenario/input,
  evidence (`file:line`, doc section, measurement, or upstream behavior),
  impact, severity (`design-breaking`, `needs adjustment`, `minor`), and
  alternative. Mark each claim as `verified`, `inferred`, or `recalled`.
- **What held.** Report attacks the design survived — that is signal too.
- **Out of scope.** Style nits and pure line-level bugs PR review will catch.
- **Constraints (each paired with an exit):** strictly read-only — write **no**
  files (your final response IS the report captured by the parent); no
  network/cluster mutations unless granted; no broad builds/test suites. If a
  rule blocks an honest check, stop that item and report what would be needed.
- **Output:** verdict, findings (most severe first), what held, and open questions.

## 4. Run them in parallel (read-only, parent-captured, bounded wait)

Resolve the secondary reviewer(s) and model pins from `/cross-review` (Codex,
Claude, Cursor, or opt-in `agy`). Give each slice its own output directory
`<dir>` with an immutable `brief.md` and launch in the background with a bounded
wait (10 min per reviewer), recording exit codes on **every** recipe:

```bash
# Codex reviewer (read-only sandbox; -o captures final message; always redirect stdin)
cd <dir> && codex exec --skip-git-repo-check -m "<codex-model>" --effort high -s read-only \
  -C <repo-or-worktree> -o <dir>/report.md - < <dir>/brief.md > <dir>/log 2>&1; echo "exit=$?" > <dir>/result

# Claude reviewer (unsandboxed on macOS for Keychain auth; --restricted --strict-mcp-config + Read/Grep/Glob only, zero Bash/MCP; put diff/context in <dir> and expose via --add-dir)
cd <repo-or-worktree> && claude -p "Read <dir>/brief.md and follow it." --model "<claude-model>" \
  --restricted --strict-mcp-config --permission-mode dontAsk \
  --tools "Read,Grep,Glob" --allowedTools "Read" "Grep" "Glob" \
  --add-dir <dir> --no-session-persistence --output-format text > <dir>/report.md 2> <dir>/log; echo "exit=$?" > <dir>/result

# Cursor reviewer (read-only ask mode; never pass --force)
cd <repo-or-worktree> && cursor-agent -p "$(cat <dir>/brief.md)" --mode ask --sandbox enabled \
  --output-format text --model "<cursor-model>" > <dir>/report.md 2> <dir>/log; echo "exit=$?" > <dir>/result

# Antigravity CLI reviewer (opt-in only; run against a detached temporary worktree — agy --sandbox mounts workspace rw)
cd <detached-worktree> && agy -p "$(cat <dir>/brief.md)" --model "<agy-model>" --sandbox \
  --settings '{"toolPermission":"proceed-in-sandbox","enableTerminalSandbox":true}' \
  --disable-slash-commands --output-format text --print-timeout 10m > <dir>/report.md 2> <dir>/log; echo "exit=$?" > <dir>/result
```

- **Don't poll.** Wait reactively or continue independent work while reports land.
- **Validate completion:** check `result` (`exit=0`) and verify `<dir>/report.md`
  is non-empty and covers the assigned slice before counting it. Report any
  failed, timed-out, or partial slice explicitly as a coverage gap.
- **No secondary model available?** Run clean-context same-family subagents per
  slice and note the single-family limitation (or mark the gate `⏸` in
  `/autodev` if cross-model review is required).

## 5. Triage every report yourself

Reviewers are incentivized to find flaws, so verify every finding against the
real doc, code, and upstream behavior:
1. **Is it real?** Check whether the design already handles it or the premise is wrong.
2. **Is it important?** Scale impact by who it hits and how often.
3. **Does it sway the design?** Sometimes a mitigation beats a redesign.

Assign one verdict per finding:

| Verdict | Meaning |
|---|---|
| **Changes the design** | The design is wrong here and must change. |
| **Adjust** | Real gap, fixed within the design. |
| **Note** | Real, not worth acting on now (state why). |
| **Not real** | Cite concrete evidence. |

Tag real behavior bugs discovered in passing as **fix regardless** (high-priority
bug list that does not wait on design calls — apply only when implementation is
authorized, otherwise present with the report). Never auto-accept a finding, and
never dismiss one without evidence.

### 5b. Choosing between concrete shapes (optional)
When findings leave a choice between concrete alternatives (schemas, field
spellings, wording):
- Sketch each candidate as a concrete payload for the same cases side-by-side.
- If agent readability is the deciding factor and `/agent-read-test` is
  available, measure instead of arguing.
- For close judgment calls, run an independent clean-context judge panel across
  model families (default models from `/cross-review`), each picking one,
  ranking the rest, and arguing against its own pick; report the agreement matrix.

## 6. Report

- Lead with what changes (if anything), any **fix regardless** bugs, coverage
  gaps (failed/partial slices), and open calls for the user.
- Provide one table per slice: finding, verdict, and one-line evidence.
- List what the design survived.
- Only when the caller authorized edits (e.g. inside `/autodev` or after user
  approval), fold accepted changes into the design doc / PR.

Close with:

```
😈 devils-advocate · <design>
 reviewers      <completed>/<launched> · <models> · slices: <short list>
 findings       <n> raised → <c> change the design · <a> adjust · <k> note · <r> not real
 open for you   <calls>
```
