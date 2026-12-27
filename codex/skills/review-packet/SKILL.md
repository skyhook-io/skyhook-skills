---
name: review-packet
description: Use when the user wants work packaged for guided human review (e.g. "review packet", "/review-packet", "prepare this for review", "make this easy to review"). Builds a right-sized review document with visual evidence/aides and clear open calls.
metadata:
  short-description: Package work for guided review — right-sized context, visual aides, open calls
---

# Review Packet (Codex)

Read `../skyhook-skills-commands/review-packet.md` relative to this skill's
installed directory and follow it. In this repository, the source is
`../../../plugins/skyhook-skills/commands/review-packet.md`.

## Delivery choice (Codex + Cursor)
- **Default for most PRs, PR sets, and designs:** build a **self-contained local
  HTML** file at a persistent path outside the repo
  (`~/.cache/skyhook-skills/review-packets/<repo>/<slug>.html`, clickable
  absolute path), or **concise Markdown** when the change is small and purely
  textual.
- **Publish through Sites only when asked to share/publish** (suggest it for
  team-reviewed PR sets or design proposals; do not require Claude's Artifact
  tool or `artifact-design`). Before **any** upload (even updating an existing
  site without changing access), run the content-safety gate from
  `review-packet.md` (redact credentials, private customer data, and sensitive
  infra details; verify audience). If Sites is unavailable or fails (or running
  in Cursor), hand over the self-contained local HTML and explain the gap.

## Codex: Sites publishing (only when publishing a Site)
Inspect the self-contained HTML before publishing. Reuse the session's packet
directory, or use `${CODEX_HOME:-$HOME/.codex}/review-packets/<repo>/<packet-slug>/`.
Check for an existing packet/site first — if local state is missing for a known
published packet, locate the existing site via Sites discovery instead of
creating a replacement. Follow current Sites tool instructions if more specific.
Static route:

1. Write `dist/index.html` and `.openai/hosting.json` (`{"static":{"directory":"dist"}}`,
   preserving existing config). Ensure the packet directory owns its own Git
   repo (`git rev-parse --show-toplevel` resolves to it, never the enclosing app
   repo).
2. Read `.openai/hosting.json` first and reuse `project_id` on updates; if
   absent, create the site once and persist the ID atomically. Never invent IDs
   or recreate a site to retry a failed step.
3. Commit `.openai/hosting.json` and `dist/index.html` (force-add if globally
   ignored), push that exact state to the site's returned Git repository and
   branch using the short-lived per-command credential (never print or persist
   credentials), and record `git rev-parse --verify HEAD` as `commit_sha`.
4. Package `.openai/hosting.json` and `dist/index.html` (excluding `.git`) and
   save a version with that exact `commit_sha`.
5. Deploy the saved version, preserving existing access (new sites start
   owner-private; broaden access only when explicitly requested — never generate
   a bypass token or change sharing just to inspect the page).
6. Poll until terminal state, return the final URL, and state who can open it
   (owner-private is not team-accessible). On failure, keep IDs for recovery and
   hand over the local HTML alongside the error.
