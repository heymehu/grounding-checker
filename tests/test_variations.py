"""Follow-up probes with parcel service rules independent of the ferry policy."""
from pathlib import Path

import pytest

from grounding_checker import check

FESTIVAL = Path(__file__).parent / "festival"
FESTIVAL_POLICY = (FESTIVAL / "policy.txt").read_text(encoding="utf-8")
FESTIVAL_CASES = (FESTIVAL / "cases.txt").read_text(encoding="utf-8").splitlines()


@pytest.mark.parametrize("row", FESTIVAL_CASES)
def test_festival(row):
    expected, claim = row.split("|")
    result, = check(FESTIVAL_POLICY, claim)
    assert result.claim == claim
    assert result.verdict == expected, result


@pytest.mark.parametrize("reference, claim, expected", [
    ("Present a label or a code.", "Present a label and a code.", "unsupported"),
    ("Present a label and a code.", "Present a label OR a code.", "unsupported"),
    ("Collection runs daily except Friday.", "Collection runs on Friday.", "unsupported"),
    ("Collection runs daily except Friday.", "Collection runs on Monday.", "supported"),
    ("If the sender agrees, we release parcels.", "We release parcels.", "unsupported"),
    ("If the sender agrees, we release parcels.",
     "We release parcels if the sender agrees.", "supported"),
    ("We release parcels if the sender agrees.",
     "We release parcels unless the sender agrees.", "unsupported"),
    ("Only registered couriers collect parcels.", "Couriers collect parcels.", "unsupported"),
    ("Only registered couriers collect parcels.", "Registered couriers collect parcels.", "supported"),
    ("We accept bags, not boxes.", "We do not accept boxes.", "supported"),
    ("We accept bags, not boxes.", "We accept boxes.", "unsupported"),
    ("We accept bags, not boxes.", "We accept boxes, not bags.", "unsupported"),
    ("The courier pays the shop.", "The shop pays the courier.", "unsupported"),
    ("The shop charges the driver.", "The driver charges the shop.", "unsupported"),
    ("We pack goods before inspection.", "We pack goods after inspection.", "unsupported"),
    ("Mail travels from East Gate to West Gate.",
     "Mail travels from West Gate to East Gate.", "unsupported"),
    ("Parcels weigh up to 8 kilograms.", "Parcels weigh up to 8 kg.", "supported"),
    ("Parcels weigh up to 8 kilograms.", "Parcels weigh up to 8 pounds.", "partial"),
    ("Delivery costs $6 per parcel.", "Delivery costs $6 per crate.", "partial"),
    ("Loading starts at 12:05 am.", "Loading starts at 00:05.", "supported"),
    ("Loading starts at 12:05 pm.", "Loading starts at 00:05.", "partial"),
    ("The desk opens at 08:10 and closes at 18:20.",
     "The desk opens at 08:20 and closes at 18:10.", "partial"),
    ("Pickup starts on May 2, 2031 and ends on May 7, 2031.",
     "Pickup starts on 2 May 2031 and ends on 7 May 2031.", "supported"),
    ("We ship bags to Rome. We ship boxes to Paris.",
     "We ship bags to Paris and boxes to Rome.", "partial"),
    ("We ship bags to Rome. We ship boxes to Paris.",
     "We ship boxes to Paris and bags to Rome.", "supported"),
    ("We ship boxes. We do not ship boxes by air.",
     "We do not ship boxes by air.", "supported"),
    ("We include packing for local orders.", "We include packing for local orders worldwide.", "partial"),
    ("Couriers may deliver packages.", "Couriers must deliver packages.", "partial"),
])
def test_parcel_rules(reference, claim, expected):
    result, = check(reference, claim)
    assert result.verdict == expected, result


@pytest.mark.parametrize("folder", ["studio", "ferry"])
def test_batch_variations(folder):
    """Keep wording, spacing, and document order separate from verdicts."""
    base = Path(__file__).parent / folder
    reference = (base / "policy.txt").read_text(encoding="utf-8")
    answer = (base / "answer.txt").read_text(encoding="utf-8")
    if folder == "ferry":
        pairs = (base / "pairs.txt").read_text(encoding="utf-8").splitlines()
        expected = [v for row in pairs for v in ("supported", row.split("|")[3])]
    else:
        cases = (base / "cases.txt").read_text(encoding="utf-8").splitlines()
        expected = [row.split("|")[0] for row in cases]
    for policy, claims in [
        ("\n".join(reversed(reference.splitlines())), answer),
        (reference, answer.upper()),
        (reference, answer.replace(" ", "  ")),
    ]:
        results = check(policy, claims)
        assert [r.verdict for r in results] == expected
        assert [r.claim for r in results] == claims.splitlines()
    assert [r.verdict for r in check(reference, reference)] == [
        "supported" for _ in reference.splitlines()
    ]
