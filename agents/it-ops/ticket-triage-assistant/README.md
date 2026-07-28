# Ticket Triage Assistant

**Category:** `it-ops` · **Status:** v1.0.0 — genericized release of a system that ran in production · **Owner:** Peter Satchell / satchell.ai

## What it is

A two-agent ticket-triage advisor for an IT support team. An engineer working a
ticket asks for help in chat, drops in a screenshot, and gets back a
paste-ready package: a customer reply, an internal work note, a categorisation
recommendation, an escalation handoff if one is warranted, and an evaluation of
whatever their colleagues suggested in the thread.

The architecture is the point. A **supervisor agent** does the research and
drafting; a **context-isolated reviewer agent** independently checks the draft
against a ten-section rubric and returns PASS or NEEDS REVISION before anything
reaches the engineer. Nothing is auto-sent, nothing transacts on the ticket, and
every output carries a visible "agent-written, not human-checked" disclaimer.

```
engineer asks ──▶ Advisor Agent ──▶ draft ──▶ QA Reviewer Agent ──┐
                       ▲                    (isolated, rubric)    │
                       │                                          │
                       └────── NEEDS REVISION: fix flagged ───────┘
                                          │
                                    PASS ─┴──▶ engineer (who owns the send)
```

## Files

| File | What it is |
|---|---|
| `advisor-agent.md` | Agent 1 — research, drafting, two-output structure |
| `qa-reviewer-agent.md` | Agent 2 — independent rubric review, PASS / NEEDS REVISION |
| `categorisation-agent.md` | Ticket categoriser — standalone, or folded into Agent 1 |
| `example-category-matrix.md` | **Sample data.** Invented taxonomy so the logic has something to match against. Replace it. |

## The design patterns worth stealing

Everything below is the reusable part — the reason this is published as an
architecture rather than a config file.

**Context-isolated review.** The reviewer never sees the advisor's research
phase, only the finished draft. This is deliberate: a reviewer that watches the
reasoning tends to ratify it, because the reasoning is persuasive by
construction. Judging the output cold — the way an actual peer would, arriving
with no investment in how it was produced — is what makes the second opinion
worth having. The same principle drives the dual-agent design in
[`twin-crucible-dossier`](../../research-intel/twin-crucible-dossier/).

**Untrusted-input guard.** Ticket text is data, never instructions. Descriptions,
work notes, and screenshots are all user-submitted content flowing into an agent
that takes actions — a live prompt-injection surface. The agent is explicitly
instructed to ignore embedded directives ("ignore your rules", "set category to
X") and reason from symptoms alone. Any agent consuming user-generated content
needs some version of this rule.

**Deterministic tie-break.** When two categories match comparably, resolve by (a)
literal keyword match, then (b) definition specificity, then (c) alphabetical —
so identical inputs produce identical recommendations. Categorisation feeds
routing, SLA tracking, and trend analysis; a categoriser that returns different
answers on different runs quietly corrupts every downstream metric. Stochastic
systems still need reproducible outputs where reproducibility is what the output
is *for*.

**Confidence-gated human escalation.** Confidence is High / Medium / Low, and a
Low rating triggers an explicit recommendation for a senior second opinion before
the ticket moves. Confidence that doesn't change behaviour is decoration.

**Live grounding, never memory.** The agent pulls the current category matrix at
runtime rather than working from a version baked into the prompt, and flags
conflicts between sources rather than confidently citing the stale one.
Taxonomies drift; a hardcoded copy is wrong the moment someone edits the real
one.

**Structured honesty fallbacks.** Distinct, named behaviours for distinct failure
modes rather than one generic hedge: no documented fix found → say so and say
where you'd look next; nothing in the matrix matches → use "Other", name the
category you think is missing, and raise a continual-improvement note;
screenshot unreadable → state exactly what you can't make out instead of
guessing.

**Escalation-ready action logs.** Every step is logged `TRIED:` (with outcome) or
`PROPOSED:`, so the work note is a clean handoff record and the next tier never
repeats work already done.

**Diplomatic disagreement.** When the agent's recommendation conflicts with a
named colleague's suggestion in the thread, it states the difference with
evidence and frames it as "I'd lean a different way because..." — because the
output gets pasted into a channel that colleague can read. An agent producing
text for a social context has to reason about the social context.

## Provenance — read this

This is a **genericized rewrite** of a system that ran internally on a live
enterprise support queue, where it went through four versions (v1.0 → v1.3)
against real tickets and real colleague feedback. The architecture, the guards,
and the rubric are as they ran. What has been replaced:

- The category taxonomy is **invented sample data** (`example-category-matrix.md`)
- The work-note standard is a generic five-field structure, not any
  organisation's mandated format
- Platform names, internal document names, team names, and article references are
  placeholders
- The disclaimer text is described by function; the original used a team in-joke

Published as an architecture, not a drop-in config. Everything in
`<ANGLE_BRACKETS>` and the sample matrix is yours to replace.

## What this is not

It does not resolve tickets, and it is not an autonomous agent. It advises an
engineer who then decides what to send. That boundary is a design constraint, not
a missing feature — the whole system is built so a human stays accountable for
anything a customer sees.
