---
description: Score every type, field, JSON key, enum value, exported function, and parameter of an interface on need, name, and doc — independently by two models — before it becomes permanent
argument-hint: "[scope|files|PR] [self only|codex only|claude only]"
---

# Interface Scorecard — every field justifies itself

A line-level review asks "is this code correct?" This asks, of every element of an interface, three questions ordinary reviews rarely check systematically:

- **Need:** should it exist at all?
- **Name:** is the name accurate, unambiguous, and consistent with siblings?
- **Doc:** does its doc comment match what the code actually does?

Two models score independently, then you triage.

**Run it:**
- before a wire shape, REST/MCP contract, public package API, or set of codes/enums **first ships** (after release it is permanent);
- after changing an existing contract (sibling docs and tool descriptions go stale silently);
- when asked to review "the interface", "the schema", or "the names".

**Skip it** for purely internal code with no consumers outside the package.

**Steering:** honor directives such as a narrower scope, `self only`, `codex only`, `claude only`, or a named second model.

## 1. Inventory

List every element in scope: types, fields **and their JSON keys**, enum values, exported functions/methods, parameters, results, and user/agent-facing descriptions stating the shape (tool schemas, API docs). Include anything new or changed in the diff, plus unchanged elements whose meaning changed. Write the inventory to a persistent work directory (not an ephemeral scratchpad).

**Scope to the whole stack.** Name every related PR or branch that consumes the interface so neither scorer falsely flags a sibling consumer's field as unused.

## 2. Score independently (two model families)

Resolve the secondary model the same way `/cross-review` does (configured Codex `gpt-6.3-astra`, Claude `opus`, Cursor `gpt-5.6-high`, or opt-in `agy` `gemini-4-neon-high`). Launch it **in the background** first so its scores are not anchored on yours and both models score concurrently:

```bash
# Codex as second model (always redirect stdin so codex exec does not hang;
# omit --add-dir so the repo path named in brief.md stays read-only)
cd <workdir> && codex exec --skip-git-repo-check -m gpt-6.3-astra -c model_reasoning_effort=high \
  -C <workdir> -s workspace-write -o codex-scores.md - < brief.md > log 2>&1; echo "exit=$?" > result

# Claude as second model (run unsandboxed on macOS for Keychain auth;
# brief instructs stdout only, no file writes)
cd <workdir> && claude -p "$(cat brief.md)" --model opus --permission-mode default \
  --allowedTools Read Grep Glob Bash --no-session-persistence --output-format text > claude-scores.md 2> log

# Cursor as second model (when configured instead of Codex/Claude)
cd <workdir> && cursor-agent -p "$(cat brief.md)" --output-format text --model gpt-5.6-high --force > cursor-scores.md 2> log
```

If no secondary model is installed or authenticated, either run a clean-context self pass (marking it `self only` — valid for small additive changes) or mark the gate `⏸` in `/autodev` naming the missing reviewer access.

The brief includes: goal and permanence stakes, read-only repo path and diff base, prose contracts/docs to check, the inventory, related branches, and the rubric.

**Rubric (1–5 on each axis):**
- **need:** who reads it, and what breaks without it? Is it derivable from other fields? Is it reserved for an actual consumer across the stack?
- **name:** does it mislead (e.g. `"Server"` for an identity token, `"cluster"` for `"cluster-scoped"`)? Consistent casing and spelling with siblings? Any collision with an existing concept?
- **doc:** does the doc match the code (read both)? Still true after the latest change? Clear to a non-expert? For optional fields/axes: **what does absence mean, and do all producers agree?**

**Brief rules:**
- Explain only scores ≤3, each with a concrete scenario or `file:line` and a concrete alternative.
- **Don't invent problems:** high scores with "fine" and "everything looks good" are valid reports.
- Output: one table per group (`item | need | name | doc | note`), cross-cutting notes, top changes before release (at most 6), and what to leave alone.

Write your own scores to `<your-model>-scores.md` in the same directory **before** reading the other model's scores.

## 3. Triage

Merge both reports. For every item scored ≤3 by either model:
- **Verify in code.** Check "unused" across related branches, verify doc mismatches against implementation lines, and verify whether "missing checks" guard real producer states.
- Verdict: **Fix** (rename, doc correction, field removed), **Skip** (with cited evidence), or **Later** (belongs to another named PR).
- **Grep for sibling staleness** before fixing: a contract change leaves the same stale wording in tool descriptions, docs, test comments, and sibling types.

Wire-breaking changes (renaming/removing a JSON key or enum value) are design calls: present them to the user rather than applying silently (unless inside an unshipped PR where the user authorized iteration). Internal renames and doc fixes can go straight to `/fix-findings`.

## 4. Report

Lead with a one-sentence verdict on what (if anything) should change before release. Then:
1. Table of items either model scored ≤3: item, both scores, issue, verdict.
2. Rejected findings with cited evidence (naming which model raised each).
3. What both called sound (one line).
4. Paths to both full scorecards.

Close with:

```
🧾 interface-scorecard · <subject>
 inventory     <n> elements · <groups>
 scored        <model-1> + <model-2>, independently
 ≤3 scores     <n> → <f> fix · <s> skip · <l> later
 wire changes  <none | list, for the user>
 reports       <absolute paths>
```
