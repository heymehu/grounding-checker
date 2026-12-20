"""Small, deterministic checks for English support policies."""

import re
from dataclasses import dataclass
from typing import Literal

SUPPORTED_OVERLAP = 0.80
PARTIAL_OVERLAP = 0.40

STOPWORDS = set("""
    a an the and or but of on to for with at by from in within up
    is are was were be been being do does did have has had can could
    will would may should i we you it they your our their this that
""".split())
NEGATION = re.compile(r"\b(?:no|not|never|cannot|without)\b|\b[a-z]+n['’]t\b")
MONTHS = (
    "january february march april may june july august september october november december"
).split()
MONTH = "(?:" + "|".join(MONTHS) + ")"
NUMBER = r"\d+(?:,\d{3})*(?:\.\d+)?"
MONEY = rf"[$£€]\s*{NUMBER}"
# Match whole facts first so that $30 cannot stand in for 30 days.
FACT = re.compile(
    rf"\b{MONTH}\s+\d{{1,2}}(?:,?\s+\d{{4}})?\b"
    rf"|\b\d{{1,2}}\s+{MONTH}(?:\s+\d{{4}})?\b"
    r"|\b\d{1,4}[-/]\d{1,2}[-/]\d{1,4}\b"
    rf"|{MONEY}"
    rf"|{NUMBER}[\s-]+(?:business\s+)?(?:minute|hour|day|week|month|year)s?\b"
    rf"|{NUMBER}%?",
    re.IGNORECASE,
)


@dataclass(frozen=True)
class Result:
    claim: str
    verdict: Literal["supported", "unsupported", "partial"]
    evidence: str
    reason: str


@dataclass
class _Sentence:
    text: str
    words: set[str]
    facts: set[str]
    negated: bool


def _stem(word: str) -> str:
    if len(word) > 5 and word.endswith("ed"):
        return word[:-2]
    if len(word) > 4 and word.endswith("ies"):
        return word[:-3] + "y"
    if len(word) > 3 and word.endswith("s") and not word.endswith(("ss", "us", "is")):
        return word[:-1]
    return word


def _normalize_fact(value: str) -> str:
    value = re.sub(r"\s+", " ", value)
    if value[0] in "$£€":
        amount = value[1:].strip().replace(",", "")
        if "." in amount:
            amount = amount.rstrip("0").rstrip(".")
        return value[0] + amount
    # Keep ambiguous numeric dates literal. Year-first dates have a clear order.
    if re.fullmatch(r"\d{4}[-/]\d{1,2}[-/]\d{1,2}", value):
        year, month, day = re.split(r"[-/]", value)
        return f"{year}-{int(month):02d}-{int(day):02d}"
    # Full English month names are unambiguous in either order.
    parts = value.replace(",", "").split()
    if len(parts) >= 2 and (parts[0] in MONTHS or parts[1] in MONTHS):
        month, day = parts[:2]
        if day in MONTHS:
            month, day = day, month
        year = parts[2] + "-" if len(parts) == 3 else ""
        return f"{year}{MONTHS.index(month) + 1:02d}-{int(day):02d}"
    return value


def _words(prose: str) -> set[str]:
    tokens = re.findall(r"[a-z]+", NEGATION.sub(" ", prose))
    return {_stem(token) for token in tokens if token not in STOPWORDS}


def _prices(text: str) -> list[tuple[str, set[str]]]:
    """Pair each price with local words in simple lists of charges."""
    prices = []
    for item in re.split(r"\b(?:and|or|plus)\b|[;&]|,(?!\d)", text.lower()):
        matches = list(re.finditer(MONEY, item))
        if len(matches) != 1:
            continue
        match = matches[0]
        # Handle both "$10 deposit" and "deposit is $10".
        label = _words(item[match.end():]) or _words(item[:match.start()])
        if label:
            prices.append((_normalize_fact(match.group()), label))
    return prices


def _price_conflict(claim: str, evidence: str) -> str:
    prices = _prices(evidence)
    if len(prices) < 2:
        return ""
    for amount, label in _prices(claim):
        ranked = sorted(prices, key=lambda pair: len(label & pair[1]), reverse=True)
        price, words = ranked[0]
        shared = label & words
        if len(shared) == len(label & ranked[1][1]):
            continue  # No unique match for this label.
        if price != amount:
            item = " ".join(sorted(shared))
            return f"The {item} is {price} in the policy and {amount} in the claim."
    return ""


def _analyze(text: str) -> _Sentence:
    lower = text.lower()
    facts = {_normalize_fact(m.group()) for m in FACT.finditer(lower)}
    prose = FACT.sub(" ", lower)
    negated = bool(NEGATION.search(prose))
    return _Sentence(text, _words(prose), facts, negated)


def _sentences(text: str) -> list[_Sentence]:
    parts = re.split(r"(?<=[.!?])\s+|[\r\n]+", text)
    return [_analyze(part.strip()) for part in parts if part.strip()]


def _judge(claim: _Sentence, policy: list[_Sentence]) -> Result:
    def rank(sentence: _Sentence) -> tuple[int, int, int]:
        # Prefer matching facts, then a more focused sentence, on a word tie.
        return (
            len(claim.words & sentence.words),
            len(claim.facts & sentence.facts),
            -len(sentence.words),
        )

    best = max(policy, key=rank, default=None)
    if best is None or claim.words.isdisjoint(best.words):
        return Result(claim.text, "unsupported", "", "No shared content words.")

    shared = len(claim.words & best.words)
    overlap = shared / len(claim.words)
    coverage = f"{shared}/{len(claim.words)} content words match."
    if overlap < PARTIAL_OVERLAP:
        return Result(claim.text, "unsupported", best.text, "Weak overlap. " + coverage)
    if claim.negated != best.negated:
        return Result(claim.text, "unsupported", best.text, "Negation differs.")

    conflict = _price_conflict(claim.text, best.text)
    if conflict:
        return Result(claim.text, "partial", best.text, conflict)
    missing = sorted(claim.facts - best.facts)
    if missing:
        reason = "Evidence lacks " + ", ".join(missing) + "."
        matched = sorted(claim.facts & best.facts)
        if matched:
            reason += " Matched " + ", ".join(matched) + "."
        return Result(claim.text, "partial", best.text, reason)
    if overlap < SUPPORTED_OVERLAP:
        return Result(claim.text, "partial", best.text, coverage)
    return Result(claim.text, "supported", best.text, coverage)


def check(reference: str, answer: str) -> list[Result]:
    """Return one result per nonempty answer sentence, in order."""
    policy = _sentences(reference)
    return [_judge(claim, policy) for claim in _sentences(answer)]
