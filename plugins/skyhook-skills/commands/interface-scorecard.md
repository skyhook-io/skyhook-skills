---
description: Score every type, field, JSON key, enum value, exported function, and parameter of an interface on need, name, and doc — independently by two models — before it becomes permanent
argument-hint: "[scope|files|PR] [self only|codex only|claude only]"
---

# Interface Scorecard — every field justifies itself

A line-level review asks "is this code correct?" This asks, of every element of
an interface, three questions ordinary reviews rarely check systematically:

- **Need:** should it exist at all?
- **Name:** is the name accurate, unambiguous, and consistent with siblings?
- **Doc:** does its doc comment match what the code actually does?

Two models score independently, then you triage. **Default mode is assessment
and recommendations — do not modify code unless the caller authorized
implementation** (e.g. inside `/autodev` or after explicit user go-ahead).

**Run it:**
- before a wire shape, REST/MCP/CLI contract, published package API, or persisted
  format/enum **first ships** (after release it is permanent);
- after changing an existing externally consumed contract (sibling docs and tool
  descriptions go stale silently);
- when asked to review "the interface", "the schema", or "the names".

**Skip it** for internal types freely refactored within the repo or deploy unit
(no consumers outside the repo/deploy boundary).

**Steering:** honor directives such as a narrower scope, `self only`, `codex only`,
`claude only`, or a named second model.

## 1. Inventory

List every element in scope: types, fields **and their JSON keys**, enum values,
exported functions/methods, parameters, results, and user/agent-facing
descriptions stating the shape (tool schemas, API docs). Include anything new or
changed in the diff, plus unchanged elements whose meaning changed. Write the
inventory and immutable `brief.md` to `<workdir>/input/` (a persistent work
directory outside the repo, not an ephemeral scratchpad).

**Scope to the whole stack.** Name every related PR or branch that consumes the
interface so neither scorer falsely flags a sibling consumer's field as unused.

## 2. Score independently (two model families)

Resolve the secondary reviewer and model pin from `/cross-review` (Codex,
Claude, Cursor, or opt-in `agy`). Keep scorer outputs in **separate directories**
(`<workdir>/self/` vs `<workdir>/other/`) so neither model can read or overwrite
the other's scores. Launch the second model **in the background first** with a
bounded wait (10 min), read-only enforcement, parent-captured output, and
exit-code capture on **every** recipe:

```bash
# Codex as second model (read-only sandbox; -o captures final message; always redirect stdin)
codex exec --skip-git-repo-check -m "<codex-model>" --effort high -s read-only \
  -C <repo> -o <workdir>/other/codex-scores.md - < <workdir>/input/brief.md \
  > <workdir>/other/log 2>&1; echo "exit=$?" > <workdir>/other/result

# Claude as second model (unsandboxed on macOS for Keychain auth; --restricted --strict-mcp-config + Read/Grep/Glob only, zero Bash/MCP; include diff/inventory in <workdir>/input/ and expose via --add-dir)
cd <repo> && claude -p "Read <workdir>/input/brief.md and follow it." --model "<claude-model>" \
  --restricted --strict-mcp-config --permission-mode dontAsk \
  --tools "Read,Grep,Glob" --allowedTools "Read" "Grep" "Glob" \
  --add-dir <workdir>/input --no-session-persistence --output-format text \
  > <workdir>/other/claude-scores.md 2> <workdir>/other/log; echo "exit=$?" > <workdir>/other/result

# Cursor as second model (read-only ask mode; never pass --force)
cd <repo> && cursor-agent -p "$(cat <workdir>/input/brief.md)" --mode ask --sandbox enabled \
  --output-format text --model "<cursor-model>" > <workdir>/other/cursor-scores.md 2> <workdir>/other/log; echo "exit=$?" > <workdir>/other/result

# Antigravity CLI as second model (opt-in only; run against a detached temporary worktree — agy --sandbox mounts workspace rw)
cd <detached-worktree> && agy -p "$(cat <workdir>/input/brief.md)" --model "<agy-model>" --sandbox \
  --settings '{"toolPermission":"proceed-in-sandbox","enableTerminalSandbox":true}' \
  --disable-slash-commands --output-format text --print-timeout 10m > <workdir>/other/agy-scores.md 2> <workdir>/other/log; echo "exit=$?" > <workdir>/other/result
```

If no secondary model is installed or authenticated, either run a clean-context
self pass (marking it `self only` — valid for small additive changes) or mark
the gate `⏸` in `/autodev` naming the missing reviewer access.

The brief includes: goal and permanence stakes, read-only repo path and diff
base, prose contracts/docs to check, the inventory, related branches, the rubric,
and an explicit instruction: **write no files — your final response IS the
complete scorecard**.

**Rubric (1–5 on each axis):**
- **need:** who reads it, and what breaks without it? Is it derivable from other
  fields? Is it reserved for an actual consumer across the stack?
- **name:** does it mislead (e.g. `"Server"` for an identity token, `"cluster"`
  for `"cluster-scoped"`)? Consistent casing and spelling with siblings? Any
  collision with an existing concept?
- **doc:** does the doc match the code (read both)? Still true after the latest
  change? Clear to a non-expert? For optional fields/axes: **what does absence
  mean, and do all producers agree?**

**Brief rules:**
- Explain only scores ≤3, each with a concrete scenario or `file:line` and a concrete alternative.
- **Don't invent problems:** high scores with "fine" and "everything looks good" are valid reports.
- Output: one table per group (`item | need | name | doc | note`), cross-cutting
  notes, top changes before release (at most 6), and what to leave alone.

Write your own scores to `<workdir>/self/<your-model>-scores.md` **before**
reading `<workdir>/other/`.

## 3. Validate coverage & triage

Before merging, check `<workdir>/other/result` (`exit=0`) and verify every
inventory item appears in both scorecards (reconcile missing or duplicate rows
explicitly; report any failed run or partial inventory coverage as a gap — never
silently count an incomplete scorecard as complete).

Merge both reports. For every item scored ≤3 by either model:
- **Verify in code.** Check "unused" across related branches, verify doc
  mismatches against implementation lines, and verify whether "missing checks"
  guard real producer states.
- Verdict: **Fix** (rename, doc correction, field removed), **Skip** (with cited
  evidence), or **Later** (belongs to another named PR — never use `Later` to
  hide a permanent breaking issue on an already-shipping contract).
- **Grep for sibling staleness** before fixing: a contract change leaves the
  same stale wording in tool descriptions, docs, test comments, and sibling types.

Wire-breaking changes (renaming/removing a JSON key or enum value) are design
calls: present them to the user rather than applying silently (unless inside an
unshipped PR where the user authorized iteration). Apply internal renames and
doc fixes via `/fix-findings` **only when implementation is authorized**;
standalone runs report recommendations and wait for approval.

## 4. Report

Lead with a one-sentence verdict on what (if anything) should change before
release (plus any coverage gap). Then:
1. Table of items either model scored ≤3: item, both scores, issue, verdict.
2. Rejected findings with cited evidence (naming which model raised each).
3. What both called sound (one line).
4. Paths to both full scorecards.

Close with:

```
🧾 interface-scorecard · <subject>
 inventory     <n> elements · <groups> (coverage: <m>/<n> both models)
 scored        <model-1> + <model-2>, independently
 ≤3 scores     <n> → <f> fix · <s> skip · <l> later
 wire changes  <none | list, for the user>
 reports       <absolute paths>
```
