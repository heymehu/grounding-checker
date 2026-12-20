"""Regression cases from the equipment lending audit, in the original order."""
from pathlib import Path

import pytest

from grounding_checker import check


def read(name):
    return (Path(__file__).parent / "studio" / name).read_text(encoding="utf-8")


POLICY = read("policy.txt")
CASES = [row.split("|") for row in read("cases.txt").splitlines()]


@pytest.mark.parametrize(
    "expected, claim, rationale", CASES, ids=[f"studio-{i:02}" for i in range(1, len(CASES) + 1)]
)
def test_studio(expected, claim, rationale):
    result, = check(POLICY, claim)
    assert result.verdict == expected, f"{rationale} Checker returned {result.reason}"
    assert result.claim == claim
    assert result.reason and "\n" not in result.reason
    if expected != "unsupported":
        assert result.evidence


def test_studio_batch():
    results = check(POLICY, read("answer.txt"))
    assert [r.claim for r in results] == [case[1] for case in CASES]
    assert len(results) == 28
    assert [r.verdict for r in results] == [case[0] for case in CASES]


@pytest.mark.parametrize("claim", [
    "Members may not borrow drones.",
    "The library lends projectors for 7 days and cameras for 2 days.",
    "Camera reservations open on Sep. 3, 2028.",
    "The insurance premium changes from $8 to $14 on March 5, 2028.",
])
def test_valid_variations(claim):
    result, = check(POLICY, claim)
    assert result.claim == claim
    assert result.verdict == "supported"


def test_both_items_need_evidence():
    claim = "The studio supplies batteries and memory cards."
    batteries = "The studio supplies batteries."
    cards = "The studio supplies memory cards."
    full, = check(POLICY, claim)
    assert batteries in full.evidence and cards in full.evidence
    for missing in (batteries, cards):
        result, = check(POLICY.replace(missing, ""), claim)
        assert result.verdict == "partial"


def test_omission_check_rejects_reversed_deadline():
    answer = "Members must return microphones after closing."
    required = "Members must return microphones before closing."
    assert check(answer, required)[0].verdict == "unsupported"
