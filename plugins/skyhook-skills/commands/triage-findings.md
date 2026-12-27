---
description: Triage review findings skeptically against the real code and emit Fix, Skip (with cited evidence), or Discuss verdicts
---

# Triage Review Findings

Process the review findings from the conversation above. For each issue:

## Step 1: List All Issues
Extract all issues mentioned (critical, important, suggestions) into a numbered list.

## Step 2: Triage Each Issue

For each issue, work through this checklist:

### Understanding
- What exactly is the issue claiming?
- Read the actual code at the referenced location
- Do I fully understand the problem being described?

### Validity Check
- Is this a real issue or a false positive?
- Does the reviewer's understanding of the code match reality?
- Are there mitigating factors the reviewer missed (e.g., caller guarantees, existing validation elsewhere)?

### Severity Assessment
- Is this a practical concern or purely theoretical?
- What's the actual likelihood of this causing problems?
- Has this pattern worked fine elsewhere in the codebase?
- **Default to Skip** for: defensive programming against things that can't happen today, guards redundant with framework behavior (e.g., chi routing already enforces HTTP method), "sync.Once on a function nothing calls twice", missing tests for trivial/obvious code, theoretical future concerns
- **Do fix** small issues that are genuinely correct improvements — the bar is "is this actually right and clearly better?", not "is this important enough?" A 1-line fix that removes real confusion or a misleading log message is worth shipping. Size doesn't matter; correctness does.

### Fix Evaluation
- If valid, what's the right fix?
- Is the suggested fix appropriate, or is there a better approach?
- Does fixing this introduce other issues or unnecessary complexity?
- **Weigh narrowing alongside guarding.** For a correctness finding in a rare case, one option is to stop claiming an answer there — report it as unsupported or unknown, or drop the special handling — instead of adding code to get it right. Prefer it only when the case is rare, nothing user-visible depends on the precise answer, and it removes code. Never use it when the case is common or the answer is what users came for. Present both options with their code and behavior cost.
- **Protect primary UI copy from edge-case bloat — while keeping an accuracy and safety floor.** Never resolve a rare-edge-case reviewer finding by appending a caveat paragraph onto primary UI copy (banners, modal warnings, issue rows, short control/table-header tooltips). **Never** keep factually wrong copy or drop decision-critical conditions, exact domain IDs needed to act, or irreversible/data-loss warnings. When a secondary caveat or methodology note is genuinely needed, prefer: making the UI state honest via a badge/glyph/narrowed label, moving secondary detail into a collapsed disclosure or **info popover** (or an agent/API-only field), rewriting concisely so it stays true, or marking **Skip** / **Discuss** if stuffing the caveat inline hurts everyday usability more than it helps.

## Step 3: Produce Triage Summary

Output a table with columns:
| # | Issue | Verdict | Reasoning | Action |

Verdicts:
- **Fix**: Valid issue, will fix
- **Skip**: False positive or not worth fixing
- **Discuss**: Need more context or user input

## Step 4: Confirm Before Proceeding

After the triage summary, ask: "Ready to fix the confirmed issues?"

Only proceed with fixes after user confirmation.

*(When invoked inside a parent workflow — `/plan-loop`, `/review-loop`, `/fix-pr-loop`, or `/autodev` — return the triage dispositions to the parent workflow, which owns whether to apply fixes or stop; never edit files in `review only` / `don't fix` / plan-critique mode, and stop on **Discuss** items in collaborative mode.)*
