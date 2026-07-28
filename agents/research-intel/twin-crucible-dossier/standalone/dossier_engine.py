#!/usr/bin/env python3
"""
Dossier Engine — standalone port of twin-crucible-dossier.

Runtime port only, per ROADMAP.md: "the architecture is already sound; this
is a runtime port, not a redesign." Schemas, provenance rules, and prompts
are kept as close to verbatim as possible against the original Workflow-tool
script. One deliberate change: the "CURRENT MASTER DOSSORY" typo (tracked in
ROADMAP.md) is fixed here to "DOSSIER."

Design note (read before calling this "cross-model" anywhere, including a
resume): this is a same-model, dual-persona adversarial design — "Prime" and
"Counter" are two prompts sent to the same model, not two different model
providers. The real Twin Crucible client engagements (e.g. TBS) used actual
Claude + Gemini cross-model verification, run by a human across two tools.
That's a different operating mode from this automated single-model script.
Accurate language for this artifact: "dual-agent adversarial verification,"
not "multi-model" or "cross-model."

Requires: pip install anthropic
Set ANTHROPIC_API_KEY in your environment before running.

Usage:
    python dossier_engine.py --target "Acme Corp" --context "referred by a mutual contact"
    python dossier_engine.py --target "Acme Corp" --output result.json

LIVE-VERIFIED 2026-07-28 against the real API: a full five-round run on
target "Patagonia" returned 48 provenance-tagged claims and 18 questions
escalated for human arbitration, in 24 minutes wall-clock. The
output-integrity checks in validate.py are unit-tested separately (see
test_validate.py).

Known behaviour, not a bug: runs are not deterministic, and five rounds is
not a convergence criterion. Two runs on the same target returned 46/9 and
48/18 claims/open-questions, and one fifth round closed zero questions.
The auditable artifact is the round-by-round process log, not the counts.
"""

import argparse
import asyncio
import json
import os
import sys
from datetime import datetime, timezone

try:
    from anthropic import AsyncAnthropic
except ImportError:
    print("Missing dependency. Run: pip install anthropic", file=sys.stderr)
    sys.exit(1)

from validate import validate_master

# Swap this if you want a different balance of cost/capability.
MODEL = "claude-sonnet-5"

# ---------------------------------------------------------------------------
# Schemas — ported verbatim from twin-crucible-dossier.workflow.js
# ---------------------------------------------------------------------------


def _strict(schema: dict) -> dict:
    """Enforce the structured-outputs JSON Schema subset, recursively.

    The API requires two things of every schema it compiles into a grammar:
      1. every object sets "additionalProperties": false
      2. every property is listed in "required"

    Miss either on any nested object and the request fails with a 400 before a
    single token is generated. Applying it structurally rather than hand-writing
    the flags on seven separate objects means a future schema edit can't
    silently reintroduce the same failure by forgetting one.

    Mutates in place and returns the schema, so shared sub-schemas (FINDING_ITEM
    is referenced by two parents) are handled once and idempotently.
    """
    if not isinstance(schema, dict):
        return schema
    if schema.get("type") == "object":
        schema["additionalProperties"] = False
        properties = schema.get("properties", {})
        schema["required"] = list(properties.keys())
        for subschema in properties.values():
            _strict(subschema)
    elif schema.get("type") == "array":
        _strict(schema.get("items", {}))
    return schema

FINDING_ITEM = {
    "type": "object",
    "properties": {
        "claim": {"type": "string"},
        "category": {
            "type": "string",
            "description": "e.g. financials, leadership, pain-points, tech-stack, competitors, risk, buying-signal, culture-fit",
        },
        "evidence": {"type": "string"},
        "source": {
            "type": "string",
            "description": 'URL or citation description; say "none found" if inferred, do not invent one',
        },
        "confidence": {"type": "string", "enum": ["high", "medium", "low"]},
    },
    "required": ["claim", "category", "evidence", "confidence"],
}

RESEARCH_SCHEMA = {
    "type": "object",
    "properties": {
        "findings": {"type": "array", "items": FINDING_ITEM},
        "summary": {"type": "string"},
        "methodology_note": {
            "type": "string",
            "description": "what angle/approach this agent took and why",
        },
    },
    "required": ["findings", "summary", "methodology_note"],
}

CRITIQUE_SCHEMA = {
    "type": "object",
    "properties": {
        "corrections": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "target_claim": {"type": "string"},
                    "issue": {"type": "string"},
                    "resolution": {"type": "string"},
                    "severity": {"type": "string", "enum": ["fatal", "moderate", "minor"]},
                },
                "required": ["target_claim", "issue", "resolution", "severity"],
            },
        },
        "corroborations": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "target_claim": {"type": "string"},
                    "independent_confirmation": {"type": "string"},
                },
                "required": ["target_claim", "independent_confirmation"],
            },
        },
        "new_findings": {"type": "array", "items": FINDING_ITEM},
        "reviewer_note": {"type": "string"},
    },
    "required": ["corrections", "corroborations", "new_findings", "reviewer_note"],
}

MASTER_SCHEMA = {
    "type": "object",
    "properties": {
        "target": {"type": "string"},
        "claims": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "id": {"type": "string"},
                    "text": {"type": "string"},
                    "category": {"type": "string"},
                    "provenance": {"type": "string", "enum": ["✓✓", "✓", "⊕", "■"]},
                    "note": {"type": "string", "description": "why it has this tag"},
                },
                "required": ["id", "text", "category", "provenance", "note"],
            },
        },
        "open_questions": {"type": "array", "items": {"type": "string"}},
        "round_summary": {"type": "string"},
    },
    "required": ["target", "claims", "open_questions", "round_summary"],
}

# Apply the subset rules to every schema before any of them reach the API.
# Note this makes "source" required on each finding — deliberate: an agent that
# must always fill the field is forced to write "none found" rather than quietly
# omit it, which is exactly the provenance discipline this pipeline exists for.
for _schema in (RESEARCH_SCHEMA, CRITIQUE_SCHEMA, MASTER_SCHEMA):
    _strict(_schema)

PROVENANCE_RULES = (
    'Provenance tags (use exactly these symbols): "✓✓" = both agents '
    'independently corroborated it, "✓" = only one agent found it and it is '
    'not yet corroborated, "⊕" = ambiguous / judgment call / needs Peter\'s '
    'business context to interpret, "■" = the two agents\' findings conflict '
    "or the claim looks shaky/unverifiable. Never invent a source. If you "
    "cannot verify something, say so and tag it — do not make it look more "
    "solid than it is."
)

client = AsyncAnthropic()  # reads ANTHROPIC_API_KEY from env


async def call_agent(
    prompt: str,
    schema: dict | None = None,
    effort: str = "medium",
    max_tokens: int = 48000,
) -> dict | str:
    """One structured (or free-text) call to Claude. Mirrors the Workflow
    tool's agent() helper, including its effort param, which maps directly
    to the API's own output_config.effort.

    Uses native structured outputs (output_config.format) rather than the
    older tool-use-forcing workaround. Pass a schema to get back parsed JSON
    matching it, or omit it for a plain prose response (Final Packaging)."""
    output_config: dict = {"effort": effort}
    if schema is not None:
        output_config["format"] = {"type": "json_schema", "schema": schema}

    resp = await client.messages.create(
        model=MODEL,
        max_tokens=max_tokens,
        messages=[{"role": "user", "content": prompt}],
        output_config=output_config,
        timeout=1800.0,
    )
    text = "".join(b.text for b in resp.content if b.type == "text")

    # Catch truncation explicitly. The master dossier grows every round, so a
    # late-round merge is the likely place to hit the ceiling — and truncated
    # JSON surfaces as a confusing parse error rather than the real cause.
    if resp.stop_reason == "max_tokens":
        raise RuntimeError(
            f"Response hit the {max_tokens}-token ceiling and was truncated. "
            "Raise max_tokens for this call and re-run."
        )

    if schema is None:
        return text
    try:
        return json.loads(text)
    except json.JSONDecodeError as e:
        raise RuntimeError(f"Expected valid JSON per schema, got: {text[:500]!r}") from e


def log(msg: str) -> None:
    ts = datetime.now(timezone.utc).strftime("%H:%M:%S")
    print(f"[{ts}] {msg}", file=sys.stderr)


async def run_dossier(target: str, context: str = "") -> dict:
    log(f"Twin Crucible engagement-engine starting on target: {target}")

    # --- Phase 1: Independent Research ---
    prime_prompt = f"""You are Research Agent "Prime" in a Twin Crucible dual-agent research pipeline for satchell.ai (Peter Satchell's AI consultancy). You do NOT see the other agent's work — research independently.
TARGET: {target}
CONTEXT FROM PETER: {context or 'none provided'}
Your methodology: work like a rigorous competitive/sales-intelligence analyst. Research: what the target does, size/scale, funding or financial signals if public, leadership/decision-makers, recent news, technology stack signals, publicly stated or inferable pain points, competitors, and any signals of budget or buying intent for AI/IT services. Cite a real source or evidence trail for every claim. Mark confidence honestly — do not invent facts, and if something can't be verified, say so and mark it low confidence rather than presenting it as solid.
Return your findings per the schema."""

    counter_prompt = f"""You are Research Agent "Counter" in a Twin Crucible dual-agent research pipeline for satchell.ai (Peter Satchell's AI consultancy). You do NOT see the other agent's work — research independently.
TARGET: {target}
CONTEXT FROM PETER: {context or 'none provided'}
Your methodology is deliberately different from a standard analyst: be skeptical and adversarial from the start. Actively hunt for what a surface-level search would miss or get wrong — negative signals (complaints, reviews, BBB, legal/regulatory issues, layoffs, leadership turnover, financial distress), and verify claims against primary sources rather than trusting the first summary you find. Explicitly look for the bear case: reasons this prospect might be a bad fit, a slow payer, or not actually ready to buy. Also independently cover the same fundamentals any analyst would (business, leadership, pain points, tech signals, competitors) but always through this skeptical lens. Cite a real source or evidence trail for every claim, and mark confidence honestly.
Return your findings per the schema."""

    research_a, research_b = await asyncio.gather(
        call_agent(prime_prompt, RESEARCH_SCHEMA, effort="medium"),
        call_agent(counter_prompt, RESEARCH_SCHEMA, effort="medium"),
    )
    log(f"Prime found {len(research_a['findings'])} claims; Counter found {len(research_b['findings'])} claims. Merging initial master.")

    # --- Phase 2: Initial Merge ---
    master = await call_agent(
        f"""You are the Twin Crucible Master Editor. Merge two INDEPENDENT research drafts on "{target}" into one master dossier of atomic, individually-tagged claims. The two agents did not see each other's work, so overlap (or lack of it) is meaningful signal, not noise. {PROVENANCE_RULES}
Do not discard anything either agent found, but be honest about disagreement — if the two drafts conflict, keep both sides visible in the claim text and tag it "■" rather than silently picking one.
PRIME DRAFT: {json.dumps(research_a)}
COUNTER DRAFT: {json.dumps(research_b)}
Return the master per schema. round_summary should describe this initial merge (how much overlap there was, what's already solid vs. shaky).""",
        MASTER_SCHEMA,
        effort="high",
    )
    _check(master, "initial merge")
    log(f"Initial master: {len(master['claims'])} claims, {len(master['open_questions'])} open questions.")

    # --- Phase 3: Red-Team Rounds ---
    round_logs = []
    for i in range(1, 6):
        log(f"Starting red-team round {i}/5")

        critique_prompt_template = """Red-team round {i} of 5. You are Research Agent "{name}". Adversarially review the CURRENT MASTER DOSSIER below — including claims your counterpart "{other}" contributed and anything added in a prior round. Your job is to find what's wrong, unverified, overreaching, stale, or missing. Do NOT rubber-stamp anything, including your own earlier work. Do independent follow-up research/verification where it would actually change a claim's confidence. Surface any genuinely new, relevant findings too. {rules}
TARGET: {target}
CURRENT MASTER: {master_json}
Return per schema."""

        critique_a, critique_b = await asyncio.gather(
            call_agent(
                critique_prompt_template.format(
                    i=i, name="Prime", other="Counter", rules=PROVENANCE_RULES,
                    target=target, master_json=json.dumps(master),
                ),
                CRITIQUE_SCHEMA,
                effort="high",
            ),
            call_agent(
                critique_prompt_template.format(
                    i=i, name="Counter", other="Prime", rules=PROVENANCE_RULES,
                    target=target, master_json=json.dumps(master),
                ),
                CRITIQUE_SCHEMA,
                effort="high",
            ),
        )

        master = await call_agent(
            f"""You are the Twin Crucible Master Editor, round {i} of 5. Update the master dossier using both critiques below. Resolve what can genuinely be resolved this round (e.g. a "■" becomes "✓✓" only if independently corroborated this round; otherwise it stays flagged). Fold in real new findings as new claims with honest provenance. Do not upgrade a claim's tag without a concrete reason recorded in its note — this is an audit trail, not a popularity contest. {PROVENANCE_RULES}
PRIOR MASTER: {json.dumps(master)}
PRIME CRITIQUE: {json.dumps(critique_a)}
COUNTER CRITIQUE: {json.dumps(critique_b)}
Return per schema. round_summary must state exactly what changed this round (claims resolved, claims still flagged, new claims added).""",
            MASTER_SCHEMA,
            effort="high",
        )
        _check(master, f"round {i} merge")

        round_logs.append({
            "round": i,
            "summary": master["round_summary"],
            "claim_count": len(master["claims"]),
            "open_question_count": len(master["open_questions"]),
        })
        log(f"Round {i} done: {len(master['claims'])} claims, {len(master['open_questions'])} open questions.")

    # --- Phase 4: Final Packaging ---
    final = await call_agent(
        f"""Compile the final Twin Crucible arbitration package for Peter Satchell. He is the human-in-the-loop and makes every final call — nothing here gets sent or acted on without him. Given the final master dossier and the round-by-round process log, produce, in prose (headers allowed, no bullet-point-heavy formatting, minimal markdown symbols):
1. An executive summary (3-5 sentences) that is directly sales/pitch-actionable for a satchell.ai engagement with this prospect.
2. The full claims list, organized by category, with each claim's provenance tag and a one-line note on confidence.
3. A short, explicit "ARBITRATE THESE" section listing every "⊕" and "■" claim as a direct question for Peter to resolve himself.
4. A one-paragraph suggested opening angle for the conversation/pitch, clearly labeled as a suggestion Peter should sanity-check, not a script.
FINAL MASTER: {json.dumps(master)}
PROCESS LOG: {json.dumps(round_logs)}""",
        schema=None,
        effort="high",
    )

    return {"target": target, "final": final, "master": master, "round_logs": round_logs}


def _check(master: dict, stage: str) -> None:
    """Post-call safety net: validate the model's structured output against
    basic integrity rules (unique claim IDs, valid provenance tags, etc.)
    independent of whether the JSON schema itself was satisfied. Logs
    problems loudly rather than silently trusting the model. See
    validate.py / test_validate.py — this is the piece of the ROADMAP's
    'tests around the merge/red-team logic' that doesn't need a live API
    call to verify."""
    problems = validate_master(master)
    if problems:
        log(f"⚑ validate_master flagged {len(problems)} issue(s) after {stage}:")
        for p in problems:
            log(f"    - {p}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Dossier Engine — standalone Twin Crucible research pipeline")
    parser.add_argument("--target", required=True, help="Company or person to research")
    parser.add_argument("--context", default="", help="Anything you already know, passed to both agents")
    parser.add_argument("--output", default=None, help="Path to save the full JSON result (default: print to stdout)")
    args = parser.parse_args()

    if not os.environ.get("ANTHROPIC_API_KEY"):
        print("ANTHROPIC_API_KEY is not set in your environment.", file=sys.stderr)
        sys.exit(1)

    result = asyncio.run(run_dossier(args.target, args.context))

    if args.output:
        with open(args.output, "w", encoding="utf-8") as f:
            json.dump(result, f, indent=2, ensure_ascii=False)
        log(f"Saved full result to {args.output}")
    else:
        print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
