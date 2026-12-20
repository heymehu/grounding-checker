"""Paraphrase equivalence and safeguards against approving changed facts."""
from pathlib import Path

import pytest

from grounding_checker import check, extract_facts, missing_facts

DATA = Path(__file__).parent / "paraphrases"
SHOP = (DATA.parent.parent / "examples/policy.txt").read_text(encoding="utf-8")


@pytest.mark.parametrize("claim,line", [
    ("The original payment method receives the refund.", 1),
    ("Support replies to emails within two working days.", 3),
    ("You can request a refund within thirty calendar days of delivery.", 0),
])
def test_documented_paraphrases(claim, line):
    result, = check(SHOP, claim)
    assert result.verdict == "supported", result
    assert result.claim == claim
    assert result.evidence == SHOP.splitlines()[line]


@pytest.mark.parametrize("first,second,expected", [
    ("2 business days", "two working days", "supported"),
    ("1 business day", "one working day", "supported"),
    ("2 business days", "two workdays", "supported"),
    ("2 business days", "two work days", "supported"),
    ("21 days", "twenty-one calendar days", "supported"),
    ("2 business days", "2-working-day", "supported"),
    ("21 working days", "twenty-one business days", "supported"),
    ("2 business days", "two calendar days", "partial"),
    ("2 working days", "two days", "partial"),
    ("2 working days", "48 hours", "partial"),
    ("2 working days", "three business days", "partial"),
    ("30 days", "thirty calendar days", "supported"),
    ("one calendar day", "24 hours", "supported"),
    ("7 calendar days", "one week", "supported"),
    ("7 calendar days", "seven working days", "partial"),
    ("7 calendar days", "eight days", "partial"),
    ("14-calendar-day", "two weeks", "supported"),
    ("30 calendar days", "one month", "partial"),
])
def test_duration_in_both_directions(first, second, expected):
    for a, b in ((first, second), (second, first)):
        reference, claim = f"Processing takes {a}.", f"Processing takes {b}."
        result, = check(reference, claim)
        assert result.verdict == expected, result
        assert (result.evidence, result.claim) == (reference, claim)


@pytest.mark.parametrize("reference,claim,expected", [
    ("Refunds go back to the original card.", "The original card receives refunds.", "supported"),
    ("The original card receives refunds.", "Refunds go back to the original card.", "supported"),
    ("The refund goes to your wallet.", "Your wallet receives the reimbursement.", "supported"),
    ("Refunds are returned to the bank account.", "The bank account receives refunds.", "supported"),
    ("Refunds go back to the original card.", "The card receives refunds.", "unsupported"),
    ("Refunds go back to the original card.", "The backup card receives refunds.", "partial"),
    ("Refunds go back to the original card.", "The original card does not receive refunds.", "unsupported"),
    ("Refunds do not go back to the card.", "The card receives refunds.", "unsupported"),
    ("Refunds may go to your wallet.", "Your wallet will receive refunds.", "partial"),
    ("Refunds may go to your wallet.", "Your wallet receives refunds.", "partial"),
    ("Refunds may go to your wallet.", "Your wallet may receive refunds.", "supported"),
    ("Refunds are not returned to the card.", "The card does not receive refunds.", "supported"),
    ("Refunds are not returned to the card.", "The card receives refunds.", "unsupported"),
    ("Refunds go back to the original card.", "The original card gets refunds.", "supported"),
    ("Refunds go back to the original card.", "The card gets refunds.", "unsupported"),
    ("Refunds go to the card if approved.", "The card receives refunds.", "unsupported"),
    ("Refunds go to the card within 2 days.", "The card receives refunds within 3 days.", "partial"),
    ("Refunds go to the card within 2 days.", "The card receives refunds within 48 hours.", "supported"),
    ("We review claims on working days.", "We review claims on business days.", "supported"),
])
def test_paraphrase_context(reference, claim, expected):
    result, = check(reference, claim)
    assert result.verdict == expected, result


def test_preserve_participants():
    result, = check("The bank receives the deposit.", "The deposit receives the bank.")
    assert result.verdict != "supported"


def test_normalized_values_and_omissions():
    policy = "We check forms within 2 business days and issue passes within 7 days."
    answer = "We check forms within two working days and issue passes within seven calendar days."
    assert [f.values for f in extract_facts(answer)] == [("2 business days",), ("1 week",)]
    assert missing_facts(policy, answer) == []


def policy_cases():
    for name in ("repair", "orchard", "translation", "marina"):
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
