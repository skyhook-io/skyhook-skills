---
description: Draft a detailed plan, cross-review it with the other agent, triage skeptically, iterate until settled, then gate for sign-off
argument-hint: "[--auto] <task>"
---

# Plan Loop

Turn a task into a settled implementation plan **before** any code — draft →
cross-review with the other agent → skeptic-triage the critique → revise → gate.

The steps are defaults applied with judgment. **Honor free-text steering in the
invocation as an override** — e.g. `skip cross-review` (trust the draft),
`two cycles min` (iterate harder), `focus on the data model`, `no gate` (proceed
without sign-off). Caller intent beats the defaults below.

## Step 1 — Draft a real plan

**First, challenge the premise, not just the execution:** is this the right thing
to build, and the right approach? If a fundamentally simpler or different design
serves the goal better — or if the idea itself is questionable — say so *before*
planning the build. Don't produce a polished plan for the wrong thing. **For
product / UI-facing work, run `/product-review` here** (premise + top user journeys
+ scope decision) — the cheapest place to catch "wrong thing" or "wrong UX."

**Consider external research when it'd materially improve the approach** — how
comparable tools/competitors solve this, established best practices, relevant
docs/standards/prior art. Worth it for novel, ambiguous, or convention-heavy
problems (a new surface, an unfamiliar domain, "is there a standard way to do
this?"); skip for well-understood, mechanical, or internal-pattern work. Don't
research by reflex — but don't skip it just because the user didn't ask. A quick
search is often enough; when the decision hinges on how comparable products
actually behave (their source, defaults, UX, or positioning), run
`/competitive-research` scoped to that decision.

Then read the relevant code first; anchor every claim in evidence. Follow your
plan conventions:
- **Cite `file:line`** for every factual claim about how things work today.
- **"Unused" includes open PRs.** Before calling a symbol unused or proposing to delete it, also search every open PR's head, through GitHub's pull refs, which exist for PRs from forks too: `git fetch -q origin '+refs/pull/*/head:refs/remotes/origin/pr/*'`, then `for n in $(gh pr list --state open --limit 200 --json number -q '.[].number'); do git grep -q <symbol> "origin/pr/$n" -- && echo "#$n"; done`. A consumer in an open PR is a consumer.
- **Split by confidence:** **Certain** / **Confident** / **Needs-input** — don't
  blur them.
- **Give real opinions** — recommend an approach and say why; name the tradeoffs
  and the things that *won't* compress. Don't rubber-stamp.
- Lay out the build sequence: files to add/modify, key decisions, risks, test
  strategy.

## Step 2 — Cross-review with the other agent (nontrivial plans)

Hand the plan to the configured secondary reviewer (per `/cross-review` —
independence, defaults, model pins, read-only flags, auth, and opt-in `agy`
rules all live there). Write the plan (with a revision header) to a per-run temp
directory (`PLAN_DIR="$(mktemp -d)"`, `"$PLAN_DIR/plan.md"`) so parallel runs
never collide, and run foreground with a long timeout:

```bash
# Shared prompt (every reviewer reads "$PLAN_DIR/plan.md" explicitly; confirm the plan revision in output):
# "Read $PLAN_DIR/plan.md and critique this implementation plan as a skeptical senior engineer.
#  FIRST challenge the premise: is this the right thing to build and the right approach, or is
#  there a fundamentally simpler/different design? Then find flawed assumptions, missing steps,
#  hidden complexity, and risks. Before agreeing anything is unused, search open PR branches too.
#  Be specific; challenge it, don't rewrite it. Name the plan revision you reviewed."

# Codex (always redirect stdin `< /dev/null`, or codex exec hangs)
codex exec -m "<codex-model>" --effort high -s read-only "<shared prompt>" < /dev/null
```

For Claude, Cursor, or opt-in `agy`, pass the exact same shared prompt referencing
`"$PLAN_DIR/plan.md"` through their read-only invocation recipes in
`/cross-review` (for Claude `--restricted`, pass `--add-dir "$PLAN_DIR"` so it
can read the plan file; verify exit status before accepting output). Trivial
plans skip this step.

## Step 3 — Triage the critique skeptically

**Do not auto-accept the reviewer's feedback** — apply `/triage-findings`
(returning dispositions to this loop; do **not** start editing repo code during
plan critique): verify each point against the actual code/reality, integrate
valid ones into the plan, and reject weak ones **with a stated reason**. A
cross-model reviewer is often right about blind spots and often wrong about
things already handled. You decide, with evidence.

## Step 4 — Revise & iterate

Fold confirmed points into the plan. Repeat Steps 2–3 until the critique stops
surfacing substantive issues — **cap at 2 cross-review cycles**, then move on and
note any residual disagreement.

## Step 5 — Gate

Consider `/review-packet` when unresolved architecture or product calls need
side-by-side evidence or alternatives to make sign-off useful. Reuse the plan's
evidence and any existing packet; skip it for a plan that reads clearly on its
own. Keep the plan and open questions in the response, preserve the sign-off gate,
and prepare local-only output unless publication is already authorized.

- **Default:** present the settled plan + every **Needs-input** question, then
  **STOP for sign-off**. This is the highest-leverage checkpoint — do not start
  coding until the user approves direction and resolves the open questions.
- **`--auto`:** resolve **Needs-input** with your best judgment, **record each
  call in `NOTES.md`** (Assumptions/Decisions), and proceed — *unless* a decision
  hits the autonomy ceiling (prod deploys or any deploy outside a designated
  permitted test env · data migrations · external publish/money ·
  security/auth/secrets · breaking public API or destructive file ops), in
  which case stop and ask regardless of mode.

## Progress output + summary (make it scannable)
Announce phases with scannable headers carrying the headline inline — same glyphs
every run: 🧭 plan · 🤝 cross-review · ⚖️ triage · 🚦 gate. Close with a short
ledger:

```
📋 plan-loop · <task>
 🧭 plan          drafted · <n> open (Needs-input) questions
 🤝 cross-review  2 cycles · 5 raised → 3 folded · 2 rejected (cited)
 🚦 gate          awaiting sign-off   (or: assumptions logged → NOTES.md)
 open for you:
   • <Needs-input question>
```

When invoked standalone, end after the gate. When invoked by `/autodev`, the
approved/assumed plan flows straight into implementation.
