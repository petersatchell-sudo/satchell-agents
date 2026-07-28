# Twin Crucible Dossier Engine

**Category:** `research-intel` · **Status:** working v1, runs via the Claude/Cowork Workflow tool · **Owner:** Peter Satchell / satchell.ai

## What it does

Give it a prospect (`target`) and optional context, and it runs a full adversarial research pipeline:

1. **Independent Research** — two research agents, "Prime" and "Counter," investigate the target in parallel *without seeing each other's work*. Prime works like a standard competitive/sales-intelligence analyst. Counter is deliberately adversarial from the start — hunting for the bear case, negative signals, and reasons the prospect might be a bad fit.
2. **Initial Merge** — a Master Editor agent combines both independent drafts into one dossier of atomic, individually-tagged claims. Disagreements are preserved, not silently resolved.
3. **Red-Team Rounds** — five full rounds where Prime and Counter each adversarially review the *current* master (including each other's and their own prior contributions), do follow-up verification, and surface anything wrong, stale, or missing. The Master Editor re-merges after every round.
4. **Final Packaging** — compiles an executive summary, the full claims list, and an explicit "ARBITRATE THESE" section listing every ambiguous or conflicting claim as a direct question for the human to resolve. Nothing is sent or acted on without that human sign-off.

## Provenance model

Every claim carries one of four tags, applied honestly rather than aspirationally:

- `✓✓` — both agents independently corroborated it
- `✓` — one agent found it, not yet corroborated
- `⊕` — ambiguous / judgment call, needs business context only the human has
- `■` — the two agents' findings conflict, or the claim looks shaky/unverifiable

Claims are never allowed to be upgraded between tags without a concrete reason recorded in the claim's own note — this is meant to function as an audit trail, not a popularity contest between the two research agents.

## Human-in-the-loop by design

The engine is explicit that its output is an arbitration package, not a finished deliverable. The final phase produces an "ARBITRATE THESE" list of every ambiguous or conflicting claim, and a suggested (not scripted) opening angle that the human is told to sanity-check rather than use verbatim. No claim ships to a client until a person has reviewed it.

## Running it

This is currently a **Cowork/Claude Code Workflow script** — it only executes when a Claude session with the `Workflow` tool invokes it. It is not (yet) a standalone service; see the repo [ROADMAP](../../../ROADMAP.md) for the planned standalone port.

To run it in a Claude Code / Cowork session:

```
Run this file as a Workflow with args = { target: "<company or person>", context: "<anything you already know>" }.
```

The session will call the `Workflow` tool with `script` set to this file's contents (or `scriptPath` if it has already been loaded once in that session) and your `args`. It runs in the background and reports back with the full dossier, the final arbitration package, and the round-by-round process log.

## Known issue

There's a small typo carried over from the original draft: in the Red-Team Rounds loop, Prime's critique prompt says "CURRENT MASTER DOSSORY" where it should say "DOSSIER" (Counter's parallel prompt has it correct). It doesn't break anything functionally — it's descriptive text inside a prompt, not code — but it's a one-line fix whenever this gets touched next.
