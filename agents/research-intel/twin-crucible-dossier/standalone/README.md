# Dossier Engine (standalone port)

**Category:** `research-intel` · **Status:** ported, unit-tested, live-verified 2026-07-28 · **Owner:** Peter Satchell / satchell.ai

> **About the published worked example.** `test-run.json` is raw, unreviewed machine
> output. It is published to demonstrate the output format and the provenance system —
> not as research anyone should rely on. No claim in it has been human-arbitrated;
> several are tagged `✓` (single-source) or `■` (conflicting or unverifiable) precisely
> because they did not hold up under the red-team rounds. Nothing in it should be read
> as a factual assertion about the company named as the target. A real engagement ends
> with human arbitration — this file stops at the step before that, on purpose, because
> that step is the product.

## What this is

The standalone Python port of [`twin-crucible-dossier`](../twin-crucible-dossier/),
per this repo's own `ROADMAP.md`: *"the version that actually proves 'I can
ship an agent,' not just 'I can prompt one well inside a specific tool.'"*

Same architecture as the original Workflow-tool script — independent
dual-agent research, initial merge, 5-round adversarial red-team, final
packaging, per-claim provenance tagging — reimplemented as a plain Python
CLI against the Anthropic SDK directly, so it runs from a terminal or a
scheduled job instead of only inside a Claude Code / Cowork session.

## Honest status — read this before it goes on a resume

| Piece | Status |
|---|---|
| Orchestration logic, schemas, prompts | Ported, syntax-verified |
| `validate.py` output-integrity checks | **Unit-tested — 13/13 passing** (`test_validate.py`, no API needed) |
| Actual end-to-end run against the real API | **Done — 2026-07-28.** Five-round run on target "Patagonia": 48 provenance-tagged claims, 18 escalated for arbitration, 24 min wall-clock. Output committed as `test-run.json`. |
| Convergence across rounds | **Not achieved.** Five rounds is a fixed count, not a stopping criterion — see below. |

Live-verified 2026-07-28. "Ported and unit-tested; live-verification
pending" is no longer the accurate description — a full five-round run
completed and its output is checked in as `test-run.json`.

What it is *not* yet: convergent. Two runs on the same target returned 46
claims / 9 open questions and 48 claims / 18 open questions, and the second
run's fifth round added three claims while closing no questions at all. So
five rounds is a fixed count, not a stopping criterion. Treat run-to-run
variance as expected, and treat the round-by-round process log — not the
claim count — as the artifact worth auditing. Adding a real convergence
check, stopping when the resolution rate flatlines, is the next honest
improvement rather than a claim this version already earns.

## Design note — same-model, not cross-model

"Prime" and "Counter" are two prompts sent to the *same* model (`claude-sonnet-5`
by default) — not two different providers. The real Twin Crucible client
engagements (TBS, etc.) used actual Claude + Gemini cross-model verification,
run by a human across two separate tools. That's real, and it's a different
(and arguably stronger) design than this automated single-model script.

**For a resume or an interview: call this "dual-agent adversarial
verification," not "multi-model" or "cross-model."** The distinction matters
if anyone asks a follow-up question — this port doesn't call Gemini.
Wiring in a real second model here is a legitimate next iteration if you
want the automated version to match the client-proven design, not something
this port already does.

## Running it

```bash
pip install -r requirements.txt
export ANTHROPIC_API_KEY="your key here"

python dossier_engine.py --target "Acme Corp" --context "referred by a mutual contact"
python dossier_engine.py --target "Acme Corp" --output result.json   # save full JSON instead of printing
```

Progress logs print to stderr as each phase completes; the final JSON
(target, final prose package, full master dossier, round-by-round log)
goes to stdout or `--output`.

## Cost

This script bills **your** Anthropic account, not the author's. `AsyncAnthropic()` reads
`ANTHROPIC_API_KEY` from your environment and `main()` exits if it is unset — there is no
shared key, hosted endpoint, or fallback credential anywhere in it.

A full run is 19 API calls against `claude-sonnet-5`: two independent research passes, an
initial merge, five red-team rounds of three calls each, and a final packaging pass.

**Measured from the 2026-07-28 verification run** (console usage export, not an estimate):

| | |
|---|---|
| Input tokens | 198,902 |
| Output tokens | 186,750 |
| Wall-clock | 24 minutes |
| Cost | **$2.27** |

Priced at $2 / $10 per MTok — Sonnet 5 introductory rates through 2026-08-31, rising to
$3 / $15 after, which puts the same run near $3.40. Cost scales with how much has been
written about the target: a well-documented public company costs more than a small private
one, because the master dossier grows every round and is re-sent to all three calls in the
next one.

Two thirds of the spend is input, almost all of it that re-sent dossier. No prompt caching
is used yet; a cache breakpoint on the master would cut roughly 10-15% at these sizes and
more on longer runs. Worth doing, not yet done.

## Testing

```bash
pytest test_validate.py -v
```

13 tests, no network or API key required — covers schema-adjacent integrity
checks (unique claim IDs, valid provenance tags, non-empty required fields)
that a JSON Schema alone won't catch. `dossier_engine.py` calls
`validate_master()` after every merge step and logs (not blocks) any
problems found — a safety net, not a gate.

## Known deliberate change from the original

The original Workflow-tool script had a typo carried into the Red-Team
Rounds prompt: "CURRENT MASTER DOSSORY" instead of "DOSSIER" (tracked in the
repo's `ROADMAP.md`). Fixed here as part of the port.

## What's NOT in this port yet

- Scheduling / autonomous runs (that's Repo Sentinel's Stage 2, and would
  apply here too eventually)
- Real cross-model (Claude + Gemini) verification — see design note above
- Retry/backoff handling for API errors — a first pass would benefit from
  wrapping `call_agent()` calls with basic retry logic before any unattended use
