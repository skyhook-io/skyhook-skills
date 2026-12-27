---
description: Autopilot — plan → implement → review → PR → converge, running the whole chain end-to-end and stopping only at real decisions
argument-hint: "[--auto] <task>"
---

# Autodev (autopilot)

Run the **entire** development chain in one invocation instead of you running
`/plan-loop` → `/review-loop` → `/pr` → `/fix-pr-loop` by hand and waiting
between each. This is a **thin conductor** — every phase is an existing command;
your edits to those commands flow through here automatically.

## Prime directive
**Do not hand control back between phases.** Execute the chain to completion in
one run. The whole point is one command, not six. Pause **only** where the mode
below says to — otherwise keep going.

**"The chain ran" is not "done."** A run finishes when the PR meets the
[Definition of done](#definition-of-done) — including every triggered gate in
the [Rigor escalation matrix](#rigor-escalation-matrix) — on its **final head**,
or when you hand back with every unmet item named. If the user's obvious next
question ("did we live-test every new scenario?", "did all reviewers sign off on
the final head?", "did we run interface-scorecard / devils-advocate /
product-review?") would get a "well actually no…", you stopped early.

## Modes
- **Default (collaborative):** make progress autonomously, but **stop and ask**
  at genuine decision points — ambiguous intent, product/UX calls, architecture
  forks, scope changes, and anything triage marks **Discuss**. The plan is
  **gated** (you sign off before code).
- **`--auto`:** make those product/direction calls yourself, **log each in
  `NOTES.md`** (Assumptions/Decisions), and keep going. You review once, at the
  end. The plan gate is **skipped** (assumptions logged instead).

  **Hard ceiling — always stop and ask, even in `--auto`:**
  1. Prod deploys (or any deploy outside a designated, permitted non-prod test env) / DB schema or data migrations
  2. External publish or money (npm publish, emails, public-facing, billing, spend).
     An approval request in the team's own approvals channel (`/request-approval`)
     is internal and does not count.
  3. Security, auth, secrets, crypto, RBAC posture
  4. Breaking a public/library API (your published package exports, e.g. `@your-scope/*`) or deleting/
     overwriting files not created in this run

## Caller directives & per-step judgment
Phases are **defaults applied with judgment** — skip planning on a trivial fix,
or stop locally with `no PR`. Judgment scales *phases*, not triggered
[escalation gates](#rigor-escalation-matrix): once a gate's trigger matches the
actual change, run it unless the caller explicitly waives it below.

**Honor free-text steering in the invocation as an override** — caller intent wins:
- `consult codex` / `consult cursor` / `cross-review` (or `consult agy` /
  `consult gemini`, only when explicitly requested) → force the cross-model pass
  (and pick that reviewer); `no cross-review` / `self-review only` → skip it.
- `plan only` → stop after the plan gate; `skip planning` / `just build it` → go
  straight to implement (small tasks).
- `no PR` / `local only` → stop before opening a PR; `don't converge` → skip the
  reactive bot loop.
- `thorough` / `deep` vs `quick` → scale ceremony (`quick` may waive escalation
  gates — mark them `n/a (waived: quick)`); `focus on <area>` → scope it.
- `skip scorecard` / `skip devils-advocate` / `single reviewer` → waive a
  specific escalation gate (`n/a (waived: <directive>)`).
- `approval now` / `approval 1h` / `approval 1d` → the urgency for
  `/request-approval`; `no approval request` → don't post one.

Generalize — read the directive and adjust which phases run and how.

## Rigor escalation matrix (triggers, not optional extras)
Don't burden trivial changes with ceremony — and **don't skip high-leverage
gates on substantial changes**. Evaluate every row against the actual change
and account for each in the Done Audit: `✓` (ran + verdict), `n/a` (trigger did
not apply, or `n/a (waived: <directive>)`), `⏸` (blocked *only* on a named user
decision or missing environment/access grant), or `✗` (triggered and not run —
never `done` or `waiting on you`):

| Trigger (actual change shape) | Required gate | Re-run / staleness rule | Valid `n/a` bar |
|---|---|---|---|
| **User-visible surface** (UI, copy, CLI output, errors, diagnostics, workflows) | `/product-review` (incl. §4 comprehension & operator copy) | Re-check changed surfaces/copy *after* `/fix-pr-loop` bot fixes | Pure internal refactor with zero user-visible output |
| **Permanent interface** (new or changed wire schema, REST/tool contract, public package API, or enum/code set) | `/interface-scorecard` (independent 2-model score when first shipping or broadly changed; small additive changes may use delta-only or `self only`) | Valid until the interface changes; then re-score only the delta | Internal types with no consumers outside the package |
| **Large, architectural, or multi-PR design** | `/devils-advocate` (adversarial slice review at design or pre-merge architecture stage) | Valid until the design/architecture changes | Localized change within an existing design |
| **High-blast-radius or multi-PR implementation** | **Multi-reviewer sign-off**: a fresh-context same-family reviewer (clean subagent/session of your own family) + the configured cross-model reviewer (`agy` remains opt-in when driving from Claude/Codex), both full-scope | Always covers the **final head SHA**; sign-off = zero untriaged findings and zero open Fix verdicts | Single-PR change with localized blast radius (standard single cross-review suffices) |
| **Observable new/changed runtime behavior, integration/cluster path, or UI state** | **Real live / end-to-end proof** covering *every* new or changed scenario — exercise locally or in a designated non-prod test env (named by user or repo docs), creating missing fixtures there and tearing them down afterward (or listing retained fixtures) | Re-verify affected scenarios if their code changes; retain valid proof for unchanged paths | Pure compile-time/doc/refactor change (if the real surface can't be exercised locally *or* in a designated test env, mark DoD #4 `⏸` and ask — never `✓`) |

## The chain

1. **Frame & size.** Restate the task and check which rows of the
   [Rigor escalation matrix](#rigor-escalation-matrix) apply. If **trivial**,
   skip planning and run a light `/review-loop`.
2. **Plan** — run `/plan-loop` (pass `--auto` through). Default: gates for
   sign-off; `--auto`: logs assumptions and proceeds. Ceiling decisions stop
   regardless. For large/architectural designs, run `/devils-advocate` here
   before locking in the implementation.
3. **Implement.** Build per the approved/assumed plan. Follow
   [Delegating to workers](#delegating-to-workers) when delegating.
4. **Review & escalate** — run `/review-loop` (pass `--auto`): self +
   cross-model review → skeptic-triage → fix, looping until clean.
   - For scenario-sensitive changes (copy, diagnostics/remediation, detector
     precision, error classification, permissions/security, UI states), build
     the `/review-loop` scenario ledger.
   - Run every triggered gate from the
     [Rigor escalation matrix](#rigor-escalation-matrix): `/product-review`
     (plus `/visual-test` when rendered UI warrants capture),
     `/interface-scorecard`, `/devils-advocate`, and live end-to-end testing
     with fixtures covering every new scenario.
5. **PR** — verify with repo `/qa` (fast tier while iterating; full suite once
   at the end, letting CI on the pushed head be that run). Stop on failing
   checks. If green, open/update via `/pr`. **Never merge.**
6. **Converge** — run `/fix-pr-loop`: wait for automated reviewers, triage
   skeptically, fix real issues, push, repeat until settled or capped.
7. **Consider a review packet.** Run `/review-packet` when a diff alone won't
   let a human judge the change well (large/multi-PR work, rendered UI with
   screenshots, live output, or open product calls); skip otherwise and say so.
8. **Done audit (on the final head SHA).** Check every item of the
   [Definition of done](#definition-of-done) and every row of the
   [Rigor escalation matrix](#rigor-escalation-matrix) against the **final head**.
   If Step 6 bot fixes pushed new commits, run full-scope final-head code review
   (and re-check any escalation gates invalidated under the matrix staleness
   rules — **don't carry stale pre-fix sign-offs forward**). Fix any gap you can
   close yourself, batch into one push, let reviewers settle, and re-audit (cap:
   2 audit rounds; after that, hand back as `not done` with the gaps named).
   Waiting for CI on the final head is the last step.
9. **Request approval.** When the audit is `done` and the PR requires human
   approval, run `/request-approval`. Never post for `waiting on you`,
   `not done`, or `blocked`.
10. **Hand back.** Summarize: what was built, decisions made, **assumptions taken
   (`--auto`, from `NOTES.md`)**, reviewer verdicts (Fix/Skip with evidence),
   scenario ledgers for scenario-sensitive work, practical risk/blast radius plus
   mitigation/test proof for nontrivial changes, the done-audit result, anything
   still **open**, and the PR link. Do not call an item complete if the final
   head has not been reviewed and verified at the level implied by the task; say
   exactly which proof is missing and keep moving to other independent items when
   appropriate.

## Definition of done
A PR is **done** only when every item holds **on the final head SHA** — not on
an earlier commit that later fixes changed. Mark each item `✓` with its evidence,
`n/a` with a reason, `⏸` when it waits only on a named user decision or missing
access/environment grant, or `✗`.
Any `✗` you can fix is work, not a report.
Scale it to the task: for a trivial change most items are a one-line `✓` or
`n/a`. With `no PR` / `local only`, items 7–9 are `n/a` and item 8's inventory
is skipped; say so.

1. **The ask is fully delivered.** Re-read the original request and the plan.
   `✓` means every requirement and plan item is built, or its removal was
   approved by the user (at the plan gate or later). A deferral you chose
   yourself — including one logged as an `--auto` assumption — is not `✓`: mark
   it `⏸` and name the deferral for the user to approve or reject. No stubs or
   unmentioned "phase 2".
2. **The final code was reviewed and signed off.** `/review-loop` (self +
   cross-model when nontrivial) covered the full scope on the **final head**
   after all bot/audit fixes. When triggered by the escalation matrix,
   `/devils-advocate` (valid while design holds), `/interface-scorecard` (valid
   while interface holds; re-score deltas), and multi-reviewer sign-off (fresh
   context same-family + configured cross-model on the final head, zero
   untriaged findings or open Fix verdicts) are complete.
3. **User-visible work passes `/product-review`** (including §4 comprehension
   and operator copy) on its final surfaces — re-checked on changed copy/UI
   *after* `/fix-pr-loop` bot fixes so fix rounds don't leave walls of text,
   reviewer footnotes, internal jargon, or raw internal codes behind.
   Scenario-sensitive work has its scenario ledger complete. A code review or
   devil's-advocate slice does **not** substitute for `/product-review`.
4. **It works when used — live-tested across every new scenario.** Exercise the
   real surface a user/operator touches (UI, CLI, API, designated non-prod
   test cluster/env) across **every** new or changed path, probing for fake
   success: vary input, refresh/re-run to confirm persistence, confirm actions
   do real work rather than showing a success message, and test non-default
   states (empty, error, narrowed scope, cancel mid-flight, shared link, second
   user where applicable). **If live fixtures don't exist yet in a designated
   non-prod test environment named by the user or repo docs, create them**
   (deploying a branch build only to that test env if the repo/user permits —
   prod deploys remain behind the hard ceiling), then tear them down or list
   any retained fixtures in the hand-back. Record what you ran and observed. If
   the real surface cannot be exercised locally *or* in a designated test env,
   mark this item `⏸` (asking for access/direction); if you simply skipped live
   testing, mark `✗` — **never `✓`**.
5. **Tests and docs follow the change.** Bug fixes have a regression test where
   one fits; new behavior is covered at a meaningful seam; user-visible changes
   update the relevant docs, README, config reference, or help text.
6. **No leftovers in the diff.** No TODO/FIXME placeholders, debug output,
   commented-out code, or dead old paths added by this PR. Old paths are deleted
   unless a named contract needs them (see `/simple` #8).
7. **CI is green on the final head.** Every required check passed on that SHA.
   A slow scanner still pending (per `/fix-pr-loop`'s cap) is named, not hidden.
   This is checked at the end: don't stall earlier work waiting for CI.
8. **Zero unaddressed PR feedback.** After the final push, reviewers have
   settled on the final head and every item from every source in `/fix-pr-loop`'s
   feedback inventory — review threads, review bodies, PR conversation comments
   (including ones bots edit in place), check-run output, human comments — is
   closed: fixed, answered with a reason, or listed as a decision for the user.
   An unresolved bot thread that still looks open is not done.
9. **The PR explains the final state.** Title and body match the full diff (per
   `/pr`); UI changes show the result — a few before/after images or a short
   video, uploaded per `/pr`'s "Screenshots and video" — or say why no capture
   was safe to upload. The PR contains no local paths and nothing sensitive;
   local paths belong in your hand-back summary, and the full evidence set in a
   review packet. The branch merges cleanly into its base and contains no
   unrelated files.
10. **Loose ends are visible.** Deferred work, follow-ups, and open decisions
    appear in the hand-back, not only in commit messages or `NOTES.md`. Each
    "not verified / known limit / deferred" entry states its outcome when hit:
    wrong, stale, or "couldn't check". Wrong means fix it or make it answer
    "unknown"; testable cheaply now means test it; only stale or "couldn't
    check" may stay as a limit. Disclosing a wrong answer doesn't make it
    acceptable.

**Honest-answer test.** Before declaring `done`, answer the questions the user
would ask next, with concrete evidence on the final head:
- *Did every triggered escalation gate (`/product-review`, `/interface-scorecard`,
  `/devils-advocate`, multi-reviewer sign-off) run and stay fresh for the final
  head?*
- *Was every new observable scenario actually live-tested (creating & cleaning
  up test-env fixtures if needed), or did we lean on unit tests?*
- *Did bot-fix rounds leave the UI copy clean and usable per `/product-review` §4?*
- *Are CI green, PR threads closed, and every part of the ask delivered?*

Any "probably", "mostly", or unwaived skipped gate is `✗` (`not done` — go close
it). Use `⏸` (`waiting on you`) **only** when a named user decision or missing
access/environment grant blocks progress — never to soften a skipped gate.

**Result states** (for the run summary's result line):
- `done` — every item `✓` or `n/a`.
- `waiting on you` — no `✗`, and at least one `⏸` naming the decision needed.
- `not done` — one or more `✗`, each named with what is missing.
- `blocked` — a ceiling item or external blocker stopped the run.

## Delegating to workers
When you hand implementation, fixes, or read-heavy exploration to a worker (a
subagent or `codex exec`), you stay responsible for the result:

- **Write a complete work order.** The worker starts with no context. Give it
  the goal, repo and key paths, constraints, non-goals, the exact proof command,
  and the report shape. `/handoff` has a template.
- **Pair every hard rule with an exit.** A worker boxed in by a rule it can't
  meet will satisfy its letter — weakening a test, editing a baseline, renaming
  identifiers to shrink a bundle — and still report green. For each hard rule,
  add: "if you can't meet this honestly, stop and report the numbers and why; do
  not work around it." Treat that stop report as a successful run.
- **Verify the code, not the report.** Worker summaries are accurate but
  incomplete. Read the diff; check files it was told not to touch, test-helper
  and baseline edits, and commits you didn't ask for.
- **One work order per fresh session.** Don't feed a new task to a long-lived
  worker session; resume only to continue the same order.
- **One writer at a time.** Before editing or committing, confirm no worker is
  still running against the same files (`pgrep -fl "codex exec"`, running
  subagents). A worker that keeps looping can overwrite your fixes.

## Optional tools — use when warranted
Beyond the escalation matrix, reach for these when they would materially change
a decision:

- **`/competitive-research`** — when a design, UX, or positioning choice depends
  on how comparable products actually behave (primary source/docs/UX evidence).
  Skip for well-understood or internal-pattern work.
- **`/agent-read-test`** *(if installed)* — when an output's primary readers are
  AI agents and its clarity, schema spelling, or length is genuinely in doubt
  (measure instead of arguing).

## Cross-cutting rules (summary — details live in each sub-command)
- **Triage every reviewer skeptically; never auto-accept; cite evidence on Skips.**
- **Review at altitude before details** — raise wrong-thing / wrong-design / UX
  problems first, and **prefer usable UI/UX/copy over technically exhaustive
  prose** (with an accuracy and safety floor).
- **Assess risk / blast radius proportionally** (one line for trivial edits;
  affected surfaces, failure modes, and proof for nontrivial changes).
- **Every loop caps and reports; never pass a gate by gaming it:** no weakening
  or skipping tests, no loosening thresholds, no lint suppressions, no editing
  snapshots, baselines, or golden files to hide a failure, and no resolving a
  PR thread you didn't address. Updating an expectation because behavior
  intentionally changed is fine: state it in the PR and review that diff like
  code. If a gate can't be met honestly, stop and report it.
- **Never** touch someone else's unexpected edits, merge, deploy to prod (only
  designated non-prod test envs when permitted for live verification), push to
  `main`, hard-`--force`, or stage unrelated files.

## Progress output + run summary
Narrate phase transitions concisely (🔭 scope · 🧭 plan · 🤝 cross-review ·
🔎 self-review · 🔵 Codex · 🟣 Claude · ⚖️ triage · 🔧 fix · ✅ qa · 📤 PR ·
🤖 converge · 🏁 audit · 🙋 approval · 📋 summary) and close **Hand back** with
a scannable ledger containing:
- Clickable `🔗 PR [#N](url)` line (`OPEN`/`DRAFT`, check rollup with pending/failing names, `MERGEABLE`/`CONFLICTS`).
- Phase counts + triage breakdowns (`N fix · M skip · K discuss`), final reviewed head SHA, and `✅ qa` with explicit `visual-test` and live-testing status (absolute path if captured, fixtures cleaned up or retained, or explicit reason if skipped).
- Explicit **Escalation gates** line (`product-review`, `interface-scorecard`, `devils-advocate`, `reviewers`, `live-test` — each `✓`, `n/a (<why or waived>)`, `⏸`, or `✗`).
- `🏁 done audit` rollup, `🙋 approval` status, `result:` (`done` · `waiting on you` · `not done` · `blocked`), `--auto` assumptions, and `open for you` items.
