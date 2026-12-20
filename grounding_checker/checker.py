"""Small, deterministic checks for English support policies."""

import re
from dataclasses import dataclass
from typing import Literal

SUPPORTED_OVERLAP = 0.80
PARTIAL_OVERLAP = 0.40

STOPWORDS = set("""
    a an the and or but of on to for with at by from in within up
    is are was were be been being do does did have has had can could
    will would may should i we you it they your our their this that there
""".split())
NEGATION = re.compile(r"\b(?:no|not|never|cannot|without)\b|\b[a-z]+n['’]t\b")
MONTHS = (
    "january february march april may june july august september october november december"
).split()
MONTH_NUM = {name: i for i, month in enumerate(MONTHS, 1) for name in (month, month[:3])}
MONTH = "(?:" + "|".join(MONTH_NUM) + ")"
MINUTES = {"minute": 1, "hour": 60, "day": 1440, "week": 10080}
NUMBER = r"\d+(?:,\d{3})*(?:\.\d+)?"
MONEY = rf"[$£€]\s*{NUMBER}"
# Match whole facts first so that $30 cannot stand in for 30 days.
FACT = re.compile(
    rf"\b{MONTH}\.?\s+\d{{1,2}}(?:,?\s+\d{{4}})?\b"
    rf"|\b\d{{1,2}}\s+{MONTH}(?:\.?\s+\d{{4}})?\b"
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
    negated: set[str]


def _stem(word: str) -> str:
    if len(word) > 5 and word.endswith("ed"):
        return word[:-2]
    if len(word) > 4 and word.endswith("ies"):
        return word[:-3] + "y"
    if len(word) > 3 and word.endswith("s") and not word.endswith(("ss", "us", "is", "lens")):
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
    # Express whole elapsed durations in the largest exact unit.
    duration = re.fullmatch(r"(\d+)[ -](minute|hour|day|week)s?", value)
    if duration:
        minutes = int(duration[1]) * MINUTES[duration[2]]
        for unit, size in reversed(MINUTES.items()):
            if minutes % size == 0:
                count = minutes // size
                return f"{count} {unit}" + ("" if count == 1 else "s")
    parts = value.replace(",", "").replace(".", "").split()
    if len(parts) >= 2 and (parts[0] in MONTH_NUM or parts[1] in MONTH_NUM):
        month, day = parts[:2]
        if day in MONTH_NUM:
            month, day = day, month
        year = parts[2] + "-" if len(parts) == 3 else ""
        return f"{year}{MONTH_NUM[month]:02d}-{int(day):02d}"
    return value


def _words(prose: str) -> set[str]:
    tokens = re.findall(r"[a-z]+", NEGATION.sub(" ", prose))
    return {_stem(token) for token in tokens if token not in STOPWORDS}


QUALIFIERS = _words("overnight immediate today tomorrow always guaranteed unlimited instant")


def _bindings(text: str) -> list[tuple[str, set[str]]]:
    """Keep values attached to list items and the endpoints of a change."""
    bindings = []
    for item in re.split(r"\b(?:and|or|plus)\b|[;&]|,(?!\d)", text.lower()):
        matches = list(FACT.finditer(item))
        if len(matches) == 1:
            match = matches[0]
            before = item[:match.start()].strip()
            # In "lends cameras for 2 days", use the noun just before "for".
            if before.endswith(" for"):
                before = before[:-4].split()[-1]
            label = _words(item[match.end():]) or _words(before)
            if label:
                bindings.append((match.group(), label))
        elif len(matches) >= 2:
            first, second = matches[:2]
            between = item[first.end():second.start()].strip()
            if item[:first.start()].rstrip().endswith("from") and between == "to":
                bindings.append((first.group(), {"starting value"}))
                bindings.append((second.group(), {"ending value"}))
    return bindings


def _value_conflict(claim: str, evidence: str) -> str:
    bindings = _bindings(evidence)
    if len(bindings) < 2:
        return ""
    for amount, label in _bindings(claim):
        ranked = sorted(bindings, key=lambda pair: len(label & pair[1]), reverse=True)
        (value, words), (_, runner_up) = ranked[:2]
        shared = label & words
        if len(shared) == len(label & runner_up):
            continue  # No unique match for this label.
        if _normalize_fact(value) != _normalize_fact(amount):
            item = " ".join(sorted(shared))
            return f"The policy gives {value} for {item}. The claim gives {amount}."
    return ""


def _negated_words(prose: str) -> set[str]:
    # A repeated verb can occur on both sides of "but". Only use distinctive words.
    positive, negative = set(), set()
    for part in re.split(r"\bbut\b(?!\s+never\b)|;", prose):
        target = negative if NEGATION.search(part) else positive
        target.update(_words(part))
    return negative - positive


def _transfer(text: str) -> tuple[set[str], str, set[str]] | None:
    match = re.search(r"\b(lend|send|give|sell|offer|transfer)s?\b.*?\bto\b", text.lower())
    if match:
        return _words(text.lower()[:match.start()]), match[1], _words(text.lower()[match.end():])
    return None


def _contradiction(claim: _Sentence, best: _Sentence) -> str:
    # A shared negated object can be the whole claim or one clause of the policy.
    shared = claim.words & best.words
    if claim.negated.isdisjoint(best.negated) and shared & (claim.negated | best.negated):
        return "Negation differs for the matched terms."
    for left, right in ((claim.words, best.words), (best.words, claim.words)):
        if "before" in left - right and "after" in right - left:
            return "Before and after reverse the deadline."
        if any("un" + word in right - left for word in left - right):
            return "The claim reverses a qualification in the policy."
    offered, required = _transfer(claim.text), _transfer(best.text)
    if offered and required:
        sender, action, recipient = offered
        source, verb, target = required
        if action == verb and sender & target and recipient & source and sender.isdisjoint(source):
            return "The sender and recipient are reversed."
    if "only" in best.words and (claim.words - best.words) & {"everyone", "anyone", "all"}:
        return "The policy restricts eligibility."
    for limit, opposite in (("at most", "more than"), ("at least", "less than")):
        bound = re.search(rf"\b{limit}\s+({NUMBER})\b", best.text.lower())
        stated = re.search(rf"\b{opposite}\s+({NUMBER})\b", claim.text.lower())
        if bound and stated and bound[1] == stated[1]:
            return "The claim crosses the policy limit."
    return ""


def _analyze(text: str) -> _Sentence:
    lower = text.lower()
    facts = {_normalize_fact(m.group()) for m in FACT.finditer(lower)}
    prose = FACT.sub(" ", lower)
    return _Sentence(text, _words(prose), facts, _negated_words(prose))


def _sentences(text: str) -> list[_Sentence]:
    # Protect abbreviated months followed by a day or year during splitting.
    protected = re.sub(rf"\b({MONTH})\.(?=[ \t]+\d)", r"\1\0", text, flags=re.I)
    parts = re.split(r"(?<=[.!?])\s+|[\r\n]+", protected)
    parts = [p.replace("\0", ".") for p in parts]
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
    contradiction = _contradiction(claim, best)
    if contradiction:
        return Result(claim.text, "unsupported", best.text, contradiction)

    conflict = _value_conflict(claim.text, best.text)
    if conflict:
        return Result(claim.text, "partial", best.text, conflict)
    missing = sorted(claim.facts - best.facts)
    if missing:
        reason = "Evidence lacks " + ", ".join(missing) + "."
        matched = sorted(claim.facts & best.facts)
        if matched:
            reason += " Matched " + ", ".join(matched) + "."
        return Result(claim.text, "partial", best.text, reason)
    extra = claim.words - best.words
    if extra and re.search(r"\band\b", claim.text, re.I):
        # Join simple lists only when both pieces share context and cover the claim.
        for other in policy:
            if other.negated or best.negated or claim.negated or other.facts or best.facts:
                continue
            if len(best.words & other.words) >= 2 and best.words | other.words == claim.words:
                evidence = best.text + " " + other.text
                return Result(claim.text, "supported", evidence, "Both items have evidence.")
        return Result(claim.text, "partial", best.text, "The evidence covers only part of the list.")
    if extra & QUALIFIERS or any(w.endswith("ly") for w in extra):
        return Result(claim.text, "partial", best.text, "The claim adds an unverified qualifier.")
    if overlap < SUPPORTED_OVERLAP:
        return Result(claim.text, "partial", best.text, coverage)
    return Result(claim.text, "supported", best.text, coverage)


def check(reference: str, answer: str) -> list[Result]:
    """Return one result per nonempty answer sentence, in order."""
    policy = _sentences(reference)
    return [_judge(claim, policy) for claim in _sentences(answer)]
