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
        ("Rent is $900 and parking is $50.", "Parking is $900 and rent is $50.", "partial"),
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


@pytest.mark.parametrize(
    "claim, verdict",
    [
        ("Customers pay a $20 deposit and a $10 cleaning fee.", "partial"),
        ("Customers pay a $20 cleaning fee and a $10 deposit.", "supported"),
        ("The deposit is $20.", "partial"),
        ("The cleaning fee is $20.00.", "supported"),
    ],
)
def test_amounts_stay_with_their_items(claim, verdict):
    policy = "Customers pay a $10 deposit and a $20 cleaning fee."
    result, = check(policy, claim)
    assert result.verdict == verdict
    assert result.evidence == policy
    if verdict == "partial":
        assert "$20" in result.reason and "deposit" in result.reason


@pytest.mark.parametrize(
    "date, verdict",
    [
        ("10 February 2027", "supported"),
        ("2027-02-10", "supported"),
        ("2027/2/10", "supported"),
        ("11 February 2027", "partial"),
        ("10 February 2028", "partial"),
        ("02/10/2027", "partial"),
    ],
)
def test_calendar_dates(date, verdict):
    policy = "The winter sale ends on February 10, 2027."
    claim = f"The winter sale ends on {date}."
    result, = check(policy, claim)
    assert result.verdict == verdict
    assert (result.evidence, result.claim) == (policy, claim)
