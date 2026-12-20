from pathlib import Path

import pytest

from grounding_checker import check

EXAMPLES = Path(__file__).resolve().parents[1] / "examples"
POLICY = (EXAMPLES / "policy.txt").read_text(encoding="utf-8")


@pytest.mark.parametrize(
    "name, expected",
    [
        ("supported", ["supported", "supported", "supported"]),
        ("unsupported", ["unsupported", "unsupported"]),
        ("partial", ["partial", "supported"]),
        ("contradiction", ["unsupported"]),
        ("off_topic", ["unsupported"]),
    ],
)
def test_examples(name, expected):
    answer = (EXAMPLES / f"{name}.txt").read_text(encoding="utf-8")
    results = check(POLICY, answer)
    assert [r.verdict for r in results] == expected
    assert [r.claim for r in results] == answer.splitlines()
    assert all(r.reason and "\n" not in r.reason for r in results)
    if name == "partial":
        assert results[0].evidence == POLICY.splitlines()[0]
        assert "$80" in results[0].reason
    if name == "contradiction":
        assert results[0].evidence == "We do not refund shipping fees."
        assert "Negation" in results[0].reason
    if name == "off_topic":
        assert results[0].evidence == ""


@pytest.mark.parametrize(
    "reference, claim, verdict",
    [
        ("The cap is $50.", "The cap is $50.00.", "supported"),
        ("The cap is $50.", "The cap is 50 days.", "partial"),
        ("Keep 2 receipts.", "Keep 3 receipts.", "partial"),
        ("Wait 2 business days.", "Wait 2 days.", "partial"),
        ("Offer ends January 15, 2027.", "Offer ends January 16, 2027.", "partial"),
    ],
)
def test_facts(reference, claim, verdict):
    result, = check(reference, claim)
    assert result.verdict == verdict
    assert result.evidence == reference
