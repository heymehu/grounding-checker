"""A missing eligibility cutoff can broaden an otherwise accurate claim."""
from pathlib import Path

import pytest

from grounding_checker import check, missing_facts

HOTEL = Path(__file__).parent / "hotel"
POLICY = (HOTEL / "policy.txt").read_text(encoding="utf-8")
CASES = (HOTEL / "cases.txt").read_text(encoding="utf-8").splitlines()
SHOP = (HOTEL.parents[1] / "examples/policy.txt").read_text(encoding="utf-8")


@pytest.mark.parametrize("row", CASES)
def test_hotel_full_support(row):
    # The original review scored full support versus either other verdict.
    label, claim = row.split("|")
    result, = check(POLICY, claim)
    assert (result.verdict == "supported") == (label == "supported"), result


@pytest.mark.parametrize("policy,claim,cutoff", [
    (POLICY, "Guests can cancel free of charge.", "until 48 hours before arrival"),
    (POLICY, "Guests can cancel free of charge before arrival.", "48 hours"),
    (SHOP, "Customers can request a refund of up to $50.", "within 30 days of delivery"),
    (SHOP, "Customers can request a refund within 30 days.", "delivery"),
    ("Members must return keys by 5 pm.", "Members must return keys.", "by 5 pm"),
    ("We accept entries until June 12, 2032.", "We accept entries.", "june 12, 2032"),
    ("Applications are accepted by Friday.", "Applications are accepted.", "friday"),
    ("Guests must cancel 24 hours before arrival.", "Guests must cancel before arrival.", "24 hours"),
    ("Guests may cancel before check-in.", "Guests may cancel.", "check-in"),
    ("Until 48 hours before arrival, guests can cancel free of charge.",
     "Guests can cancel free of charge.", "48 hours before arrival"),
    ("Guests may cancel by phone until 5 pm.", "Guests may cancel by phone.", "until 5 pm"),
    ("Guests may cancel by noon on Friday.", "Guests may cancel by noon.", "friday"),
])
def test_missing_deadline(policy, claim, cutoff):
    result, = check(policy, claim)
    assert result.verdict == "partial", result
    assert cutoff in result.reason.lower()
    assert result.evidence == policy.splitlines()[0]
    assert result.evidence in missing_facts(policy, claim)


@pytest.mark.parametrize("policy,claim,expected", [
    (POLICY, "Guests can cancel for free until 2 days before arrival.", "supported"),
    (POLICY, "Guests can cancel for free until 48 hours after arrival.", "unsupported"),
    (SHOP, "Customers can request a refund within thirty days of delivery.", "supported"),
    ("Members must return keys by 5 pm.", "Members must return keys by 17:00.", "supported"),
    ("We accept entries until June 12, 2032.", "We accept entries until 2032-06-12.", "supported"),
    ("Guests can cancel free of charge.", "Guests can cancel free of charge.", "supported"),
    ("Guests can cancel by phone.", "Guests can cancel.", "supported"),
    ("We reply to emails within 2 days.", "We reply to emails.", "supported"),
    ("Guests can cancel for free and request vouchers within 5 days.",
     "Guests can cancel for free.", "supported"),
    ("Guests can cancel for free until noon and request vouchers.",
     "Guests can cancel for free.", "partial"),
])
def test_deadline_scope(policy, claim, expected):
    result, = check(policy, claim)
    assert result.verdict == expected, result
