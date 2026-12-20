"""Context, English quantities and flat-rate arithmetic."""
from pathlib import Path

import pytest

from grounding_checker import check, extract_facts, missing_facts

DATA = Path(__file__).parent / "inference"
STORE = "The store opens at 9 am. It closes at 6 pm."
RATE = "A locker costs $10 per month."


def test_pronoun_evidence():
    claim = "The store closes at 6 pm."
    result, = check(STORE, claim)
    assert result.verdict == "supported"
    assert result.evidence == STORE
    assert extract_facts(STORE)[1].subject == "the store"
    assert missing_facts(STORE, "The store opens at 9 am. " + claim) == []


def test_answer_pronoun_keeps_its_text_and_subject():
    policy = "The store opens at 9 am. The cafe closes at 6 pm."
    first, second = check(policy, STORE)
    assert first.verdict == "supported"
    assert second.claim == "It closes at 6 pm."
    assert second.verdict != "supported"


@pytest.mark.parametrize("policy,claim,expected", [
    (STORE, "The store closes at 18:00.", "supported"),
    (STORE, "The store closes at 9 am.", "partial"),
    ("The center opens at noon. It closes at 8 pm.", "The center closes at 8 pm.", "supported"),
    ("The theater opens at noon. Its doors close at 8 pm.", "The theater doors close at 8 pm.", "supported"),
    ("Tickets cost $6. Their codes expire after 7 days.", "Ticket codes expire after one week.", "supported"),
    ("The bakery opens at midnight. It closes at noon.", "The bakery closes at noon.", "supported"),
    ("Tickets cost $6. They expire after 3 days.", "Tickets expire after 72 hours.", "supported"),
    ("The hall opens on Monday. It does not open on Friday.", "The hall opens on Friday.", "unsupported"),
    ("The lab opens at 8 am. It closes at 5 pm.", "The lab closes at 4 pm.", "partial"),
    ("The pool opens at 7 am. The gym opens at 9 am. It closes at 6 pm.",
     "The gym closes at 6 pm.", "supported"),
])
def test_context(policy, claim, expected):
    result, = check(policy, claim)
    assert result.verdict == expected, result


@pytest.mark.parametrize("policy,claim", [
    ("The pool and the gym open at 9 am. It closes at noon.", "The pool closes at noon."),
    ("The office serves the store. It closes at 6 pm.", "The office closes at 6 pm."),
    ("The stores open at 9 am. It closes at 6 pm.", "The stores close at 6 pm."),
    ("The hall and library open at noon. Its doors close at 6 pm.", "The library doors close at 6 pm."),
    ("The pool opens at 7 am. The gym opens at 9 am. It closes at 6 pm.",
     "The pool closes at 6 pm."),
])
def test_no_unsafe_link(policy, claim):
    assert check(policy, claim)[0].verdict != "supported"


def test_ambiguous_answer():
    policy = "The desk closes at 6 pm."
    assert check(policy, "It closes at 6 pm.")[0].verdict == "partial"
    results = check(policy, "The desk and shop open at 9 am. It closes at 6 pm.")
    assert results[1].verdict == "partial"


@pytest.mark.parametrize("number,spelling", [
    (100, "a hundred"),
    (1000, "a thousand"),
    (100, "one hundred"),
    (101, "one hundred and one"),
    (120, "one hundred and twenty"),
    (120, "one hundred twenty"),
    (365, "three hundred sixty-five"),
    (999, "nine hundred and ninety-nine"),
    (1000, "one thousand"),
    (1005, "one thousand and five"),
    (1234, "one thousand two hundred and thirty-four"),
    (20000, "twenty thousand"),
    (105000, "one hundred and five thousand"),
    (2000001, "two million and one"),
])
def test_large_numbers(number, spelling):
    digits = f"Passes expire after {number:,} days."
    written = f"Passes expire after {spelling} days."
    for policy, claim in ((digits, written), (written, digits)):
        result, = check(policy, claim)
        assert result.verdict == "supported", result
        assert result.claim == claim and result.evidence == policy
    assert check(written, f"Passes expire after {number+1} days.")[0].verdict == "partial"


@pytest.mark.parametrize("policy,claim,expected", [
    ("Wait 120 business days.", "Wait one hundred and twenty working days.", "supported"),
    ("Wait 20 days.", "Wait one hundred and twenty days.", "partial"),
    ("Wait 120 days.", "Wait one hundred and twenty working days.", "partial"),
    ("We accept 150 entries.", "We accept one hundred and fifty entries.", "supported"),
    ("A pass costs $150.", "A pass costs one hundred and fifty dollars.", "supported"),
    ("We accept 150 entries.", "We accept one hundred and sixty entries.", "partial"),
])
def test_quantity_types(policy, claim, expected):
    assert check(policy, claim)[0].verdict == expected


@pytest.mark.parametrize("policy,claim,expected", [
    (RATE, "A locker costs $120 for twelve months.", "supported"),
    (RATE, "A locker costs $120 per year.", "supported"),
    (RATE, "A locker costs $240 for 2 years.", "supported"),
    (RATE, "A locker costs $120 for one year.", "supported"),
    (RATE, "A locker costs $110 for twelve months.", "partial"),
    (RATE, "A locker costs $10 per year.", "partial"),
    (RATE, "A locker costs $10.", "partial"),
    (RATE + " The rate changes after 6 months.", "A locker costs $120 for a year.", "partial"),
    (RATE + " The price doubles in June.", "A locker costs $120 for a year.", "partial"),
    (RATE + " A locker costs $100 per year.", "A locker costs $120 for a year.", "partial"),
    (RATE, "A locker costs $120 for 12 weeks.", "partial"),
    (RATE, "A locker costs $10 for 12 months.", "partial"),
    (RATE, "A locker costs $120 monthly.", "partial"),
    (RATE, "A locker costs €120 for twelve months.", "partial"),
    (RATE, "A locker costs $0 for zero months.", "partial"),
    ("A locker costs $0.10 monthly.", "A locker costs $0.30 for 3 months.", "supported"),
    ("A locker costs £9.99 a month.", "A locker costs £119.88 for 12 months.", "supported"),
    ("A locker costs €100 per month.", "A locker costs €1,200 for 12 months.", "supported"),
    ("A locker costs $1 per month.", "A locker costs one hundred and twenty dollars for 120 months.", "supported"),
    ("A locker costs $10 per month plus a $5 fee.", "A locker costs $120 for twelve months.", "partial"),
    (RATE + " An annual discount applies.", "A locker costs $120 for a year.", "partial"),
    (RATE + " A setup fee of $8 applies.", "A locker costs $120 for 12 months.", "partial"),
    (RATE + " A locker costs $12 per month.", "A locker costs $120 for 12 months.", "partial"),
    ("A locker costs $10 per month if prepaid.", "A locker costs $120 for twelve months.", "unsupported"),
])
def test_monthly_costs(policy, claim, expected):
    result, = check(policy, claim)
    assert result.verdict == expected, result
    if expected == "supported":
        assert result.evidence == policy and result.claim == claim
        assert "month" in result.reason


def test_rate_cannot_be_borrowed_from_another_item():
    policy = RATE + " A shelf costs $20 per month."
    assert check(policy, "A shelf costs $120 for twelve months.")[0].verdict != "supported"
    assert check(policy, "A shelf costs $240 for twelve months.")[0].verdict == "supported"


@pytest.mark.parametrize("term,amount,expected,period", [
    ("per month", 16, "supported", "monthly"),
    ("per month", 150, "partial", "monthly"),
    ("for 12 months", 150, "supported", "per year"),
    ("for a year", 192, "partial", "per year"),
    ("annually", 150, "supported", "per year"),
])
def test_choose_matching_billing_period(term, amount, expected, period):
    policy = "A pass costs $150 per year. A pass costs $16 monthly."
    result, = check(policy, f"A pass costs ${amount} {term}.")
    assert result.verdict == expected, result
    assert period in result.evidence


def policy_cases():
    for name in ("pottery", "aquarium", "archives", "cycling", "kitchen"):
        directory = DATA / name
        policy = (directory / "policy.txt").read_text(encoding="utf-8")
        rows = (directory / "cases.txt").read_text(encoding="utf-8").splitlines()
        for i, row in enumerate(rows, 1):
            expected, claim = row.split("|")
            yield pytest.param(policy, claim, expected, id=f"{name}-{i:02}")


@pytest.mark.parametrize("policy,claim,expected", list(policy_cases()))
def test_policy_cases(policy, claim, expected):
    result, = check(policy, claim)
    assert result.verdict == expected, result
    assert result.claim == claim and result.reason
    if expected == "supported":
        assert result.evidence and result.evidence in policy
