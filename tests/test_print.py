"""Paired claims from the independent print shop audit."""
from pathlib import Path

import pytest

from grounding_checker import check

ROOT = Path(__file__).parent / "print"
POLICY = (ROOT / "policy.txt").read_text(encoding="utf-8")
PAIRS = (ROOT / "pairs.txt").read_text(encoding="utf-8").splitlines()


def print_cases():
    for i, row in enumerate(PAIRS, 1):
        topic, control, changed, expected, why = row.split("|")
        yield pytest.param(control, "supported", topic, id=f"{i:02}A")
        yield pytest.param(changed, expected, why, id=f"{i:02}B")


@pytest.mark.parametrize("claim, expected, why", list(print_cases()))
def test_print_policy(claim, expected, why):
    result, = check(POLICY, claim)
    assert result.verdict == expected, f"{why} Checker returned {result.reason}"
    assert result.claim == claim and result.evidence
    assert result.reason and "\n" not in result.reason


@pytest.mark.parametrize("claim, expected", [
    ("A print order requires a cover file and either a manuscript or a cover template.", "unsupported"),
    ("A print order requires a manuscript and either a cover template or a cover file.", "supported"),
    ("Orders of 99 copies qualify for free shipping.", "unsupported"),
    ("Orders of 101 copies qualify for free shipping.", "supported"),
    ("Orders of 100 copies or more qualify for free shipping.", "unsupported"),
    ("The author owns the text, while the publisher owns the artwork.", "supported"),
    ("Customers might receive a replacement for damaged books.", "supported"),
    ("The printer accepts files from 17:00 to 09:00.", "partial"),
    ("Folded brochures measure 20 cm by 20 cm.", "partial"),
    ("The second proof costs $6.00.", "supported"),
])
def test_print_variations(claim, expected):
    result, = check(POLICY, claim)
    assert result.verdict == expected, result


@pytest.mark.parametrize("reference, claim, expected", [
    ("Orders under 30 copies ship free.", "Orders of 30 copies ship free.", "unsupported"),
    ("Orders under 30 copies ship free.", "Orders of 29 copies ship free.", "supported"),
    ("We will open on May 3, 2030.", "We will open on May 3, 2030.", "supported"),
    ("We will print the proof if you approve it.", "We will print the proof if you approve it.", "supported"),
    ("The invoice costs $0.50.", "The invoice is free.", "unsupported"),
    ("The invoice costs $0.", "The invoice is free.", "supported"),
    ("The desk accepts orders from noon.", "The desk accepts orders until noon.", "unsupported"),
    ("The van travels from Hill Road to Lake Road at 4 pm.",
     "The van travels from Lake Road to Hill Road at 4 pm.", "unsupported"),
])
def test_related_rules(reference, claim, expected):
    result, = check(reference, claim)
    assert result.verdict == expected, result
