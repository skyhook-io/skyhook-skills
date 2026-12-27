---
description: Proactively review the current code (self + cross-model), triage skeptically, fix, update the PR — loop until clean
argument-hint: "[--deep] [--auto] [--base <ref>]  (default: branch vs main, collaborative)"
---

# Review Loop (proactive)

Proactively review, triage, fix, and update the PR — looping until clean.
Composes `/review`, `/simple`, `/product-review`, `/cross-review`,
`/triage-findings`, `/fix-findings`, and `/pr` rather than rebuilding them.

## Modes, Steering & Mode Contract
- **Default (collaborative):** stop and ask on **Discuss** items (product/UX calls, ambiguous intent, architecture forks).
- **`--auto`:** decide within reason and log in `NOTES.md`; hard-stop only for the autonomy ceiling (prod deploys or any deploy outside a designated permitted test env · data migrations · external publish/money · security/auth/secrets · breaking public API or deleting files you didn't create).
- **Honor caller overrides:** `consult codex|claude|cursor|agy`, `self-review only`, `no PR`, `review only`, `thorough`/`deep` vs `quick`, `focus on <area>`, and scope flags (`whole pr` default · `--uncommitted` · `--base <ref>` · `--commit <sha>` · `check the fix`).
- **Mode contract (inherited by every nested command):**
  - `review only` suppresses **all** mutations — no `/review` quick fixes, no edits, no commits, pushes, PR replies, approvals, or mutating `git fetch` operations — and finishes after **one** complete assessment round (`result: reviewed — findings outstanding` or `clean`).
  - `no PR` permits authorized local edits but suppresses all remote mutations (no push, PR create/update, replies, or approval requests).

## Contextual Follow-Up vs Whole-PR Convergence
A focused fix check can finish as **follow-up checked** (stating last reviewed SHA, fix delta, retained vs invalidated evidence). Declaring the whole PR **converged** requires a fresh **full-scope** review on the final head (or a documented non-behavioral delta check carrying forward prior full-scope sign-off with both SHAs named) plus end-to-end verification (with required CI and PR feedback closure for **settled**).

## Loop (each round)

1. **Resolve & announce scope** (`🔭 SCOPE · PR #N · X commits · +A/−B`). Default is the **whole branch** (`git diff main...HEAD` + uncommitted), never silently narrowed to the last edit. Derive expected scenario coverage from the request, changed code paths, and tests before reviewing.
   - **Sets of stacked/related PRs:** after per-PR rounds, run one round on the **combined** diff against `main` checking cross-PR interactions (shared state, changed calls, shared flags/capabilities).
2. **Review at two altitudes — intent before details:**
   - **Altitude (design, UX, risk):** is this the right thing and right design? For UI/product changes, run `/product-review` (including §4 comprehension & operator copy). For nontrivial changes, note practical risk/blast radius (affected surface, failure mode, test/live proof, residual risk).
   - **Operating contexts:** check single local user vs shared multi-user server (process-wide state, per-user RBAC/side channels), mixed client/server versions, 10× scale, cancellation/retries, and refresh/shared-URL persistence. Give backend and frontend their own line-level reviewer on full-stack changes.
   - **Line-level + dead weight:** run `/review` (passing the resolved base/scope — never hardcoded `main..HEAD`; `--deep` ⇒ `pr-review-toolkit` if installed; skip quick fixes in `review only` mode) and `/simple` (skip mutating `git fetch` in `review only` mode; never ping-pong with prior reviewers).
   - **Cross-model pass (nontrivial only):** run `/cross-review` (prefer adversarial/design challenge, not just bug hunting). Skip on trivial diffs.
   - **Scenario ledger (scenario-sensitive work):** for user-facing copy, diagnostics/remediation, detector precision, error classification, permissions/security, or UI states, build a table with: scenario, expected final behavior/copy, evidence source, self-review verdict, cross-review status (`verdict` or `skipped: <reason>`), tests/live proof, and open decision. Keep copy usable while preserving the accuracy/safety floor (per `/triage-findings` & `/product-review` §4).
3. **Triage skeptically** (`/triage-findings`): verify every `file:line` against real code, never auto-accept, cite evidence on every Skip, protect primary UI copy from edge-case bloat (with the accuracy/safety floor), surface tension on reviewer-requested `/simple` items.
4. **Fix** confirmed `Fix` items (`/fix-findings`) — **skip in `review only` mode**.
5. **Update PR** if one exists (`/pr`: relevant files only, `--force-with-lease`, re-derive body from full diff) — **skip in `review only` or `no PR` mode**; if no PR exists yet, leave commits local.
6. **Repeat whole-scope** (skip repetition in `review only` mode — stop after one full assessment round) until a clean full-scope converging round yields no new valid `Fix` verdicts (or only a verified non-behavioral delta) and all required artifacts (scenario ledger, risk note) are complete.

## Verification — `/qa` & Fast Dev Loop
- **Fallback when `.claude/commands/qa.md` is absent:** detect and run the repo's own build, type-check, lint, and test commands.
- **Fast dev loop while iterating:** run the fast tier (changed packages, related tests, type-check) once per batch of fixes. Never run suites alongside other heavy work; rerun an untouched failing file alone before debugging.
- **Full suite once at the end & evidence hygiene:** CI on the pushed head *is* the full run (run locally only if CI won't test the branch). Record each check's revision and coverage, treat unknown prior evidence as missing, don't immediately rerun green QA on the exact same unchanged revision, and name what changed before repeating expensive live/UI runs.
- **`/visual-test`:** default-skip; run for self-contained UI changes worth a capture, and always state its status explicitly.

## Stop / Caps & Safety
- **Follow-up checked** (focused fix delta clean) · **Reviewed** (`review only`: one complete assessment, `clean` or `findings outstanding`) · **Converged** (clean full-scope final-head round + required artifacts/proof) · **Cap: 3 rounds** · **Stuck: same finding survives 2 fix attempts** · **Decision** (product/scope call).
- Never on `main`/`master`, never merge, never auto-resolve conflicts, `--force-with-lease` only, preserve unrelated untracked files.

## Progress Output & Closing Ledger
Narrate phases with inline counts (`🔭 scope · 🔎 self-review · 🔵 Codex · 🟣 Claude · ⚖️ triage · 🔧 fix · ✅ qa · 📤 PR · 📋 summary`) and close with a compact ledger:
- Clickable `🔗 PR [#N](url)` line (`OPEN`/`DRAFT`, check rollup naming pending/failing checks, `MERGEABLE`/`CONFLICTS`).
- Reviewed head SHA + range (per reviewer), per-round counts + triage breakdowns, `✅ qa` with revision/coverage and explicit `visual-test` status (clickable absolute path + count if ran, or `skipped (<reason>)`), risk note (nontrivial), scenario ledger link/table (scenario-sensitive), `result:` (`follow-up checked|reviewed|converged locally|capped|blocked`), `--auto` assumptions, and `open for you` items.
- For nontrivial PRs with substantial screenshots, live output, or open calls, consider `/review-packet`.
