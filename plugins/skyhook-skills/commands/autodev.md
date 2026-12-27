---
description: Autopilot — plan → implement → review → PR → converge, running the whole chain end-to-end and stopping only at real decisions
argument-hint: "[--auto] <task>"
---

# Autodev (autopilot)

Run the **entire** development chain in one invocation instead of running
`/plan-loop` → `/review-loop` → `/pr` → `/fix-pr-loop` by hand. This is a
**thin conductor** — every phase delegates to an existing command; edits to
those commands flow through here automatically.

## Prime directive
**Do not hand control back between phases.** Execute the chain to completion in
one run, pausing only where the mode or hard ceiling says to.

**"The chain ran" is not "done."** Finish only when the **final head SHA**
satisfies every item in the [Definition of done](#definition-of-done) and every
triggered row in the [Rigor escalation matrix](#rigor-escalation-matrix) — or
hand back with every unmet item named.

## Modes
- **Default (collaborative):** make progress autonomously, but **stop and ask**
  at genuine decision points — ambiguous intent, product/UX calls, architecture
  forks, scope changes, and substantive **Discuss** items. The plan is **gated**
  (user signs off before code).
- **`--auto`:** make product/direction calls yourself, **log each in
  `NOTES.md`** (Assumptions/Decisions), and skip the plan gate.

  **Hard ceiling — always stop and ask, even in `--auto`:**
  1. Prod deploys (or any deploy outside a designated, permitted non-prod test env) / DB schema or data migrations
  2. External publish or money (npm publish, emails, public-facing, billing, spend).
     Internal team approval requests (`/request-approval`) do not count.
  3. Security, auth, secrets, crypto, RBAC posture
  4. Breaking a public/library API (published package exports) or deleting/overwriting files not created in this run

## Caller directives & scaling
Phases are **defaults applied with judgment** — skip planning on a trivial fix,
or stop locally with `no PR`. Honor free-text steering in the invocation:
- `consult codex|claude|cursor` (or opt-in `consult agy|gemini` when explicitly
  requested) → pick that secondary reviewer; `no cross-review` / `self-review only` → skip it.
- `plan only` → stop after the plan gate; `skip planning` / `just build it` → start at Implement (small tasks).
- `no PR` / `local only` → forward `no PR` into `/review-loop` and suppress all remote mutations (no push, PR create/update, replies, or approval requests — even if a PR already exists on the branch); `don't converge` → skip `/fix-pr-loop`.
- `thorough` / `deep` vs `quick` → scale ceremony (`quick` skips planning, uses
  light gate forms where applicable, and shrinks summary/packet output, but does
  **not** silently waive material triggered gates — waiving a triggered gate
  requires a named directive).
- `skip scorecard` / `skip devils-advocate` / `single reviewer` / `no live-test` / `no packet` → explicit waiver; record `waived (<directive>)` (distinct from `n/a`).
- `focus on <area>` → scope it; `approval now|1h|1d` / `no approval request` → control `/request-approval`.

## Rigor escalation matrix

This table is the **single source of truth** for when extra rigor triggers, how
it scales between small and substantial work, when prior proof stays fresh, and
what counts as passing. Account for every row in the Done Audit as:
- `✓` — ran and passed **acceptance**: every material finding (design-breaking,
  Blocker/High UX, wire-contract ≤3, or blocking bug) is fixed, rejected with
  cited evidence, or explicitly deferred by the authorized decision-maker.
- `n/a (<reason>)` — trigger did not apply.
- `waived (<directive>)` — explicitly waived by the caller.
- `⏸ (<blocker>)` — blocked *only* on a named user decision or missing
  access/environment grant (never to soften a skipped gate).
- `✗ (<gap>)` — triggered and unrun, stale, or left with unresolved material
  findings (never `done` or `waiting on you`).

| Trigger (actual change shape) | Full gate | Light form (small/localized changes) | Freshness / carry-forward | Valid `n/a` bar |
|---|---|---|---|---|
| **User-visible surface** (UI, copy, CLI output, errors, diagnostics, workflows) | `/product-review` (incl. §4 comprehension & operator copy; `/visual-test` if rendered UI warrants capture) | Tiny wording fix, single error string, or minor state tweak → focused `/product-review` pass on touched copy & states | Re-check changed copy/UI after bot or audit fixes; unchanged surfaces stay valid | Pure internal refactor with zero user-visible output |
| **Permanent / externally consumed interface** (wire schema, REST/MCP/CLI contract, published package API, persisted format/enum) | `/interface-scorecard` (independent 2-model score on first ship or broad contract change) | Small additive change → delta-only or `self only` scorecard | Valid until the interface changes; then re-score only the delta | Internal types freely refactored within the repo/deploy unit |
| **New architecture, data model, cross-service contract, or irreversible design choice** | `/devils-advocate` before plan sign-off (not triggered by PR count alone) | N/A — localized changes within an existing design do not trigger | Valid until design/architecture changes | Localized change within an existing design |
| **High-blast-radius implementation** (core shared infra, multi-component rollout, risky migration/concurrency — not PR count alone) | **Multi-reviewer sign-off**: fresh-context same-family reviewer + configured cross-model reviewer (`agy` remains opt-in), both full-scope | Single-PR localized change → standard single cross-review in `/review-loop` | Covers **final head SHA** (behavioral/contract change invalidates prior sign-off; non-behavioral/comment-only deltas may carry full-scope sign-off forward with a delta check recording both SHAs). Record each reviewer, SHA/range, verdict, and any open `Discuss` | Localized blast radius (standard single cross-review suffices) |
| **Observable new/changed runtime behavior, integration/cluster path, or UI state** | **Real live / end-to-end proof** covering each distinct observable behavior class (request paths, changed branches, key failure modes) locally or in a designated non-prod test env; named fault-injection/integration test accepted for hard-to-reproduce races/outages | Small localized bug fix → one real observed run reproducing before/after behavior | Re-verify affected classes if their code changes; retain valid proof for unchanged paths | Pure compile-time/doc/refactor change (if the real surface can't be exercised locally *or* in a designated test env, mark `⏸` and ask — never `✓`) |

**Live-fixture rule (for designated non-prod test envs):** confirm both target
environment and intended mutations are permitted before mutating anything
(missing permission ⇒ `⏸` blocker). Create isolated, **run-owned** fixtures
(unique name/namespace/label), record every resource created, tear down only
recorded fixtures afterward (or list retained fixtures in Hand back), and leave
pre-existing shared resources untouched unless explicitly authorized.

## The chain

1. **Frame & size.** Restate the task and evaluate every row of the
   [Rigor escalation matrix](#rigor-escalation-matrix). If trivial, skip planning
   and run a light `/review-loop`.
2. **Plan** — run `/plan-loop` (forward `--auto` **only** if this run was
   invoked with `--auto`; otherwise `/plan-loop` stops at its sign-off gate).
   When `/devils-advocate` is triggered, run it **before** `/plan-loop`'s
   sign-off gate in assessment-only mode (fold accepted design changes into the
   plan before asking the user to approve; do not edit repo code before plan
   sign-off). Ceiling decisions stop regardless of mode.
3. **Implement.** Build per the approved/assumed plan. Follow
   [Delegating to workers](#delegating-to-workers) when delegating.
4. **Review & escalate** — run `/review-loop` (forward `--auto` **only** if
   this run was invoked with `--auto`, and forward `no PR` whenever `no PR` /
   `local only` was requested so `/review-loop` never pushes to an existing PR;
   otherwise `/review-loop` stops on **Discuss** items), plus any remaining
   triggered rows from the [Rigor escalation matrix](#rigor-escalation-matrix)
   (`/product-review`, `/interface-scorecard`, `/devils-advocate` if planning
   was skipped or the design changed during build, and live/end-to-end
   verification). Build the `/review-loop` scenario ledger for
   scenario-sensitive changes.
5. **PR** — verify with repo `/qa` (falling back to detected repo build/test
   commands if `.claude/commands/qa.md` is absent; fast tier while iterating,
   full suite once at the end with CI on the pushed head counting). Stop on
   failing checks. If green, open/update via `/pr`. **Never merge.**
6. **Converge** — run `/fix-pr-loop`: wait for automated reviewers, triage
   skeptically, fix real issues, push, repeat until settled or capped.
7. **Done audit (on the final head SHA).** Evaluate every item in the
   [Definition of done](#definition-of-done) and every row in the
   [Rigor escalation matrix](#rigor-escalation-matrix) against the **final head
   SHA**. Whenever the head changed after earlier reviews (initial commit,
   amendments, Step 6 bot fixes, or audit fixes), refresh code sign-off and any
   matrix gates invalidated under the freshness rules — never carry stale
   behavioral sign-offs forward. Fix any `✗` you can close yourself, batch into
   one push, let reviewers settle, and re-audit (cap: 2 audit rounds; after
   that, hand back `not done` with gaps named). Wait for final-head CI last.
8. **Package for review (`/review-packet`) — default ON for nontrivial PRs.**
   After the final head settles (or as a clearly labeled `BLOCKED / DECISION`
   snapshot when handing back `waiting on you` on a substantial PR), produce a
   right-sized review packet with visual evidence/aides. Default to
   self-contained local HTML (concise Markdown if small and purely textual;
   publish/host only when explicitly requested). Skip only when a concise
   hand-back fully suffices (trivial/self-evident edits) or waived via
   `no packet`, recording `review-packet: skipped (<reason>)`. When
   `/request-approval` will notify teammates, embed key visuals in the PR body
   (per `/pr`) or offer to publish, since teammates cannot open local files.
9. **Request approval.** When the audit is `done` and the PR requires human
   approval, run `/request-approval`. Never post for `waiting on you`,
   `not done`, or `blocked`.
10. **Hand back.** Summarize what was built, decisions, `--auto` assumptions
    (`NOTES.md`), reviewer verdicts (with SHA/range), scenario ledgers,
    practical risk/blast radius + proof, the done-audit rollup, open items,
    review packet path/URL, and PR link. Never call an item complete if its
    final-head proof is missing.

## Definition of done

A PR is **done** only when every item holds **on the final head SHA**. Mark each
`✓` (with evidence), `n/a` (reason), `waived (<directive>)`, `⏸` (named user
decision or missing access/env grant), or `✗` (work to finish, not just report).
With `no PR` / `local only`, items 6–8 are `n/a`.

1. **Ask fully delivered.** Every requirement and approved plan item is built,
   or its removal was approved by the user. A self-chosen deferral (including
   under `--auto`) is `⏸`, not `✓`. No stubs or unmentioned "phase 2".
2. **All triggered escalation gates passed & fresh on the final head.** Every
   row in the [Rigor escalation matrix](#rigor-escalation-matrix) is `✓`, `n/a`,
   or `waived` on the final head SHA, with standard `/review-loop` (self +
   cross-model when nontrivial) signed off and zero unresolved substantive
   `Discuss` verdicts (unresolved `Discuss` ⇒ `⏸`, not `done`).
3. **Tests and docs follow the change.** Meaningful regression/seam tests cover
   new or fixed behavior; user-visible changes update relevant docs/README/help.
4. **No leftovers in the diff.** No TODO/FIXME placeholders, debug output,
   commented-out code, or dead old paths (delete unless a named contract needs
   them — see `/simple` #8).
5. **Loose ends are honest and visible.** Deferred work, follow-ups, open
   decisions, and any "not verified / known limit" items appear in the hand-back
   with their runtime outcome when hit (wrong / stale / couldn't check). Never
   leave a known wrong answer as a documented limit; fix it or answer "unknown".
6. **CI is green on the final head.** Every **required** check passed on that
   SHA (optional slow scanners like CodeQL may remain pending after
   `/fix-pr-loop`'s cap if named explicitly; required checks always block).
7. **Zero unaddressed PR feedback.** Reviewers settled on the final head and
   every surface in `/fix-pr-loop`'s feedback inventory is closed (fixed,
   answered with evidence, or listed as an open decision for the user — never
   auto-resolving human or `Discuss` threads).
8. **PR explains the final state.** Title and body match the full diff (`/pr`),
   UI changes include safe before/after captures or explain why none were
   uploaded, zero local paths or sensitive data, clean merge into base, no
   unrelated files.

**Final sanity check:** if a cold question like *"did every triggered gate stay
fresh on the final head, were new paths really exercised live, and is the UI
copy clean after bot fixes?"* gets *"well actually no…"* or *"probably"*, it is
`✗` (`not done`) — close it or name the `⏸` blocker honestly.

**Result states:** `done` (all `✓`/`n/a`/`waived`) · `waiting on you` (no `✗`,
≥1 `⏸`) · `not done` (≥1 `✗`, each named) · `blocked` (ceiling or external
blocker).

## Delegating to workers
When delegating implementation, fixes, or exploration to a worker (subagent or
`codex exec`), you remain responsible for the result:
- **Complete work order** (`/handoff` template): goal, paths, constraints,
  non-goals, exact proof command, report shape.
- **Pair every hard rule with an exit:** *"if you can't meet this honestly, stop
  and report the numbers and why; do not work around it."*
- **Verify the code, not the report:** read the diff, check forbidden files,
  test-helper/baseline edits, and unexpected commits.
- **One work order per fresh session; one writer at a time** (confirm no worker
  is still writing to the same files before editing/committing).

## Optional tools — use when warranted
- **`/competitive-research`** — when a design, UX, or positioning choice hinges
  on how comparable products actually behave.
- **`/agent-read-test`** *(if installed)* — when an output's primary readers are
  AI agents and clarity/schema/length is genuinely in doubt.

## Cross-cutting rules
- **Triage skeptically; never auto-accept; cite evidence on every Skip.**
- **Review at altitude before details** — prefer usable UI/UX/copy over
  technically exhaustive prose while keeping an accuracy and safety floor (see
  `/triage-findings` and `/product-review` §4).
- **Assess risk/blast radius proportionally** (one line for trivial edits;
  affected surfaces, failure modes, and proof for nontrivial changes).
- **Never game a gate:** no weakening/skipping tests, loosening thresholds, lint
  suppressions, editing baselines/snapshots to hide failures, or resolving
  unaddressed PR threads. Intentional expectation changes must be stated and
  reviewed like code.
- **Never** touch unexpected edits, merge, deploy outside a permitted non-prod
  test env, push to `main`, hard-`--force`, or stage unrelated files.

## Progress output + run summary
Narrate phase transitions concisely (🔭 scope · 🧭 plan · 🤝 cross-review ·
🔎 self-review · 🔵 Codex · 🟣 Claude · ⚖️ triage · 🔧 fix · ✅ qa · 📤 PR ·
🤖 converge · 🏁 audit · 📦 packet · 🙋 approval · 📋 summary) and close **Hand
back** with a scannable ledger:
- Clickable `🔗 PR [#N](url)` line (`OPEN`/`DRAFT`, check rollup naming pending/failing checks, `MERGEABLE`/`CONFLICTS`).
- Phase counts + triage breakdowns (`N fix · M skip · K discuss`), per-reviewer SHA/range & verdict, and `✅ qa` with explicit `visual-test` + live-testing status (paths, fixtures cleaned/retained, or why skipped).
- Explicit **Escalation gates** line (`product-review`, `interface-scorecard`, `devils-advocate`, `reviewers`, `live-test` — each `✓`, `n/a (<why>)`, `waived (<directive>)`, `⏸`, or `✗`), plus `📦 review-packet` (clickable path/URL or `skipped (<reason>)`).
- `🏁 done audit` rollup, `🙋 approval` status, `result:` (`done` · `waiting on you` · `not done` · `blocked`), `--auto` assumptions, and `open for you` items.
