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
MONTH = (
    r"(?:january|february|march|april|may|june|july|august|"
    r"september|october|november|december)"
)
NUMBER = r"\d+(?:,\d{3})*(?:\.\d+)?"
# Match whole facts first so that $30 cannot stand in for 30 days.
FACT = re.compile(
    rf"\b{MONTH}\s+\d{{1,2}}(?:,?\s+\d{{4}})?\b"
    rf"|\b\d{{1,2}}\s+{MONTH}(?:\s+\d{{4}})?\b"
    r"|\b\d{1,4}[-/]\d{1,2}[-/]\d{1,4}\b"
    rf"|[$£€]\s*{NUMBER}"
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
    return value


def _analyze(text: str) -> _Sentence:
    lower = text.lower()
    facts = {_normalize_fact(m.group()) for m in FACT.finditer(lower)}
    prose = FACT.sub(" ", lower)
    negated = bool(NEGATION.search(prose))
    tokens = re.findall(r"[a-z]+", NEGATION.sub(" ", prose))
    words = {_stem(token) for token in tokens if token not in STOPWORDS}
    return _Sentence(text, words, facts, negated)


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
