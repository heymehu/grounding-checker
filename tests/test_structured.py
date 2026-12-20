"""Behavior of individual facts and cross-sentence coverage."""
from pathlib import Path

import pytest

from grounding_checker import check, extract_facts, missing_facts


def audit_cases():
    for directory in sorted((Path(__file__).parent / "audit").iterdir()):
        if not directory.is_dir():
            continue
        policy = (directory / "policy.txt").read_text(encoding="utf-8")
        rows = (directory / "cases.txt").read_text(encoding="utf-8").splitlines()
        for i, row in enumerate(rows, 1):
            expected, claim = row.split("|")
            yield pytest.param(policy, claim, expected, id=f"{directory.name}-{i:02}")


@pytest.mark.parametrize("policy,claim,expected", list(audit_cases()))
def test_audit(policy, claim, expected):
    result, = check(policy, claim)
    assert result.verdict == expected, result
    assert result.claim == claim
    assert result.evidence and result.reason


def test_roles_and_conditions():
    fact, = extract_facts("Customers can request a refund within 30 days if the box is sealed.")
    assert (fact.subject, fact.action, fact.object) == ("customers", "request", "a refund within 30 days")
    assert fact.values == ("30 days",)
    assert fact.conditions == (("if", "the box is sealed"),)
    assert fact.modal == "can"


def test_shared_subject_and_local_negation():
    cash, checks = extract_facts("The counter accepts cash but does not accept checks.")
    assert cash.subject == checks.subject == "the counter"
    assert not cash.negated and checks.negated


def test_omissions_only_list_the_missing_clause():
    ref = "The shop opens at 7 am and closes at 8 pm."
    assert missing_facts(ref, "The shop opens at 7 am.") == ["the shop closes at 8 pm"]
    assert missing_facts(ref, "The shop opens at 07:00. The shop closes at 20:00.") == []


def test_ambiguous_policy_avoids_false_approval():
    yes = "We accept vouchers."
    no = "We do not accept vouchers."
    for ref in (yes + " " + no, no + " " + yes):
        result, = check(ref, yes)
        assert result.verdict == "partial"
        assert yes in result.evidence and no in result.evidence


def test_synonym_does_not_hide_money_conflict():
    ref = "Customers can request a refund of up to $50 within 30 days of delivery."
    answer = "Customers can ask for their money back up to $80 within 30 days of delivery."
    result, = check(ref, answer)
    assert result.verdict == "partial"
    assert "$80" in result.reason and "30 days" in result.reason
