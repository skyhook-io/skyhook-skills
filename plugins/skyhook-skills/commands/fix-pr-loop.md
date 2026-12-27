---
description: Autonomously converge an open PR until CI and automated reviewers settle — checks all feedback surfaces, triages skeptically, fixes real issues, and closes threads
argument-hint: "[max=<n>] [wait=<duration>]  (default: max=5 wait=20m)"
---

# Fix PR Loop

Autonomously iterate on the current PR until CI and automated reviewers
converge, or a human decision is needed. Composes `/fix-pr`, `/triage-findings`,
`/fix-findings`, and `/pr` — defer to those files for their detailed rules.

## Defaults & Safety
- **Branch:** feature branch with an open PR (never `main`/`master`).
- **Caps:** `max=5` rounds, `wait=20m` per round (override inline, e.g. `max=8 wait=30m`). Stop if the same finding survives 2 fix attempts.
- **Safety:** never merge, never auto-resolve merge conflicts, never hard-`--force` (`--force-with-lease` only), stage only relevant files (`git add <files>`), preserve unrelated untracked files, stop on ambiguous human/product/design decisions.

## Round 0: Establish State
```bash
git status --short --branch
git log --reverse origin/main..HEAD --oneline
gh pr view --json number,state,title,body,headRefName,baseRefName,headRefOid,url
gh pr checks --watch=false
```
If unrelated tracked files are dirty, stop and ask.

## Wait Strategy — never idle on known work
- **Known work comes before waiting:** fix failed checks, known findings, or audit gaps before waiting for slow CI or other bots. Batch fixes into one push per round.
- **AI reviewers pace the rounds** (Cursor Bugbot, CodeRabbit, Qodo, Claude/Copilot bots). Wait for them to settle once no known work remains.
- **CI: check mid-loop, wait once at the end.** A failing check is an immediate finding; a pending build/test check blocks nothing mid-loop. Wait for full CI once at the final convergence check.
- **Slow-check cap (optional CodeQL / static analysis):** don't block a round or convergence on an **optional** slow scanner like CodeQL (including child jobs like `Analyze (go)` / `Analyze (javascript-typescript)` under `codeql.yml`) for >~2 minutes if it is the *only* pending check; proceed and note `CodeQL pending`. **Required** checks always block convergence, and this cap does **not** apply to AI reviewers.

### Feedback inventory — check every GitHub surface
Bots split findings across inline threads, reviews, conversation comments (some edited in place), and check-run annotations. Read all four each round and at convergence:

```bash
# 1. Unresolved inline review threads (paginate; fetch remaining comments if totalCount > 100)
#    Read EVERY reply in each thread — a human may have replied inside a bot-originated thread.
gh api graphql --paginate -f query='query($owner:String!,$repo:String!,$pr:Int!,$endCursor:String){repository(owner:$owner,name:$repo){pullRequest(number:$pr){reviewThreads(first:100,after:$endCursor){pageInfo{hasNextPage endCursor} nodes{id isResolved isOutdated path line comments(first:100){totalCount nodes{databaseId author{login} body createdAt url}}}}}}}' \
  -f owner=<owner> -f repo=<repo> -F pr=<pr-number> \
  --jq '.data.repository.pullRequest.reviewThreads.nodes[] | select(.isResolved|not)'
# 2. Review bodies (summary findings, CHANGES_REQUESTED) + commit_id
gh api repos/<owner>/<repo>/pulls/<pr-number>/reviews --paginate \
  --jq '.[] | {user:.user.login, state, commit_id, submitted_at, body}'
# 3. PR conversation comments (check updated_at for edited-in-place bot summaries)
gh api repos/<owner>/<repo>/issues/<pr-number>/comments --paginate \
  --jq '.[] | {user:.user.login, created_at, updated_at, body}'
# 4. Check runs on head SHA + annotations when annotations > 0
gh api repos/<owner>/<repo>/commits/<head-sha>/check-runs --paginate \
  --jq '.check_runs[] | {id, name, status, conclusion, head_sha, url:.html_url, title:.output.title, summary:.output.summary, text:.output.text, annotations:.output.annotations_count}'
gh api repos/<owner>/<repo>/check-runs/<check-run-id>/annotations --paginate
```
- Triage outdated threads (`isOutdated`) if the underlying issue still applies.
- Filter runner notices and clearly pre-existing annotations outside the change's impact (classify annotations outside changed lines by causal relevance or comparison against the base branch).

**Settled on the head, not just quiet:** a reviewer is settled on the current
head only with SHA-tied evidence of a **meaningful completed review** on
`headRefOid`: a completed check run whose conclusion represents an actual
review result (not `cancelled`, `skipped`, `timed_out`, or `stale`; distinguish
an errored reviewer run from a completed review that reported findings), a
review with `commit_id == headRefOid`, or a completed review comment naming
that commit. A progress stub or merely newer timestamp is not settled; without
SHA-tied evidence by timeout, report `<reviewer> pending on <sha>`. A bot that
doesn't re-review every push still leaves its earlier findings open until you
close them (once closed, it doesn't block settlement on later pushes). After
any push, prior "no findings" verdicts expire.

## Triage, Fix & Update PR
1. **Triage** using `/fix-pr` priority buckets + `/triage-findings` (read real code at `file:line`, protect primary UI copy from edge-case bloat while keeping the accuracy/safety floor, output a compact `# | Source | Issue | Verdict | Reasoning | Action` table). Fix `Fix` items immediately, skip `Skip` without churn, stop on `Discuss` unless clearly answerable from repo context.
2. **Fix** per `/fix-findings` (minimal coherent change, grep & fix sibling bugs of-a-kind, check both sides of contract changes, run focused validation).
3. **Update PR** per `/pr` (stage specific files, `git diff --staged --check`, commit or amend, push `--force-with-lease` if amended/rebased, re-derive PR title/body from the full diff rather than appending review-fix trivia, zero local paths).

## Close Every Item
Read **every reply** in a thread before resolving it — if a human replied inside
a bot-originated thread, treat it as a **human thread** (never auto-resolve).
Write replies via quoted heredoc (`cat > <reply-file> <<'EOF'`) and pass
`-F body=@<reply-file>` so quotes/backticks survive:
- **Fixed (bot-only thread):** push fix, then resolve:
  `gh api graphql -f query='mutation($id:ID!){resolveReviewThread(input:{threadId:$id}){thread{isResolved}}}' -f id=<thread-id>`
- **Skipped (bot-only thread):** reply with one-line reason + evidence (`<comment-id>` = thread's first comment `databaseId`), then resolve:
  `gh api repos/<owner>/<repo>/pulls/<pr-number>/comments/<comment-id>/replies -F body=@<reply-file>`
  (On transient 404, retry once, else use GraphQL `addPullRequestReviewThreadReply`.)
- **Bot conversation-only findings:** one short grouped reply per round listing each disposition (findings mirrored by an inline thread close with that thread).
- **Human comments (or bot threads with human replies):** **never** resolve a human's thread. Answer clear factual questions; otherwise draft a reply and list as open for the user.
- **Discuss:** leave open and list explicitly as an open decision for the user.
*(On someone else's PR, draft replies and ask before posting or resolving anything.)*

## Convergence Check (all on the final head SHA)
Converged only when **all** hold after the last push:
- **Required** CI checks pass (optional slow scanners like CodeQL may remain pending after the ~2-minute cap if named explicitly; required checks always block).
- Every active AI reviewer has settled on the final head SHA (with a meaningful result, not cancelled/timed-out).
- Feedback inventory shows **0 unresolved bot threads** *except* ones explicitly listed for the user as open `Discuss` decisions (if any `Discuss` items remain, hand back for human decision rather than requesting approval), and every review/comment has a disposition; no unresolved blocking human feedback.
- Working tree has no dirty tracked files; PR description matches full diff.

When converged standalone with zero open `Discuss` decisions, run
`/request-approval` (skip inside `/autodev`, which requests approval after its
done audit).

Report concisely:
```text
PR loop converged (or stopped: <reason>).
- PR: <url> · Final commit: <sha> · Rounds: <n>
- Checks: <summary> · Reviewers: <each settled on final head>
- Threads: <n resolved · 0 open, or open items for user>
- Validation: <commands> · Approval: <status>
```

## Stop Conditions
Stop and report (completed, remaining, exact blocker, next action) on: merge
conflicts, user/product/design decision needed (`Discuss`), unavailable
external system, an AI reviewer still `pending on <sha>` (or failed/cancelled
without completing) at timeout with no remaining actionable work, any
**required** build/test/CI check still pending at final convergence timeout
(`CI pending on <sha>`), same finding surviving 2 fix attempts, or max rounds
reached. Never declare convergence or request approval on a timed-out/pending
AI reviewer or **required** CI check (optional slow scanners past the ~2-minute
cap are named, not blockers).
