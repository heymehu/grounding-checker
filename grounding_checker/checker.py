"""Small, deterministic checks for English support policies."""

import re
from collections import Counter
from dataclasses import dataclass
from typing import Literal

from .facts import FACT, MONTH, NUMBER, PRICE, bindings, normalize, within_limit

SUPPORTED_OVERLAP = 0.80
PARTIAL_OVERLAP = 0.40

STOPWORDS = set("""
    a an the and or but of on to for with at by from in within up
    is are was were be been being do does did have has had can could might
    will would may should i we you it they your our their this that there
""".split())
NEGATION = re.compile(r"\b(?:no|not|never|cannot|without)\b|\b[a-z]+n['’]t\b")
DAYS = set("monday tuesday wednesday thursday friday saturday sunday".split())
CONDITION = re.compile(r"\b(except|unless|if|when)\s+([^,;.!?]+)")
OPPOSITES = (
    ("before", "after"), ("mandatory", "optional"), ("required", "optional"),
    ("open", "closed"), ("weekday", "weekend"), ("alone", "accompanied"),
    ("include", "exclude"), ("allowed", "forbidden"),
    ("minimum", "maximum"),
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
    plain: str
    words: set[str]
    facts: Counter[str]
    negated: set[str]


def _stem(word: str) -> str:
    if len(word) > 5 and word.endswith("ed"):
        return word[:-2]
    if len(word) > 4 and word.endswith("ies"):
        return word[:-3] + "y"
    if len(word) > 3 and word.endswith("s") and not word.endswith(("ss", "us", "is", "lens")):
        return word[:-1]
    return word


def _words(prose: str) -> set[str]:
    tokens = re.findall(r"[a-z]+", NEGATION.sub(" ", prose))
    return {_stem(token) for token in tokens if token not in STOPWORDS}


def _value_conflict(claim: str, evidence: str) -> str:
    # Check item-to-recipient or item-to-category pairs even without numbers.
    pattern = r"\b([a-z]+)\s+(?:for|in|per|on)\s+(?:the |a |an )?([a-z]+)\b"
    pairs = set(re.findall(pattern, FACT.sub("#", evidence)))
    for item, recipient in re.findall(pattern, FACT.sub("#", claim)):
        if (item, recipient) not in pairs and any(item == key for key, _ in pairs):
            return f"The policy does not pair {item} with {recipient}."
    items = [(v, _words(label)) for v, label in bindings(evidence)]
    if len(items) < 2:
        return ""
    for amount, name in bindings(claim):
        label = _words(name)
        ranked = sorted(items, key=lambda pair: len(label & pair[1]), reverse=True)
        (value, words), (_, runner_up) = ranked[:2]
        shared = label & words
        if len(shared) == len(label & runner_up):
            continue  # No unique match for this label.
        if normalize(value) != normalize(amount):
            detail = f" for {next(iter(shared))}" if len(shared) == 1 else ""
            return f"The policy gives {value}{detail}. The claim gives {amount}."
    return ""


def _negated_words(prose: str) -> set[str]:
    # A repeated verb can occur on both sides of "but". Only use distinctive words.
    positive, negative = set(), set()
    clauses = (
        r"\bbut\b(?!\s+never\b)|;|,(?=\s*(?:not|never|no)\b)"
        r"|\band\b(?=[^,;]*\b(?:is|are|has|have)\b)"
    )
    for part in re.split(clauses, prose):
        target = negative if NEGATION.search(part) else positive
        target.update(_words(part))
    return negative - positive


def _reversed(claim: str, evidence: str) -> str:
    """Check for terms crossing a shared action or ordering word."""
    # Keep the participant on each side of a verb, including repeated verbs.
    relation = r"\b([a-z]+) ([a-z]+s) (?:the |a |an )?([a-z]+)\b"
    roles = set(re.findall(relation, evidence))
    for actor, verb, obj in re.findall(relation, claim):
        if (actor, verb, obj) in roles:
            continue
        if (obj, verb, actor) in roles:
            return f"The policy says the {obj} {verb}. The claim reverses the roles."
        if any((actor, verb) == (who, action) for who, action, _ in roles) and any(
            (verb, obj) == (action, what) for _, action, what in roles
        ):
            return f"The claim changes what the {actor} {verb}."
    anchors = r"\b(before|after|pay|lend|send|give|sell|offer|transfer|charge|refund)s?\b"
    for match in re.finditer(anchors, evidence):
        anchor = match[1]
        stated = re.search(rf"\b{anchor}s?\b", claim)
        if not stated:
            continue
        left, right = _words(evidence[:match.start()]), _words(evidence[match.end():])
        a, b = _words(claim[:stated.start()]), _words(claim[stated.end():])
        if (a - b) & (right - left) and (b - a) & (left - right):
            return f"The claim reverses the roles or order around '{anchor}'."
    return ""


def _days_covered(text: str) -> set[str]:
    match = re.search(r"\b(?:daily|every day) except (.+)", text)
    if match and _words(match[1]) <= DAYS:
        return DAYS - _words(match[1])
    return set()


def _condition_change(claim: str, evidence: str) -> str:
    conditions = dict(CONDITION.findall(claim))
    for marker, required in CONDITION.findall(evidence):
        days = _words(claim) & DAYS
        if marker == "except" and days and days <= _days_covered(evidence) and not conditions:
            continue
        if marker not in conditions or _words(required) != _words(conditions[marker]):
            return f"The claim drops or changes the '{marker}' condition."
    return ""


def _contradiction(claim: _Sentence, best: _Sentence) -> str:
    # A shared negated object can be the whole claim or one clause of the policy.
    shared = claim.words & best.words
    if claim.negated.isdisjoint(best.negated) and shared & (claim.negated | best.negated):
        return "Negation differs for the matched terms."
    a, b = claim.plain, best.plain
    for left, right in ((claim.words, best.words), (best.words, claim.words)):
        for first, second in OPPOSITES:
            if _stem(first) in left - right and _stem(second) in right - left:
                return f"'{first}' and '{second}' conflict."
        if any("un" + word in right - left for word in left - right):
            return "The claim reverses a qualification in the policy."
    stated = re.findall(r"\b(?:and|or)\b", a)
    required = re.findall(r"\b(?:and|or)\b", b)
    if stated and required and stated != required and set(stated + required) == {"and", "or"}:
        return "The claim switches between a requirement and a choice."
    if " and either " in b and " and either " in a:
        if _words(b.split(" and either ")[0]) != _words(a.split(" and either ")[0]):
            return "The claim changes which item is mandatory."
    for first, second in ((a, b), (b, a)):
        if " until " in first and " from " in second and " until " not in second:
            return "The claim switches a start time and an end time."
    if " from " in b and " from " in a:
        # A route can include a common suffix such as 'Pier' at both ends.
        origin, _, dest = FACT.sub(" ", b).partition(" from ")[2].partition(" to ")
        start, _, end = FACT.sub(" ", a).partition(" from ")[2].partition(" to ")
        from_words, to_words = _words(origin), _words(dest)
        if _words(start) & (to_words - from_words) and _words(end) & (from_words - to_words):
            return "The origin and destination are reversed."
    if "only" in best.words and (claim.words - best.words) & {"everyone", "anyone", "all"}:
        return "The policy restricts eligibility."
    restricted = b.startswith("only ") or b.rstrip(".!?").endswith(" only")
    if restricted and best.words - claim.words - {"only"}:
        return "The claim drops a qualification from an exclusive rule."
    if "free" in claim.words - best.words and PRICE.search(b):
        return "The policy lists a price for this item."
    for strict, number in re.findall(rf"\b(over|under|above|below) ({NUMBER})\b", b):
        if number in claim.facts and f"{strict} {number}" not in a:
            return f"The policy excludes the boundary of {number}."
    bounds = (("at most|up to", "more than|at least"), ("at least", "less than|at most"))
    for limit, opposite in bounds:
        bound = re.search(rf"\b(?:{limit})\s+({NUMBER})\b", b)
        stated = re.search(rf"\b(?:{opposite})\s+({NUMBER})\b", a)
        if bound and stated and bound[1] == stated[1]:
            return "The claim crosses the policy limit."
    return _condition_change(a, b) or _reversed(a, b)


def _analyze(text: str) -> _Sentence:
    lower = " ".join(text.lower().split())
    facts = Counter(normalize(m.group()) for m in FACT.finditer(lower))
    prose = FACT.sub(" ", lower)
    words = _words(prose)
    price = PRICE.search(lower)
    if price and normalize(price[1])[1:] == "0":
        words.add("free")
    return _Sentence(text, lower, words, facts, _negated_words(prose))


def _sentences(text: str) -> list[_Sentence]:
    # Protect abbreviated months followed by a day or year during splitting.
    protected = re.sub(rf"\b({MONTH})\.(?=[ \t]+\d)", r"\1\0", text, flags=re.I)
    parts = re.split(r"(?<=[.!?])\s+|[\r\n]+", protected)
    parts = [p.replace("\0", ".") for p in parts]
    return [_analyze(part.strip()) for part in parts if part.strip()]


def _judge(claim: _Sentence, policy: list[_Sentence]) -> Result:
    ordered = [_stem(w) for w in re.findall(r"[a-z]+", claim.plain) if w not in STOPWORDS]

    def rank(sentence: _Sentence):
        # Earlier claim terms often identify the subject. Use them to break ties.
        return (
            len(claim.words & sentence.words),
            len(claim.facts & sentence.facts),
            -len(sentence.words),
            tuple(w in sentence.words for w in ordered),
        )

    best = max(policy, key=rank, default=None)
    if best is None or claim.words.isdisjoint(best.words):
        return Result(claim.text, "unsupported", "", "No shared content words.")

    covered = best.words | _days_covered(best.plain)
    shared = len(claim.words & covered)
    overlap = shared / len(claim.words)
    coverage = f"{shared}/{len(claim.words)} content words match."
    if overlap < PARTIAL_OVERLAP:
        return Result(claim.text, "unsupported", best.text, "Weak overlap. " + coverage)
    contradiction = _contradiction(claim, best)
    if contradiction:
        return Result(claim.text, "unsupported", best.text, contradiction)

    conflict = _value_conflict(claim.plain, best.plain)
    if conflict:
        return Result(claim.text, "partial", best.text, conflict)
    limit = within_limit(claim.plain, best.plain)
    if limit is False:
        return Result(claim.text, "unsupported", best.text, "The quantity is outside the stated limit.")
    missing = sorted(claim.facts - best.facts)
    if limit and claim.facts.total() == 1:
        missing = []  # A qualifying quantity need not equal the threshold.
    if missing:
        if best.facts[missing[0]]:
            reason = f"The claim repeats {missing[0]} more times than the evidence does."
            return Result(claim.text, "partial", best.text, reason)
        reason = "Evidence lacks " + ", ".join(missing) + "."
        matched = sorted(claim.facts & best.facts)
        if matched:
            reason += " Matched " + ", ".join(matched) + "."
        return Result(claim.text, "partial", best.text, reason)
    extra = claim.words - covered
    parts = re.split(r"\band\b", claim.plain)
    if extra and len(parts) == 2:
        # Each part must fit one intact piece of evidence, even if the union matches.
        first, second = map(_words, parts)
        for other in policy:
            if other.negated or best.negated or claim.negated or other.facts or best.facts:
                continue
            aligned = ((first <= best.words and second <= other.words)
                       or (first <= other.words and second <= best.words))
            same_start = best.plain.split()[:2] == other.plain.split()[:2]
            if aligned and same_start and best.words | other.words == claim.words:
                evidence = best.text + " " + other.text
                return Result(claim.text, "supported", evidence, "Both items have evidence.")
        return Result(claim.text, "partial", best.text, "The evidence covers only part of the list.")
    commitment = r"\b(?:must|will|shall)\b"
    if re.search(commitment, claim.plain) and not re.search(commitment, best.plain):
        if re.search(r"\b(may|can|might|could)\b", FACT.sub(" ", best.plain)):
            return Result(claim.text, "partial", best.text, "Permission does not imply a promise or duty.")
    if extra - {"get", "receive"}:
        reason = "Evidence lacks " + ", ".join(sorted(extra)) + "."
        return Result(claim.text, "partial", best.text, reason)
    if overlap < SUPPORTED_OVERLAP:
        return Result(claim.text, "partial", best.text, coverage)
    reason = "The quantity meets the stated limit." if limit else coverage
    return Result(claim.text, "supported", best.text, reason)


def check(reference: str, answer: str) -> list[Result]:
    """Return one result per nonempty answer sentence, in order."""
    policy = _sentences(reference)
    return [_judge(claim, policy) for claim in _sentences(answer)]
