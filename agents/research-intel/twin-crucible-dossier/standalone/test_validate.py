"""
Unit tests for validate.py. Run with: pytest test_validate.py -v

These require no network access and no API key — pure data-transformation
tests, per ROADMAP.md's ask for "tests around the merge/red-team logic...
rather than LLM calls."
"""

from validate import validate_master


def _good_claim(cid="c1", provenance="✓✓"):
    return {
        "id": cid,
        "text": "The target uses Salesforce as its primary CRM.",
        "category": "tech-stack",
        "provenance": provenance,
        "note": "Corroborated independently by both Prime and Counter via job postings.",
    }


def _good_master():
    return {
        "target": "Acme Corp",
        "claims": [_good_claim("c1"), _good_claim("c2", provenance="✓")],
        "open_questions": ["Is the CFO role currently vacant or filled?"],
        "round_summary": "Initial merge: high overlap on tech stack, disagreement on headcount.",
    }


def test_valid_master_has_no_problems():
    assert validate_master(_good_master()) == []


def test_non_dict_master_is_flagged():
    problems = validate_master(["not", "a", "dict"])
    assert len(problems) == 1
    assert "not a dict" in problems[0]


def test_missing_top_level_keys_are_flagged():
    m = _good_master()
    del m["round_summary"]
    problems = validate_master(m)
    assert any("missing top-level key" in p and "round_summary" in p for p in problems)


def test_claims_not_a_list_is_flagged():
    m = _good_master()
    m["claims"] = "not a list"
    problems = validate_master(m)
    assert any("'claims' is not a list" in p for p in problems)


def test_empty_claims_list_is_flagged():
    m = _good_master()
    m["claims"] = []
    problems = validate_master(m)
    assert any("empty" in p and "claims" in p for p in problems)


def test_claim_missing_required_key_is_flagged():
    m = _good_master()
    del m["claims"][0]["note"]
    problems = validate_master(m)
    assert any("missing key" in p for p in problems)


def test_invalid_provenance_tag_is_flagged():
    m = _good_master()
    m["claims"][0]["provenance"] = "✔"  # visually similar, not a valid tag
    problems = validate_master(m)
    assert any("invalid provenance tag" in p for p in problems)


def test_all_four_valid_provenance_tags_pass():
    for tag in ["✓✓", "✓", "⊕", "■"]:
        m = _good_master()
        m["claims"][0]["provenance"] = tag
        problems = validate_master(m)
        assert not any("invalid provenance tag" in p for p in problems), f"tag {tag!r} wrongly flagged"


def test_duplicate_claim_ids_are_flagged():
    m = _good_master()
    m["claims"][1]["id"] = m["claims"][0]["id"]  # force a duplicate
    problems = validate_master(m)
    assert any("duplicate claim id" in p for p in problems)


def test_empty_claim_text_is_flagged():
    m = _good_master()
    m["claims"][0]["text"] = "   "  # whitespace-only
    problems = validate_master(m)
    assert any("empty 'text' field" in p for p in problems)


def test_empty_claim_note_is_flagged():
    m = _good_master()
    m["claims"][0]["note"] = ""
    problems = validate_master(m)
    assert any("empty 'note' field" in p for p in problems)


def test_open_questions_not_a_list_is_flagged():
    m = _good_master()
    m["open_questions"] = "should be a list"
    problems = validate_master(m)
    assert any("'open_questions' is not a list" in p for p in problems)


def test_multiple_problems_all_reported_not_just_first():
    m = _good_master()
    m["claims"][0]["provenance"] = "bogus"
    m["claims"][1]["id"] = m["claims"][0]["id"]
    problems = validate_master(m)
    assert any("invalid provenance tag" in p for p in problems)
    assert any("duplicate claim id" in p for p in problems)
