---
description: Stage relevant files, verify checks, push with --force-with-lease, and open or update a pull request with a title and body derived from the full diff
---

# Create PR

Prepare and create a pull request for recent changes.

## Scope: Determine what to include

### 1. Understand current state
```bash
# Check current branch and status
git status

# See all commits in this branch
git log main..HEAD --oneline

# See all changes in branch vs main
git diff main..HEAD

# See uncommitted changes
git diff
```

### 2. Identify relevant changes
- **Include**: Files related to the current feature/fix
- **Exclude**: Unrelated local modifications
  - Build artifacts, generated files
  - Local config changes (.env, config/local.yaml)
  - Unrelated experiments or work-in-progress
  - Files you didn't intentionally modify
- **When in doubt**: List excluded files and ask

## Process

### 1. Branch Strategy
- **CRITICAL: Never push or commit directly to main/master.** If on main/master, create a feature branch first (`fix/<description>` or `feature/<description>`) before committing.
- **If on feature branch**: Use current branch
- **If unsure**: Ask what to do

### 2. Staging
- Stage only relevant files related to this work
- Use `git add <specific-files>` not `git add .`
- Double-check with `git diff --staged`

### 3. Commit
- **Check recent commits**: `git log -3 --oneline`
- **If last commit was < 1 hour ago AND related**: Consider amending
- **Otherwise**: Create new commit
- **Message style**: Brief, clear, explains what and why
  - Good: "Add user authentication with JWT tokens"
  - Bad: "Updated files and fixed stuff"

### 4. Create/Update PR
- **Title**: clear, conveys the real scope (don't undersell a feature as "fix X").

> ## 🚫 THE BODY DESCRIBES THE FINAL END-STATE — NOT HOW IT WAS BUILT OR REVIEWED
>
> This is the #1 rule and the most common mistake. The PR body is a description of
> **what the change is and does, as it stands right now** — written as if the
> design was always this way. It is **NOT** a story of the build/review process.
>
> **NEVER put any of these in a PR body** (instant rewrite if present):
> - "Cross-review / Codex / Cursor / Bugbot caught N issues" · "review found X"
> - "Scenarios reviewed" · "what was already OK" · "review fixed X, Y, Z"
> - "Round 1 / round 2" · "initially did X, then changed to Y" · "I reconsidered"
> - "tightened X", "now requires Y evidence", "suppressed empty Z rows",
>   "switched to component W" — review-fix minutiae of any kind
> - any framing where the *subject* is the process (a reviewer, a round, a catch)
>   rather than the *feature*
>
> If a review fix changed real behavior, fold **only that behavioral outcome** into
> "What changed" as if it was the design from the start — no mention that a review
> surfaced it. The reader wants the destination, never the route. When in doubt,
> ask: "does this sentence describe the shipped behavior, or the journey to it?"
> Journey → cut.
>
> Pre-change **product behavior** belongs in the explanation when it makes the
> problem understandable. This rule excludes the implementation/review journey,
> not a concrete account of what previously happened to users.

- **Description — depth proportional to the change; substance, not brevity.** A
  1500-line feature is not 4 bullets; a typo fix is not 4 paragraphs. Structure:
  - **Summary (lead with why + impact):** 1–3 sentences on what this does for the
    user/operator and the problem it solves — the *motivation*, not a changelog.
    Someone unfamiliar should grasp *why this exists* and *what it enables*.
  - **What changed (the substance):** the real design — key components, approach,
    how it's structured — grouped logically, **not a flat per-commit list**. For a
    nontrivial PR this is where the depth goes: the architecture, the notable
    decisions, and **what a reviewer should focus on** or that's non-obvious.
  - **Testing:** commands run + visual-test status (ran ⇒ what was covered;
    skipped ⇒ why). When risk is material, say what the tests/live checks
    mitigate. Screenshots for UI (uploaded/linked — never local paths).
  - **Notes / tradeoffs / follow-ups:** brief, only if real. Include practical
    risk/blast radius and residual risk here when it would help the reviewer; do
    not add a boilerplate risk section for trivial or obviously low-risk changes.

For a nontrivial bug or integration change, give the reader a causal model,
preferably with one concrete input or state: what the user sees, which boundary
or assumption causes it, and how the new behavior changes the outcome. Define
domain terms rather than relying on component names or shorthand. A reviewer
should grasp the intended mechanism before inspecting the implementation.

#### If a PR already exists for this branch
Don't just push the new commit and stop. Re-evaluate the PR title + body against the **full branch diff vs main**, not just the latest commit or this session's work. PRs accumulate scope across sessions and the description goes stale silently.

1. Run `gh pr view <num> --json title,body` and `git log --reverse origin/main..HEAD --oneline` to see everything that's actually in the PR.
2. Read the existing description and check whether each commit (or commit cluster) is reflected. Things that commonly drift:
   - New sub-features added in later commits but missing from the Summary
   - Title that undersells the scope (e.g. "fix X" when the PR also cuts a whole sub-flow)
   - Removed fields / disabled flows that aren't called out
   - Dependencies on other repos that were added later
   - Bullet points describing fields/labels that were since renamed or dropped
3. If the description no longer matches reality, **re-derive the narrative from the full diff as if writing it fresh — rewrite, don't append.** Accreting a fix bullet each review round turns the body into a review-fix changelog instead of a description of the feature. Propose the rewritten title + body and update with `gh pr edit <num> --title ... --body ...`.
4. Only skip the description refresh if the new commit is genuinely a small follow-up that the existing description already covers (e.g. fixing a typo flagged in review on a feature already described).

### 5. Request approval
When you run `/pr` on its own and the new or updated PR is ready for a human,
run `/request-approval` so a reviewer picks it up. It posts only when the base
branch requires an approval, and it takes an urgency level (`now`, `1h`, `1d`)
from the user's request. Inside a loop (`/autodev`, `/fix-pr-loop`), skip this
step: the loop requests approval once the automated reviewers have settled.

## Guidelines
- **Concise ≠ shallow**: cut fluff, incidental detail, and review-fix trivia — but give a nontrivial PR the real motivation + design depth a reviewer needs. Don't reduce a big feature to a handful of bullets.
- **Be clear**: Someone unfamiliar with the code should understand the change
- **Be honest**: If something is incomplete or needs follow-up, say so
- Do not include local filesystem paths in PR descriptions, including screenshot artifact paths. If screenshots matter, upload them (see below) and embed them; otherwise summarize what was visually verified.

## Screenshots and video

UI changes should show the result: a few before/after screenshots, or a short
video for a flow. Upload them to GitHub and embed them in the PR body; never link
a local path in the PR.

**A few images, not a gallery.** Pick the handful that show the change — the new
surface, the key state, the before/after that matters. A PR description is not a
review packet: the full capture set, scenario-by-scenario evidence, and anything
sensitive go in `/review-packet` (local HTML, a Claude artifact, or a
team-shared site), which can hold internal detail. Link it from your summary to
the user, not from the PR, unless it is safe to share with everyone who can see
the repo.

**Check every capture before uploading.** Treat uploads as permanent. Anyone who
can see the repo can see them. Look at each image in full and leave out anything
with secrets, tokens, customer or private data, real cluster or account names
from non-demo environments, or unrelated desktop content. Prefer captures from
demo or fixture data. If a capture isn't safe, say so in the PR instead of
uploading it.

**New PR — `gh pr create --attach`** (gh 2.100+). Reference files in the body by
relative path, and gh uploads them and rewrites the references; files the body
doesn't mention are appended at the end:

```bash
gh pr create --title "..." --body-file body.md \
  --attach './before.png#Before: empty state' --attach './after.png#After: empty state'
```

**Existing PR or a comment — upload, then embed.** `gh pr edit`, `gh pr comment`,
and the issue commands don't have `--attach`, so upload each file and use the
returned URL:

```bash
repo_id=$(gh api repos/<owner>/<repo> --jq .id)
url=$(curl -sS --fail-with-body -X POST \
  "https://uploads.github.com/user-attachments/assets?name=after.png&content_type=image/png&repository_id=$repo_id" \
  -H "Authorization: Bearer $(gh auth token)" -H "Accept: application/json" \
  --data-binary @after.png | jq -er '.url // empty') && echo "$url"
```

Embed the URL only when that command succeeds. On an HTTP error, curl prints
the status (for example, `returned error: 422`) and `jq -e` fails because the
response has no `url`, so nothing usable is echoed. The `url` embeds as `![After: empty state](<url>)`; a video URL goes
on its own line and renders as a player. Images and video only: other types fail
with a 422 (the file extension must also match `content_type`), and a 404 means a
wrong repo ID or no push access. The raw asset URL isn't
publicly fetchable; GitHub serves the image to anyone who can view the PR when
it renders the body, on public and private repos alike. This endpoint isn't
documented by GitHub, so if it fails, state that the screenshots couldn't be
attached rather than falling back to a local path.

## Example Flow
```
1. git status → See what's changed
2. git log main..HEAD → See branch commits
3. Identify core feature files vs. incidental changes
4. git add src/auth/ src/middleware/jwt.go
5. git commit (or amend if appropriate)
6. git push -u origin feature/jwt-auth
7. gh pr create --title "..." --body "..."
8. /request-approval → post in the approvals channel when an approval is required
```
