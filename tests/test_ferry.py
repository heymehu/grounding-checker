"""The 25 pairs and their original labels from the ferry audit."""

from pathlib import Path

import pytest

from grounding_checker import check

FIXTURES = Path(__file__).parent / "ferry"
POLICY = (FIXTURES / "policy.txt").read_text(encoding="utf-8")
PAIRS = (FIXTURES / "pairs.txt").read_text(encoding="utf-8").splitlines()


def ferry_cases():
    for i, row in enumerate(PAIRS, 1):
        topic, control, changed, verdict, why = row.split("|")
        yield pytest.param(control, "supported", topic, id=f"{i:02}A")
        yield pytest.param(changed, verdict, why, id=f"{i:02}B")


@pytest.mark.parametrize("claim, expected, rationale", list(ferry_cases()))
def test_ferry(claim, expected, rationale):
    result, = check(POLICY, claim)
    assert result.claim == claim
    assert result.verdict == expected, f"{rationale} Checker returned {result.reason}"
    assert result.reason and "\n" not in result.reason
    if expected != "unsupported":
        assert result.evidence
