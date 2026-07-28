# Authentic Touchstone

**Category:** verification / anti-slop · **Status:** v1.0 skill, portable across pipelines · **Owner:** Peter Satchell / satchell.ai

## What it does

Authentic Touchstone is an adversarial verification skill: point it at any
draft, deliverable, or claim-set and it runs a no-flattery pass that hunts
for invented facts, unsupported precision, hype, and templated filler —
then returns a scored verdict, a per-claim provenance tag, and a concrete
fix list. It doesn't edit for tone. It certifies (or refuses to certify)
that what's in front of you is real.

The name is literal: a touchstone is a stone once used to test the purity
of gold and silver by the streak it leaves when the metal is rubbed across
it. This is that test, run on AI output.

## Where it's used

This isn't a standalone demo — it's the shared verification engine behind
two other things already running in production:

- **[`twin-crucible-dossier`](../research-intel/twin-crucible-dossier/)** —
  Touchstone's provenance-tagging model (`✓✓ / ✓ / Ⓗ / ⚑`) is the same
  pattern the dossier engine's Master Editor uses to tag every claim across
  its red-team rounds.
- **reel-vetter** (satchell.ai learning pipeline) — Touchstone's "hunt the
  bear case" and "no flattery, no hype" steps are the self-verification
  stage before a reel gets a build-now / learn-now / park / discard verdict.

## Provenance model

- `✓✓` — independently verifiable from a cited, checkable source
- `✓` — plausible and consistent, but single-sourced or unverified
- `Ⓗ` — a judgment call only a human can make; not a factual gap
- `⚑` — invented, unsupported, contradicted, or over-precise for its evidence

Tags only move up with a recorded reason — never on a second read "feeling"
more solid.

## Running it

Paste the draft/deliverable and the instruction "run this through
Touchstone" into a Claude session with this skill loaded (or invoke it as an
embedded stage inside a larger pipeline — see `SKILL.md` for the full
operating sequence). Output follows `critique-template.md`.

## Worked example (compressed)

Input: a client-facing capability brief claiming "reduces support ticket
volume by 40%."

Touchstone pass: that claim gets tagged `⚑` — no source cited, and 40% is a
suspiciously round number for a system with no production data yet. Verdict:
**FAIL — one unsupported quantitative claim on the document's central pitch.**
Fix: either cite a real pilot number, or reframe as a mechanism claim
("automates first-pass triage, freeing analyst time for escalations") that
doesn't require a metric that doesn't exist yet.

## Status note

v1.0 of this package was rebuilt on 2026-07-28 against the finalized spec
from the design session — see `CHANGELOG.md` for why, and give this a read
before treating it as locked.
