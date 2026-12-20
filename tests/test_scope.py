"""Targeted checks for the three errors in the original limitations note."""
from pathlib import Path

import pytest

from grounding_checker import check, extract_facts

POLICY = (Path(__file__).parents[1] / "examples/policy.txt").read_text(encoding="utf-8")


@pytest.mark.parametrize("claim, expected", [
    ("We do not refund fees.", "unsupported"),
    ("We don't refund any fees.", "unsupported"),
    ("Fees are not refunded.", "unsupported"),
    ("Fees are not refundable.", "unsupported"),
    ("We do not refund fees for shipping.", "supported"),
    ("Shipping fees are not refunded.", "supported"),
    ("Shipping fees are nonrefundable.", "supported"),
    ("Fees are nonrefundable.", "unsupported"),
    ("We do not refund shipping fees.", "supported"),
    ("We refund shipping fees.", "unsupported"),
    ("Reimbursements go back to the original payment method.", "supported"),
    ("Reimbursements go back to the original payment method instantly.", "partial"),
    ("You can request a refund within thirty days of delivery.", "supported"),
    ("You can request a reimbursement within thirty-one days of delivery.", "partial"),
    ("You can request a refund within thirty business days of delivery.", "partial"),
])
def test_refund_cases(claim, expected):
    result, = check(POLICY, claim)
    assert result.verdict == expected, result
    assert result.claim == claim and result.evidence in POLICY.splitlines()
    if claim == "We do not refund fees.":
        assert "shipping" in result.reason.lower()


@pytest.mark.parametrize("reference, claim, expected", [
    ("We accept prepaid cards.", "We accept cards.", "unsupported"),
    ("We do not accept expired coupons.", "We do not accept coupons.", "unsupported"),
    ("We do not accept coupons.", "We do not accept coupons.", "supported"),
    ("We refund fees.", "We refund fees.", "supported"),
    ("We do not refund fees for shipping.", "We do not refund fees.", "unsupported"),
    ("We do not refund fees for shipping.", "We do not refund shipping fees.", "supported"),
    ("Shipping fees are not refundable.", "We do not refund fees.", "unsupported"),
    ("We charge a fee for late returns.", "We charge a fee.", "unsupported"),
    ("We refund fees. We do not refund shipping fees.", "We refund fees.", "supported"),
    ("Reimbursements take twenty four hours.", "Refunds take 1 day.", "supported"),
    ("Delivery takes two business days.", "Delivery takes 2 days.", "partial"),
    ("The pass lasts 90 days.", "The pass lasts ninety days.", "supported"),
    ("The pass lasts 21 days.", "The pass lasts twenty-one days.", "supported"),
    ("The pass lasts 21 days.", "The pass lasts twelve days.", "partial"),
    ("Processing takes 48 hours.", "Processing takes forty-eight hours.", "supported"),
])
def test_other_wordings(reference, claim, expected):
    result, = check(reference, claim)
    assert result.verdict == expected, result
    assert result.evidence == reference.partition(".")[0] + "."


def test_word_numbers_are_scoped_to_quantities():
    fact, = extract_facts("One ticket lasts thirty days.")
    assert fact.values == ("30 days",)


def fresh_cases():
    for name in ("kennel", "climbing", "market", "planetarium"):
        directory = Path(__file__).parent / "scope_audit" / name
        policy = (directory / "policy.txt").read_text(encoding="utf-8")
        rows = (directory / "cases.txt").read_text(encoding="utf-8").splitlines()
        for index, row in enumerate(rows, 1):
            expected, claim = row.split("|")
            yield pytest.param(policy, claim, expected, id=f"{name}-{index:02}")


@pytest.mark.parametrize("policy,claim,expected", list(fresh_cases()))
def test_fresh_cases(policy, claim, expected):
    result, = check(policy, claim)
    assert result.verdict == expected, result
    assert result.claim == claim and result.reason
    if expected == "supported":
        assert result.evidence and result.evidence in policy
