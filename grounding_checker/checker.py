"""Small, deterministic checks for English support policies."""

import re
from dataclasses import dataclass
from typing import Literal

from .extract import DAYS, STOPWORDS, Fact, Statement, analyze, sentences, stem, words
from .facts import DURATION, FACT, NUMBER, PRICE, normalize, within_limit
from .pricing import billing_key, monthly_total

SUPPORTED_OVERLAP = 0.80
PARTIAL_OVERLAP = 0.40

OPPOSITES = (
    ("before", "after"), ("mandatory", "optional"), ("required", "optional"),
    ("open", "closed"), ("weekday", "weekend"), ("alone", "accompanied"),
    ("include", "exclude"), ("allowed", "forbidden"),
    ("minimum", "maximum"),
)
CHOICES = re.compile(r"\b(?:available|offered|provided) (?:in|as) ([a-z]+)(?: or ([a-z]+))?\b")
DEADLINE = re.compile(rf"\b(?:{NUMBER}[ -]+{DURATION} )?(until|within|by|before) ")


@dataclass(frozen=True)
class Result:
    claim: str
    verdict: Literal["supported", "unsupported", "partial"]
    evidence: str
    reason: str


def _align(fact: Fact, statement: Statement) -> Fact | None:
    """Select the actor and item before checking any associated values."""
    candidates = [f for f in statement.facts if f.action == fact.action]
    if not candidates:
        return None
    subject = words(fact.subject)
    item = words(FACT.sub(" ", fact.object)) - DAYS

    def score(other):
        return (len(subject & words(other.subject)),
                len(item & words(FACT.sub(" ", other.object))))

    return max(candidates, key=score)


def _noun_phrase(text: str) -> list[str]:
    """Put modifiers before the head, including 'fees for shipping'."""
    text = FACT.sub(" ", text)  # Quantity mismatches are checked separately.
    phrase = re.split(r"\b(?:from|to|on|of|at|with|within|until|before|in|by|if|when)\b", text)[0]
    item, _, qualifier = phrase.partition(" for ")
    skip = STOPWORDS | {"any", "all", "every", "only", "not", "no", "never", "per"}
    return [w for w in re.findall("[a-z]+", qualifier + " " + item) if w not in skip]


def _broader_scope(fact: Fact, evidence: Fact) -> str:
    # "Fees are not refunded" puts the affected item in the subject position.
    if not fact.action or fact.action != evidence.action:
        return ""
    roles = (
        (fact.subject, evidence.subject),
        (fact.object or fact.subject, evidence.object or evidence.subject),
    )
    for stated, required in roles:
        claim_item = _noun_phrase(stated)
        policy_item = _noun_phrase(required)
        if not claim_item or not policy_item or stem(claim_item[-1]) != stem(policy_item[-1]):
            continue
        claimed = set(map(stem, claim_item))
        if claimed < set(map(stem, policy_item)):
            omitted = [w for w in policy_item if stem(w) not in claimed]
            return "The claim drops the restriction '" + " ".join(omitted) + "'."
    return ""


def _role_conflict(claim: Statement, best: Statement) -> str:
    days = claim.words & DAYS
    for fact in claim.facts:
        match = _align(fact, best)
        if match is None and len(best.facts) == 1:
            match = best.facts[0]
        if match is None:
            continue
        if fact.negated != match.negated and fact.action == match.action:
            return "Negation differs for the matched action."
        scope = _broader_scope(fact, match)
        if scope:
            return scope
        actor, required = words(fact.subject), words(match.subject)
        # Shared head nouns can hide a switch between two different teams.
        if required and (actor - required) & best.words and required - actor:
            return f"The policy assigns '{fact.action}' to a different participant."
        if fact.action and actor & required and len(best.facts) > 1:
            obj = words(fact.object) - DAYS
            if obj and obj.isdisjoint(words(match.object)) and obj <= best.words:
                if any(obj <= words(other.object) and other.subject != match.subject
                       for other in best.facts):
                    return f"The policy assigns a different object to '{fact.action}'."
        conditions = dict(fact.conditions)
        for marker, restriction in match.conditions:
            if marker == "except" and days and days <= _days_covered(best.plain) and not conditions:
                continue
            if marker == "only with" and words(restriction) <= words(fact.text):
                continue
            if marker not in conditions or words(restriction) != words(conditions[marker]):
                return f"The claim drops or changes the '{marker}' requirement."
    return ""


def _deadline(fact: Fact) -> str:
    """Find an eligibility cutoff on this action, excluding delivery estimates."""
    for marker in DEADLINE.finditer(fact.text):
        tail = fact.text[marker.end():]
        value = FACT.match(tail)
        first = tail.partition(" ")[0].rstrip(",.!?")
        if marker[1] == "by" and first not in DAYS | {"noon", "midnight"}:
            # Dates and times normalize to forms like 2032-06-12 or 17:00.
            if not value or not re.fullmatch(r"(?:\d{4}-)?\d\d-\d\d|\d\d:\d\d", normalize(value[0])):
                continue  # e.g. "cancel by phone" or "10 cm by 20 cm"
        if marker[1] == "within":
            if not value or not re.fullmatch(rf"{NUMBER}[ -]+{DURATION}", value[0]):
                continue
            if not fact.modal and fact.action in {"reply", "review", "deliver", "send", "receive"}:
                continue
        # Start after any date so a comma in "June 12, 2032" stays intact.
        end = marker.end() + (value.end() if value else 0)
        anchor = re.split(r"[,;]|\b(?:if|when|unless|except|and|but)\b", fact.text[end:], 1)[0]
        return (fact.text[marker.start():end] + anchor).strip(" .!?")
    return ""


def _deadline_key(text: str):
    """Keep the boundary, normalized times and event, even for equivalent units."""
    marker = DEADLINE.match(text)
    values = tuple(normalize(v) for v in FACT.findall(text))
    return marker[1] if marker else "", values, words(FACT.sub(" ", text))


def _value_conflict(claim: Statement, best: Statement) -> str:
    for fact in claim.facts:
        match = _align(fact, best)
        if not match:
            continue
        if match.modal in {"may", "might", "can", "could"} and fact.modal in {"must", "will", "shall"}:
            return "Permission does not imply a promise or duty."
        if match.modal in {"may", "might", "could"} and not fact.modal and match.action == fact.action:
            return "The policy only describes a possibility."
        cutoff = _deadline(match)
        if cutoff and _deadline_key(cutoff) != _deadline_key(_deadline(fact)):
            return f"The claim omits or changes the deadline '{cutoff}'."
        day = words(fact.object) & DAYS
        if day and not day <= words(match.object) and day <= best.words and len(best.facts) > 1:
            return "The day belongs to a different service or item."
        if len(best.facts) > 1 and fact.action and match.values and fact.values:
            if set(fact.values) <= best.quantities.keys() and not set(fact.values) <= set(match.values):
                return f"The policy says '{match.text}'. The claim gives {', '.join(fact.values)}."
    pattern = r"\b([a-z]+)\s+(?:for|in|per|on)\s+(?:the |a |an )?([a-z]+)\b"
    pairs = set(re.findall(pattern, FACT.sub("#", CHOICES.sub("#", best.plain))))
    for item, recipient in re.findall(pattern, FACT.sub("#", CHOICES.sub("#", claim.plain))):
        if (item, recipient) not in pairs and any(item == key for key, _ in pairs):
            return f"The policy does not pair {item} with {recipient}."
    # An inherited subject can make a local label look closer to the wrong
    # value ("the office closes" vs "the office opens"). Prefer a unique action.
    if len(claim.facts) == 1:
        fact = claim.facts[0]
        matches = [f for f in best.facts if fact.action and f.action == fact.action]
        if len(matches) == 1 and fact.values and fact.values == matches[0].values:
            return ""
    if len(best.labels) > 1:
        for amount, label in claim.labels:
            ranked = sorted(best.labels, key=lambda pair: len(label & pair[1]), reverse=True)
            (value, terms), (_, runner_up) = ranked[:2]
            shared = label & terms
            if len(shared) > len(label & runner_up) and normalize(value) != normalize(amount):
                detail = f" for {next(iter(shared))}" if len(shared) == 1 else ""
                return f"The policy gives {value}{detail}. The claim gives {amount}."
    return ""


def _reversed(claim: str, evidence: str) -> str:
    """Check for terms crossing a shared action or ordering word."""
    anchors = r"\b(before|after|pay|lend|send|give|sell|offer|transfer|charge|refund|hand)s?\b"
    for match in re.finditer(anchors, evidence):
        anchor = match[1]
        stated = re.search(rf"\b{anchor}s?\b", claim)
        if not stated:
            continue
        left, right = words(evidence[:match.start()]), words(evidence[match.end():])
        a, b = words(claim[:stated.start()]), words(claim[stated.end():])
        if (a - b) & (right - left) and (b - a) & (left - right):
            return f"The claim reverses the roles or order around '{anchor}'."
    return ""


def _days_covered(text: str) -> set[str]:
    match = re.search(r"\b(?:daily|every day) except (.+)", text)
    if match and words(match[1]) <= DAYS:
        return DAYS - words(match[1])
    return set()


def _contradiction(claim: Statement, best: Statement) -> str:
    # A shared negated object can be the whole claim or one clause of the policy.
    shared = claim.words & best.words
    if claim.negated.isdisjoint(best.negated) and shared & (claim.negated | best.negated):
        return "Negation differs for the matched terms."
    a, b = claim.plain, best.plain
    selected, allowed = CHOICES.search(a), CHOICES.search(b)
    if selected and allowed and allowed[2]:
        if set(selected.groups()) - {None} - set(allowed.groups()):
            return "The requested option is outside the listed choices."
    for left, right in ((claim.words, best.words), (best.words, claim.words)):
        for first, second in OPPOSITES:
            if stem(first) in left - right and stem(second) in right - left:
                return f"'{first}' and '{second}' conflict."
        if any("un" + word in right - left for word in left - right):
            return "The claim reverses a qualification in the policy."
    stated = re.findall(r"\b(?:and|or)\b", a)
    required = re.findall(r"\b(?:and|or)\b", b)
    if stated and required and stated != required and set(stated + required) == {"and", "or"}:
        return "The claim switches between a requirement and a choice."
    if " and either " in b and " and either " in a:
        if words(b.split(" and either ")[0]) != words(a.split(" and either ")[0]):
            return "The claim changes which item is mandatory."
    for first, second in ((a, b), (b, a)):
        if " until " in first and " from " in second and " until " not in second:
            return "The claim switches a start time and an end time."
    if " from " in b and " from " in a:
        # A route can include a common suffix such as 'Pier' at both ends.
        origin, _, dest = FACT.sub(" ", b).partition(" from ")[2].partition(" to ")
        start, _, end = FACT.sub(" ", a).partition(" from ")[2].partition(" to ")
        from_words, to_words = words(origin), words(dest)
        if words(start) & (to_words - from_words) and words(end) & (from_words - to_words):
            return "The origin and destination are reversed."
    if "only" in best.words and (claim.words - best.words) & {"everyone", "anyone", "all"}:
        return "The policy restricts eligibility."
    restricted = b.startswith("only ") or b.rstrip(".!?").endswith(" only")
    if restricted and best.words - claim.words - {"only"}:
        return "The claim drops a qualification from an exclusive rule."
    if "free" in claim.words - best.words and PRICE.search(b):
        return "The policy lists a price for this item."
    for strict, number in re.findall(rf"\b(over|under|above|below) ({NUMBER})\b", b):
        if number in claim.quantities and f"{strict} {number}" not in a:
            return f"The policy excludes the boundary of {number}."
    bounds = (("at most|up to", "more than|at least"), ("at least", "less than|at most"))
    for limit, opposite in bounds:
        bound = re.search(rf"\b(?:{limit})\s+({NUMBER})\b", b)
        stated = re.search(rf"\b(?:{opposite})\s+({NUMBER})\b", a)
        if bound and stated and bound[1] == stated[1]:
            return "The claim crosses the policy limit."
    return _role_conflict(claim, best) or _reversed(a, b)


def _match(claim: Statement, policy: list[Statement]) -> Result:
    ordered = [stem(w) for w in re.findall(r"[a-z]+", claim.plain) if w not in STOPWORDS]
    # A generic "is" must not outweigh a specific subject or quantity.
    actions = {f.action for f in claim.facts if f.action and f.action != "be"}
    billing = billing_key(claim) if "cost" in actions else None

    def rank(sentence: Statement):
        # Earlier claim terms often identify the subject. Use them to break ties.
        return (
            billing is not None and billing_key(sentence) == billing,
            len(claim.words & sentence.words),
            len(actions.intersection(f.action for f in sentence.facts)),
            len(claim.quantities & sentence.quantities),
            -len(sentence.words),
            tuple(w in sentence.words for w in ordered),
        )

    best = max(policy, key=rank, default=None)
    if best is None or claim.words.isdisjoint(best.words):
        return Result(claim.text, "unsupported", "", "No shared content words.")

    covered = best.words | _days_covered(best.plain)
    if "customer" in claim.words and "you" in best.plain.split():
        covered.add("customer")
    shared = len(claim.words & covered)
    overlap = shared / len(claim.words)
    coverage = f"{shared}/{len(claim.words)} content words match."
    if overlap < PARTIAL_OVERLAP:
        return Result(claim.text, "unsupported", best.evidence, "Weak overlap. " + coverage)
    for other in policy:
        if (other.words == best.words and other.quantities == best.quantities
                and other.negated != best.negated and rank(other) == rank(best)):
            evidence = best.evidence + " " + other.evidence
            return Result(claim.text, "partial", evidence, "The policy gives conflicting statements.")
    if any(re.match(r"^(it|its|they|their)\b", s.plain) for s in (claim, best)):
        return Result(claim.text, "partial", best.evidence, "The pronoun has no clear subject.")
    # Check a complete price and period before treating a zero total as "free".
    calculation = monthly_total(claim, best, policy)
    if calculation:
        verdict, reason = calculation
        return Result(claim.text, verdict, best.evidence, reason)
    contradiction = _contradiction(claim, best)
    if contradiction:
        return Result(claim.text, "unsupported", best.evidence, contradiction)

    conflict = _value_conflict(claim, best)
    if conflict:
        return Result(claim.text, "partial", best.evidence, conflict)
    limit = within_limit(claim.plain, best.plain)
    if limit is False:
        return Result(claim.text, "unsupported", best.evidence, "The quantity is outside the stated limit.")
    missing = sorted(claim.quantities - best.quantities)
    if limit and claim.quantities.total() == 1:
        missing = []  # A qualifying quantity need not equal the threshold.
    if missing:
        if best.quantities[missing[0]]:
            reason = f"The claim repeats {missing[0]} more times than the evidence does."
            return Result(claim.text, "partial", best.evidence, reason)
        reason = "Evidence lacks " + ", ".join(missing) + "."
        matched = sorted(claim.quantities & best.quantities)
        if matched:
            reason += " Matched " + ", ".join(matched) + "."
        return Result(claim.text, "partial", best.evidence, reason)
    extra = claim.words - covered
    if extra - {"get", "receive"}:
        reason = "Evidence lacks " + ", ".join(sorted(extra)) + "."
        return Result(claim.text, "partial", best.evidence, reason)
    if overlap < SUPPORTED_OVERLAP:
        return Result(claim.text, "partial", best.evidence, coverage)
    reason = "The quantity meets the stated limit." if limit else coverage
    return Result(claim.text, "supported", best.evidence, reason)


def _judge(claim: Statement, policy: list[Statement]) -> Result:
    """Check coordinated claims separately without losing sentence-wide conflicts."""
    whole = _match(claim, policy)
    if len(claim.facts) < 2 or any(claim.plain == s.plain for s in policy):
        return whole
    parts = [_match(analyze(f.text), policy) for f in claim.facts]
    if all(p.verdict == "supported" for p in parts):
        evidence = list(dict.fromkeys(p.evidence for p in parts))
        if len(evidence) > 1:
            return Result(claim.text, "supported", " ".join(evidence), "Each fact has evidence.")
    if whole.verdict == "supported":
        for part in parts:
            if part.verdict != "supported":
                return Result(claim.text, "partial", whole.evidence, part.reason)
    return whole


def check(reference: str, answer: str) -> list[Result]:
    """Return one result per nonempty answer sentence, in order."""
    policy = sentences(reference)
    return [_judge(claim, policy) for claim in sentences(answer)]


def missing_facts(reference: str, answer: str) -> list[str]:
    """Return the individual policy clauses the answer does not fully cover."""
    evidence = sentences(answer)
    missing = []
    for statement in sentences(reference):
        if _judge(statement, evidence).verdict == "supported":
            continue
        for fact in statement.facts:
            if _judge(analyze(fact.text), evidence).verdict != "supported":
                missing.append(statement.text if len(statement.facts) == 1 else fact.text)
    return missing
