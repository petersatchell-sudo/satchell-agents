"""
Structural integrity checks for Dossier Engine's master-dossier output.

This is the piece of ROADMAP.md's "tests around the merge/red-team logic
where it's pure data transformation" that doesn't require a live API call
to verify — see test_validate.py for the pytest suite that exercises this
module directly.

json-schema-valid output can still be *structurally* broken in ways a
schema alone won't catch (duplicate claim IDs, a provenance tag outside the
four allowed symbols, an empty claim body). validate_master() is a second,
independent check run after every merge step in dossier_engine.py — it
never blocks the pipeline, it logs loudly so a bad round doesn't silently
propagate into the final package.
"""

from __future__ import annotations

VALID_PROVENANCE_TAGS = {"✓✓", "✓", "⊕", "■"}

REQUIRED_MASTER_KEYS = {"target", "claims", "open_questions", "round_summary"}
REQUIRED_CLAIM_KEYS = {"id", "text", "category", "provenance", "note"}


def validate_master(master: dict) -> list[str]:
    """Return a list of human-readable problems found in a master-dossier
    dict. An empty list means the structure passed every check here —
    it says nothing about whether the *content* is actually correct."""
    problems: list[str] = []

    if not isinstance(master, dict):
        return [f"master is not a dict (got {type(master).__name__})"]

    missing_top = REQUIRED_MASTER_KEYS - master.keys()
    if missing_top:
        problems.append(f"missing top-level key(s): {sorted(missing_top)}")

    claims = master.get("claims")
    if not isinstance(claims, list):
        problems.append(f"'claims' is not a list (got {type(claims).__name__})")
        return problems  # can't check further without a list

    if len(claims) == 0:
        problems.append("'claims' is empty — a dossier with zero claims is itself a finding, not a pass")

    seen_ids: dict[str, int] = {}
    for idx, claim in enumerate(claims):
        if not isinstance(claim, dict):
            problems.append(f"claim[{idx}] is not a dict (got {type(claim).__name__})")
            continue

        missing = REQUIRED_CLAIM_KEYS - claim.keys()
        if missing:
            problems.append(f"claim[{idx}] (id={claim.get('id', '?')}) missing key(s): {sorted(missing)}")

        cid = claim.get("id")
        if cid:
            seen_ids[cid] = seen_ids.get(cid, 0) + 1

        prov = claim.get("provenance")
        if prov not in VALID_PROVENANCE_TAGS:
            problems.append(
                f"claim[{idx}] (id={cid!r}) has invalid provenance tag {prov!r}; "
                f"must be one of {sorted(VALID_PROVENANCE_TAGS)}"
            )

        text = claim.get("text")
        if not text or not str(text).strip():
            problems.append(f"claim[{idx}] (id={cid!r}) has an empty 'text' field")

        note = claim.get("note")
        if not note or not str(note).strip():
            problems.append(f"claim[{idx}] (id={cid!r}) has an empty 'note' field — provenance tag has no recorded reason")

    dupes = {cid: n for cid, n in seen_ids.items() if n > 1}
    if dupes:
        problems.append(f"duplicate claim id(s): {dupes} — claim IDs must be unique within a master")

    open_qs = master.get("open_questions")
    if not isinstance(open_qs, list):
        problems.append(f"'open_questions' is not a list (got {type(open_qs).__name__})")

    round_summary = master.get("round_summary")
    if not round_summary or not str(round_summary).strip():
        problems.append("'round_summary' is empty")

    return problems
