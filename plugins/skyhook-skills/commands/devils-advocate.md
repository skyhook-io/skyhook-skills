---
description: Adversarial design review — fan out skeptical cross-model reviewers, each attacking a different slice of a large design or multi-PR change, then judge their reports yourself
argument-hint: "[design doc, PR, or path] [focus…] [number of reviewers]"
---

# Devil's Advocate: try to knock the design down

Use this when a design or large multi-PR change is mostly settled, and the cheapest remaining risk is a flaw nobody has looked for: a wrong premise, an overlooked angle, or an alternative never weighed.

Send skeptical reviewers at different slices of the design, then judge their reports yourself.

**Altitude: decisions, not implementation.** Reviewers attack the high-level choices — approach and architecture, data model and contracts, scale assumptions, failure semantics, security/multi-tenancy, product/UX shape, alternatives, and verification coverage. Line-level scrutiny happens on PRs (`/review-loop`); here a code finding counts only when it exposes a design flaw.

## 1. Gather the material

- **The design or change surface.** Export docs to a local file reviewers can read (they cannot open authenticated links), or point them at the PRs/branches/diff.
- **The evidence a skeptic needs:** measurements, earlier reviews/research, the code at the target head (read-only), and the baseline it replaces.
- **What is decided vs open.** Write down which decisions the user has already locked in and which are still open. Reviewers may challenge either, but should know which is which.

## 2. Carve the design into slices

- **Use 3–8 reviewers:** ~6–8 for a large architecture doc, 3–4 for a multi-PR feature implementation.
- **Each reviewer gets the whole context** plus a **distinct focus** (one major decision or closely related cluster). Cover every major decision once; overlap only at boundaries.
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

- **The whole stack.** Name every PR/branch in the design. Before calling anything unused, redundant, or unreachable, check all of them.
- **Stance.** Be skeptical and try to knock the design down. Challenge premises, not only details.
- **Evidence bar.** Each finding states: claim, concrete failure scenario/input, evidence (`file:line`, doc section, measurement, or upstream behavior), impact, severity (`design-breaking`, `needs adjustment`, `minor`), and alternative. Mark each claim as `verified`, `inferred`, or `recalled`.
- **What held.** Report attacks the design survived — that is signal too.
- **Out of scope.** Style nits and pure line-level bugs PR review will catch.
- **Constraints (each paired with an exit):** read-only on repos; writes only in its own report directory; no network/cluster mutations unless granted; low machine load (no broad builds/test suites). If a rule blocks an honest check, stop that item and report what would be needed.
- **Output:** verdict, findings (most severe first), what held, and open questions. Codex reviewers write a report file in their own `-C <dir>` directory; Claude reviewers invoked via stdout redirection (`> report.md`) print the report directly to stdout and write **no** files.

## 4. Run them in parallel

Resolve the secondary model the same way `/cross-review` does (configured Codex `gpt-6.3-astra`, Claude `opus`, Cursor `gpt-5.6-high`, or opt-in `agy` `gemini-4-neon-high`). Give each reviewer its own directory with a `brief.md` and launch in the background:

```bash
# Codex reviewer (always redirect stdin so codex exec does not hang)
cd <dir> && codex exec --skip-git-repo-check -m gpt-6.3-astra -C <dir> -s workspace-write \
  -c model_reasoning_effort=high - < brief.md > log 2>&1; echo "exit=$?" > result

# Claude reviewer (run unsandboxed on macOS for Keychain auth; brief instructs stdout only, no file writes)
cd <dir> && claude -p "$(cat brief.md)" --model opus --permission-mode default \
  --allowedTools Read Grep Glob Bash --no-session-persistence --output-format text > report.md 2> log

# Cursor reviewer (when configured instead of Codex/Claude)
cd <dir> && cursor-agent -p "$(cat brief.md)" --output-format text --model gpt-5.6-high --force > report.md 2> log
```

- **Don't poll.** Wait reactively or continue other independent work while reports land.
- **No secondary model available?** Run clean-context same-family subagents per slice and note the single-family limitation in the report (or mark the gate `⏸` in `/autodev` if cross-model review is required).

## 5. Triage every report yourself

Reviewers are incentivized to find flaws, so verify every finding against the real doc, code, and upstream behavior:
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

Put real behavior bugs discovered in passing into a **fix regardless** bucket — they do not wait on design calls. Never auto-accept a finding, and never dismiss one without evidence.

### 5b. Choosing between concrete shapes (optional)
When findings leave a choice between concrete alternatives (schemas, field spellings, wording):
- Sketch each candidate as a concrete payload for the same cases side-by-side.
- If agent readability is the deciding factor and `/agent-read-test` is available, measure instead of arguing.
- For close judgment calls, run an independent clean-context judge panel across model families (e.g. Claude, Codex, and `agy` `gemini-4-neon-high`), each picking one, ranking the rest, and arguing against its own pick; report the agreement matrix.

## 6. Report

- Lead with what changes (if anything) and open calls for the user.
- Provide one table per slice: finding, verdict, and one-line evidence.
- List what the design survived.
- Update the design doc / PR with accepted changes and open calls.

Close with:

```
😈 devils-advocate · <design>
 reviewers      <n> · <models> · slices: <short list>
 findings       <n> raised → <c> change the design · <a> adjust · <k> note · <r> not real
 open for you   <calls>
```
