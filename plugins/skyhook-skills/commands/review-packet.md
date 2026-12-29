---
description: Package work for guided human review — right-sized context, visual evidence and aides that make the change easy to grasp, and clear open calls at the end
argument-hint: "[pr|set|design|research] [local|html|md|publish] [focus]  (default: auto-detect from session)"
---

# Review Packet — make the change fast to understand and easy to judge

A review packet turns a PR, PR set, design, or investigation into something a
human can review in minutes instead of scrolling raw diffs or replaying your
session.

**Scale to the change — never pad to fill a template.** A focused single PR
should read in ~2 minutes (problem, what changed, proof, honest caveats, open
calls). Only large PRs, multi-PR sets, and architectural proposals earn longer
deep-dive sections (alternatives, operating contexts, diff split plan). Skip a
packet when a concise hand-back already gives the reviewer everything they need
(e.g. a typo or tiny self-evident fix).

**Prerequisite: have real evidence.** Run `/visual-test`, `/product-review`,
`/review-loop`, live tests, or `/competitive-research` *first* when their output
is the substance. This skill packages real artifacts; it does not fabricate them.

## Core rules

1. **Explain before you prove or ask.** A cold reader who didn't follow the
   session should understand what was wrong and what changed before seeing
   evidence or an open decision. Never drop undefined jargon or ticket numbers.
2. **Show when seeing is faster than reading.** Pair claims with the artifact or
   visual aide that makes verification obvious at a glance; require real visual
   evidence for visual/UI claims.
3. **Separate Proof from Decisions.** Tag **Proof** (works — reader skims)
   distinctly from **Decision** (real tension/tradeoff — reader stops to choose).
4. **Be honest — never marketing.** Include what wasn't verified, drawbacks or
   deferred items, and reviewer disagreements. Label anything drawn, mocked, or
   proposed; only real captured output counts as **Proof**. State the
   **counterfactual** when a fix prevents an error from appearing.

## Structure (pick only the depth this change earns)

### Always include (scaled to size)
1. **Orientation:** 1 short paragraph on what changed and why it matters, plus a
   subject-appropriate status strip (for PRs: revision/SHA, CI/checks,
   mergeability, reviewed-by; for designs/research: doc/branch, status, key
   assumptions). If packaging a pre-settlement or blocked PR for human review,
   badge it plainly (`DRAFT / PENDING` or `BLOCKED — awaiting <decision>`). Link
   to open calls up top if any exist; add a reading path only for long packets.
2. **The problem & the change:** concrete before → after behavior in plain words
   (define any new term before using it), plus a concise file/component map
   (separating code from tests) whenever code changed.
3. **Evidence & visual aides:** real proof beside each claim (see below).
4. **Honest limits & open calls:** unverified gaps, drawbacks/deferred work,
   reviewer splits, and one distinct **decision box** per open call (question,
   options — shown as concrete side-by-side payloads when choosing shapes/copy —
   and your recommendation). Do not invent dilemmas; "approve to merge" can be
   the only call.

### Add only when the change warrants it (large PRs, multi-PR sets, designs)
- **Concrete walk-through:** one real input walked end-to-end to output.
- **Alternatives weighed:** real options considered, why each lost, what settled it.
- **Costs & operating contexts:** migration/perf/compatibility costs, and behavior
  across modes, roles/RBAC, scale, or mixed client/server versions (marking how
  each was verified: live, tests, or code trace).
- **Review / merge order:** recommended diff reading order or per-PR state table
  for stacked/related PRs.

## Show it — pick the visual aides that make review fast

Don't write three paragraphs when a visual lets the reviewer verify the change
in five seconds. **You decide which aides actually clarify this work** — zero
when plain text or a short diff is clearest, typically 1–4 for visual or
structural changes. Skip decorative diagrams that merely restate text.

Effective examples to reach for:
- **Cropped before / after screenshot pairs** — for UI, layout, or copy fixes.
  Crop tightly to the changed region (full-window shots hide the point), make
  every image click-to-expand, and add a counterfactual caption when a guardrail
  prevents an error from appearing.
- **Annotated callout strips / state grids** — highlight the exact badge,
  tooltip, empty/error/loading state, or permission boundary the reviewer should
  check.
- **Diagrams (Mermaid or clean inline SVG/HTML)** — request/data flow, state
  transitions, ownership/dependency maps, or race timelines using **real symbol
  and resource names** from the diff. Render diagrams in system fonts (web fonts
  cause Mermaid label clipping).
- **Side-by-side payload / output diffs** — for API, schema, CLI, or wording
  changes: show actual old vs new JSON, terminal output, or candidate option
  shapes side-by-side rather than describing differences in prose.
- **Compact tables & matrices** — multi-PR merge-order/state table,
  scenario-coverage matrix, reviewer agreement matrix, or file/LOC split.
- **Trimmed live-run proof blocks** — short, real excerpts from live cluster
  runs, Playwright checks, or API responses (never raw 500-line log dumps).

## Choose the lightest effective format & safe location

Don't spin up a hosted site or artifact out of habit when a local HTML file (or
short Markdown) serves the review faster:

| Change shape | Default delivery |
|---|---|
| **Most PRs, PR sets, and designs** (UI, flows, diffs, diagrams, live output, side-by-side evidence) | **Self-contained local HTML** with a clickable absolute path — fast, offline, rich visual aides |
| **Small, purely textual change** (no screenshots, diagrams, or side-by-side visual comparisons) | **Concise Markdown** (inline or local `.md` file) — skip HTML when it adds zero visual value |
| **Explicitly requested to share / publish** (suggest this for team-reviewed PR sets or design proposals) | **Hosted** — Claude **Artifact** (with `artifact-design` if available), Codex **Site** (per Codex adapter), or another available publishing integration; fall back to local HTML if unavailable |

- **Default local path (never inside the target Git repo):** write local packets
  to a persistent path outside the repo — `~/.cache/skyhook-skills/review-packets/<repo>/<slug>.html`
  (or `.md`), or the host's dedicated session artifact directory if provided.
  Avoid ephemeral `/tmp` unless asked.
- **Teammate review / approval:** teammates cannot open local files; when a PR
  needs another human's approval, put the key visuals directly in the PR body
  (per `/pr`) or offer to publish the packet.
- **Content-safety gate before ANY upload/publish:** even when updating an
  existing hosted packet without changing its access, inspect every screenshot,
  payload, log excerpt, URL, and provenance note for credentials, private
  customer data, or sensitive internal infrastructure details. Redact or omit
  unsafe material, verify the existing audience, and keep sensitive originals
  local.
- Honor explicit caller overrides (`local`, `html`, `md`, `publish`). Never
  broaden a hosted packet's access unless explicitly asked, never claim a local
  file is a hosted URL, and generate a PDF only if explicitly asked.

### HTML document hygiene
- Make a clean, readable **document**, not a marketing landing page: restrained
  color (borrow the product's accent/semantic tokens), system fonts, responsive
  wide/narrow stacking, and stable section anchors.
- Keep local HTML **fully self-contained and offline-safe**: inline CSS (and
  minimal optional JS), zero external network fetches, embed images as `data:`
  URIs (cropped, downscaled only while staying sharp — PNG for crisp text/UI,
  JPEG for photos), and ensure every image is click-to-expand and readable
  without JavaScript.
- Escape code/log excerpts as text, never executable markup. Put provenance
  (command/cluster/SHA/date) beside evidence.

## Verify, update, and hand over

- **Cold-reader check:** scan top to bottom as someone with no session history —
  every term defined before use, claims paired with proof, verification status
  (live vs test-only vs unverified) explicit, and CI/settlement status honest
  (naming pending/failing checks; never calling a pending or blocked snapshot
  merge-ready or settled).
- **On updates:** re-derive from the final state instead of appending fix logs.
- **Visual & layout check (HTML/hosted):** if a browser tool is available, open
  the rendered page to confirm offline loading, images, wide + narrow viewports,
  and internal anchor links don't clip or break; if you can't open a browser (or
  the browser tool blocks local `file://` URLs), run a quick static check
  (balanced HTML tags, zero external asset fetches, `node --check` on inline JS)
  and note the browser-render gap plainly.
- **Hand over:** link the file (clickable absolute path) or hosted URL, plus a
  2-line orientation (where to start and any open calls).

## Progress output

Announce phases concisely (🔭 scope · 📖 context · 🖼 aides & evidence · ⚖️ calls · 📦 deliver) and close with:

```
📦 review-packet · <subject>
 🔗 <hosted URL or clickable local path>
 🔒 access        <verified audience, or local file only>
 📄 format        <local HTML | Markdown | Claude Artifact | Codex Site>
 🖼 aides         <e.g. 3 cropped before/after pairs · 1 state diagram | text/diff only>
 ⚖️ decisions     <N open for you | approval only>
 start here: <one-line reading cue>
```
