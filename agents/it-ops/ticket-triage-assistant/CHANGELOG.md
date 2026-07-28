# Changelog — Ticket Triage Assistant

All notable changes to this agent pair are logged here.
Format: [semantic version] — YYYY-MM-DD.

## [1.0.0] — 2026-07-28
First public release. Genericized from the internal system described below.

### Added
- `advisor-agent.md` — supervisor agent: research, drafting, two-output
  structure (executive summary / full technical details).
- `qa-reviewer-agent.md` — context-isolated reviewer with a ten-section rubric
  returning PASS / NEEDS REVISION.
- `categorisation-agent.md` — standalone ticket categoriser, also foldable into
  the advisor's Output B.
- `example-category-matrix.md` — invented sample taxonomy so the matching logic
  has something concrete to run against.

### Changed from the internal version
- Category taxonomy replaced with invented sample data.
- Work-note standard replaced with a generic five-field structure; the original
  used an organisation-mandated format.
- Platform names, internal document titles, team names, and article references
  replaced with `<ANGLE_BRACKET>` placeholders.
- Disclaimer text described by function rather than reproduced; the original
  carried a running team in-joke.
- Renamed from its internal project codename to **Ticket Triage Assistant** —
  a plain descriptive name, chosen so the folder says what the thing does
  without a reader having to open it first.

---

## Internal version history (context, not published artifacts)

The system ran on a live enterprise support queue through four versions before
this public release. Logged here because the iteration path is the useful part —
each version came from the previous one meeting real tickets.

**v1.3 (2026-06-30)** — Professional-tone rule applied to all customer-facing
output. Default output switched to full technical details. Categorisation folded
in as a section of the main agent rather than a separate invocation.

**v1.2 (2026-06-27)** — Reworked disclaimer line; grain-of-salt warning
preserved.

**v1.1 (2026-06-27)** — Added ruled-out transparency: when the result is ordinary
troubleshooting, the agent states that outage and escalation were both checked
and ruled out, rather than staying silent about the checks it ran.

**v1.0 (2026-06-27)** — First versioned release. Core loop plus outage check,
source citations with dates, confidence rating, escalation trigger,
no-fix-found honesty, unreadable-screenshot and outage-staleness guards,
colleague-thread synthesis (rated, attributed, reconciled, diplomatic),
two-output structure, tried-and-failed action log, knowledge-base staleness
guard, and escalation handoff blurb.
