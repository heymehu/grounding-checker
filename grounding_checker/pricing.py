"""Verify simple totals against one unqualified monthly price."""

import re
from decimal import Decimal, localcontext

from .extract import Statement
from .facts import MONEY, normalize

PRICE_LINE = re.compile(rf"([a-z -]+?) costs? ({MONEY})\s*(.*?)[.!?]?")
MONTHLY = {"per month", "each month", "a month", "monthly", "/month", "/ month"}
YEARLY = {"per year", "a year", "yearly", "annually", "/year", "/ year"}
ADJUSTMENT = re.compile(
    r"\b(fees?|discounts?|tax(?:es)?|surcharges?|free|waiv\w*|rebates?|"
    r"promotions?|introductory|extra|annual|yearly|minimum|deposits?|"
    r"rates?|prices?|increases?|doubles?|rises?|savings?|off)\b"
)


def _months(period):
    if period in MONTHLY:
        return 1
    if period in YEARLY:
        return 12
    duration = re.fullmatch(r"for (a|an|\d+) (month|year)s?", period)
    if not duration or len(duration[1]) > 9:
        return 0
    count = 1 if duration[1] in {"a", "an"} else int(duration[1])
    return count * (12 if duration[2] == "year" else 1)


def _item(line):
    return re.sub(r"^(a|an|the) ", "", line[1])


def billing_key(statement: Statement):
    """Prefer an explicit price for this item and period over a projection."""
    line = PRICE_LINE.fullmatch(statement.plain)
    if line and (months := _months(line[3])):
        return _item(line), months
    return None


def monthly_total(claim: Statement, best: Statement, policy: list[Statement]):
    """Return a verdict and calculation, or defer to ordinary fact matching."""
    rate = PRICE_LINE.fullmatch(best.plain)
    if not rate or not _months(rate[3]) or len(best.facts) != 1:
        return None
    fact = best.facts[0]
    if fact.negated or fact.conditions or fact.modal or fact.action != "cost":
        return None
    stated = PRICE_LINE.fullmatch(claim.plain)
    if not stated or _item(stated) != _item(rate):
        return None
    months = _months(stated[3])
    if not months:
        return "partial", "The claim does not give a comparable billing period."
    price, total = normalize(rate[2]), normalize(stated[2])
    if rate[3] not in MONTHLY:
        if months != _months(rate[3]):
            return "partial", "The stated price covers a different period."
        verdict = "supported" if price == total else "partial"
        return verdict, f"The policy lists {price} for {months} months."
    if months > 1:
        for sentence in policy:
            if sentence is best:
                continue
            other = PRICE_LINE.fullmatch(sentence.plain)
            if other and _item(other) != _item(rate):
                continue
            if ADJUSTMENT.search(sentence.plain) or (other and other.groups()[1:] != rate.groups()[1:]):
                return "partial", "Another price or adjustment makes the total uncertain."
    if price[0] != total[0]:
        return "partial", "The monthly rate uses a different currency."
    with localcontext() as ctx:
        ctx.prec = len(price) + len(str(months))
        expected = Decimal(price[1:]) * months
    reason = f"{price} per month for {months} month{'s' if months != 1 else ''} gives {price[0]}{expected}."
    return ("supported" if expected == Decimal(total[1:]) else "partial"), reason
