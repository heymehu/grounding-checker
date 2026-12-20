"""Parse English policy statements once, retaining the source for citations."""

import re
from collections import Counter
from dataclasses import dataclass

from .facts import FACT, MONTH, PRICE, bindings, normalize, normalize_numbers

STOPWORDS = set("""
    a an the and or but of on to for with at by from in within up
    is are was were be been being do does did have has had can could might
    will would may should i we you it they your our their this that there
""".split())
NEGATION = re.compile(r"\b(?:no|not|never|cannot|without)\b|\b[a-z]+n['’]t\b")
DAYS = set("monday tuesday wednesday thursday friday saturday sunday".split())
CONDITION = re.compile(
    r"\b(except|unless|if|when|only with|provided that|"
    r"with(?= (?:[a-z]+ ){0,2}(?:approval|consent|permission|authorization)\b))"
    r"\s+([^,;.!?]+)"
)
CLAUSE = re.compile(r"\s*(?:,\s*while |; |\bbut\b(?!\s+never)|\band\b|,(?= not ))\s*")
MODAL = re.compile(r"\b(can|may|might|could|must|will|shall)\b")
ALIASES = {
    r"\breimbursement(s?)\b": r"refund\1",
    r"\bask for\b": "request",
    r"\b(?:(?:your|their|my) )?money back\b": "refund",
    r"\b(?:at no charge|free of charge|for free)\b": "free",
    r"\b(?:non[- ]?|not )refundable\b": "not refunded",
    r"\b(?:purchasers|buyers)\b": "customers",
    r"\b(?:booking|bookings)\b": "reservation",
    r"\bgets? (?=(?:(?:a|the|your) )?refunds?\b)": "receive ",
}
# Align a stated refund destination with the recipient of that same refund.
# Keep polarity, modals, conditions and deadlines in the normalized assertion.
REFUND_ROUTE = re.compile(
    r"^(?:the |a |your )?refunds? "
    r"(?P<aux>(?:(?:may|can|might|could|will|must|shall|do|does|never|not) )*)"
    r"(?:(?:go|goes)(?: back)?|(?:are|is|be) (?P<negative>not )?(?:sent|returned|credited)) to "
    r"(?P<recipient>(?:[a-z-]+ ){0,5}?(?:payment method|card|account|wallet))\b"
)
# Explicit action stems keep plural nouns from being interpreted as verbs.
ACTION = re.compile(
    r"\b(accept|allow|approve|assign|borrow|cancel|change|charge|check|clean|close|"
    r"collect|cost|cover|deliver|exchange|expire|give|hand|include|issue|lend|"
    r"offer|open|own|pay|print|provide|receive|refund|renew|replace|request|require|"
    r"bring|enter|exclude|leave|show|take|measure|run|call|start|end|arrive|depart|"
    r"reserve|return|review|sell|send|serve|ship|sign|transfer|use|visit)(?:s|ed)?\b"
    r"|\b(supplies|supply|carries|carry|replies|reply|qualify|go)\b"
)


def stem(word):
    if len(word) > 5 and word.endswith("ed"):
        return word[:-2]
    if len(word) > 4 and word.endswith("ies"):
        return word[:-3] + "y"
    if len(word) > 3 and word.endswith("s") and not word.endswith(("ss", "us", "is", "lens")):
        return word[:-1]
    return word


def words(text):
    tokens = re.findall(r"[a-z]+", NEGATION.sub(" ", text))
    return {stem(w) for w in tokens if w not in STOPWORDS}


@dataclass(frozen=True)
class Fact:
    """One assertion with its own participants, polarity, and values."""
    text: str
    subject: str
    action: str
    object: str
    negated: bool
    modal: str
    values: tuple[str, ...]
    conditions: tuple[tuple[str, str], ...]


@dataclass
class Statement:
    text: str
    plain: str
    words: set[str]
    quantities: Counter[str]
    facts: tuple[Fact, ...]
    labels: list[tuple[str, set[str]]]
    negated: set[str]
    context: str = ""

    @property
    def evidence(self):
        return f"{self.context} {self.text}" if self.context else self.text


def _parts(plain):
    # A choice or a shared condition must stay intact.
    if CONDITION.search(plain) or re.search(r"\b(or|respectively|either)\b", plain):
        return [plain]
    return [p.strip(" .,;!?") for p in CLAUSE.split(plain) if p.strip(" .,;!?")]


def _verb(core):
    for match in ACTION.finditer(core):
        prefix = core[:match.start()]
        if core[match.end():].startswith("-") or re.search(r"\b(the|a|an|to) $", prefix):
            continue
        if not prefix and match[0].endswith("s") and re.match(r" (go|are|can|may)\b", core[match.end():]):
            continue
        return match, match[1] or stem(match[2])
    copula = re.search(r"\b(is|are)\b", core)
    if copula:
        return copula, "be"
    # Infer a verb before an article or a plural verb form before a bare noun.
    fallback = r"(?<= )([a-z]+(?= (?:the|a|an) )|[a-z]+s(?= [a-z]+ (?:on|in|for|at|to) ))"
    for match in re.finditer(fallback, core):
        if match[1] not in STOPWORDS:
            return match, stem(match[1])
    return None, ""


def _parse(plain):
    previous = predicate = ""
    for part in _parts(plain):
        core = re.sub(r"^(?:if|when|unless) [^,]+,\s*", "", part)
        core = CONDITION.split(core)[0].strip(" .!?")
        verb, action = _verb(core)
        if not verb and predicate:
            part = predicate + " " + part
            core = predicate + " " + core
            verb, action = _verb(core)
        subject, obj = "", core
        if verb:
            prefix = core[:verb.start()].strip()
            predicate = core[:verb.end()]
            obj = core[verb.end():].strip()
            subject = re.sub(r"\b(can|may|might|must|could|shall|will|do|does|not|are|is)\b", "", prefix).strip()
            if not subject and previous:
                subject = previous
                part = subject + " " + part
                predicate = subject + " " + predicate
            previous = subject
        else:
            action = ""
        prose = FACT.sub(" ", part)
        modal = MODAL.search(prose)
        yield Fact(part, subject, action, obj, bool(NEGATION.search(prose)),
                   modal[0] if modal else "", tuple(normalize(v) for v in FACT.findall(part)),
                   tuple(CONDITION.findall(part)))


def analyze(text):
    plain = normalize_numbers(" ".join(text.lower().split()))
    for pattern, replacement in ALIASES.items():
        plain = re.sub(pattern, replacement, plain)
    plain = REFUND_ROUTE.sub(r"\g<recipient> \g<aux>\g<negative>receive refunds", plain)
    facts = tuple(_parse(plain))
    quantities = Counter(normalize(m[0]) for m in FACT.finditer(plain))
    terms = words(FACT.sub(" ", plain))
    price = PRICE.search(plain)
    if price and normalize(price[1])[1:] == "0":
        terms.add("free")
    positive, negative = set(), set()
    # Contrast words shared by both clauses cannot identify the negative item.
    clauses = (r"\bbut\b(?!\s+never\b)|;|,(?=\s*(?:not|never|no)\b)"
               r"|\band\b(?=[^,;]*\b(?:is|are|has|have)\b)")
    for part in re.split(clauses, FACT.sub(" ", plain)):
        target = negative if NEGATION.search(part) else positive
        target.update(words(part))
    return Statement(text, plain, terms, quantities, facts,
                     [(v, words(label)) for v, label in bindings(plain)], negative - positive)


def _antecedent(previous: Statement, pronoun: str) -> str:
    """Use a single local subject, declining a competing object or clause."""
    if len(previous.facts) != 1:
        return ""
    fact, = previous.facts
    subject = fact.subject
    if not words(subject) or fact.conditions or re.search(r"\b(and|or|with|of)\b", subject):
        return ""
    modifiers = {"after", "before", "per", "month", "monthly", "noon", "midnight"}
    other = words(FACT.sub(" ", fact.object)) - DAYS - modifiers
    if other or not re.fullmatch(r"[a-z -]+", subject):
        return ""
    plural = subject.endswith("s") and not subject.endswith(("ss", "us", "is"))
    return subject if plural == (pronoun in {"they", "their"}) else ""


def sentences(text):
    protected = re.sub(rf"\b({MONTH})\.(?=[ \t]+\d)", r"\1\0", text, flags=re.I)
    parts = re.split(r"(?<=[.!?])\s+|[\r\n]+", protected)
    statements = []
    for part in parts:
        original = part.replace("\0", ".").strip()
        if not original:
            continue
        pronoun = re.match(r"(?i)(it|its|they|their)\b", original)
        if pronoun and statements:
            previous = statements[-1]
            subject = _antecedent(previous, pronoun[1].lower())
            if subject:
                resolved = analyze(subject + original[pronoun.end():])
                resolved.text = original
                resolved.context = previous.evidence
                statements.append(resolved)
                continue
        statements.append(analyze(original))
    return statements


def extract_facts(text: str) -> list[Fact]:
    """Return the inspectable assertions parsed from a policy or answer."""
    return [fact for statement in sentences(text) for fact in statement.facts]
