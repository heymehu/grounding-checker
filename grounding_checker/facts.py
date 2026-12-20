"""Recognize, compare, and label quantities independently of topic matching."""

import re
from decimal import Decimal

MONTHS = (
    "january february march april may june july august september october november december"
).split()
MONTH_NUM = {name: i for i, month in enumerate(MONTHS, 1) for name in (month, month[:3])}
MONTH = "(?:" + "|".join(MONTH_NUM) + ")"
MINUTES = {"minute": 1, "hour": 60, "day": 1440, "week": 10080}
NUMBER = r"\d+(?:,\d{3})*(?:\.\d+)?"
MONEY = rf"[$£€]\s*{NUMBER}"
PRICE = re.compile(rf"\bcosts?\s+({MONEY})")
CLOCK = r"\b(?:\d{1,2}:[0-5]\d(?:\s*[ap]m)?|\d{1,2}\s*[ap]m)\b"
UNITS = {"kilograms": "kg", "grams": "g", "pounds": "lb", "ounces": "oz"}
DURATION = r"(?:business[ -]+)?(?:minute|hour|day|week|month|year)s?\b"
SMALL = (
    "zero one two three four five six seven eight nine ten eleven twelve "
    "thirteen fourteen fifteen sixteen seventeen eighteen nineteen"
).split()
TENS = "twenty thirty forty fifty sixty seventy eighty ninety".split()
NUMERALS = {word: n for n, word in enumerate(SMALL)}
for tens, word in enumerate(TENS, 2):
    NUMERALS[word] = tens * 10
    for ones in range(1, 10):
        NUMERALS[f"{word} {SMALL[ones]}"] = tens * 10 + ones
PAIR = "(?:" + "|".join(reversed(NUMERALS)).replace(" ", "[ -]") + ")"
HUNDREDS = rf"(?:{'|'.join(SMALL[1:10])}) hundred(?: (?:and )?{PAIR})?"
GROUP = rf"(?:{HUNDREDS}|{PAIR})"
THOUSANDS = rf"{GROUP} thousand(?: (?:and )?{GROUP})?"
MILLIONS = rf"{GROUP} million(?: (?:and )?(?:{THOUSANDS}|{GROUP}))?"
WRITTEN = re.compile(
    rf"\b({MILLIONS}|{THOUSANDS}|{HUNDREDS}|{PAIR}(?=[ -]+(?:{DURATION}|calendar[ -]days?\b|dollars?\b|euros?\b)))"
    r"\b(?: (dollars?|euros?)\b)?"
)
SCALES = {"thousand": 1000, "million": 1000000}


def normalize_numbers(text: str) -> str:
    """Read whole English quantities before splitting clauses on 'and'."""
    def digits(match):
        total = group = 0
        for word in match[1].replace("-", " ").split():
            if word in SCALES:
                total += group * SCALES[word]
                group = 0
            elif word == "hundred":
                group *= 100
            elif word != "and":
                group += NUMERALS[word]
        currency = "" if not match[2] else ("$" if match[2].startswith("dollar") else "€")
        return currency + str(total + group)

    def counted_days(match):
        number = match[1]
        unit = "business day" if match[2] == "business" else "day"
        return f"{number} {unit}" + ("" if number == "1" else "s")

    text = re.sub(r"\ba (?=(?:hundred|thousand|million)\b)", "one ", text)
    text = re.sub(r"\b(?:working[ -]|work[ -]?|business[ -])day(s?)\b", r"business day\1", text)
    text = WRITTEN.sub(digits, text)
    # Keep unquantified phrases such as "each calendar day" intact.
    return re.sub(rf"\b({NUMBER})[ -](business|calendar)[ -]days?\b", counted_days, text)


# Match whole facts first so that $30 cannot stand in for 30 days.
FACT = re.compile(
    rf"\b{MONTH}\.?\s+\d{{1,2}}(?:,?\s+\d{{4}})?\b"
    rf"|\b\d{{1,2}}\s+{MONTH}(?:\.?\s+\d{{4}})?\b"
    r"|\b\d{1,4}[-/]\d{1,2}[-/]\d{1,4}\b"
    rf"|{CLOCK}"
    rf"|{MONEY}"
    rf"|{NUMBER}\s*(?:kilograms?|grams?|pounds?|ounces?|kg|g|lbs?|oz)\b"
    rf"|{NUMBER}[ -]+{DURATION}"
    rf"|{NUMBER}%?",
    re.IGNORECASE,
)


def normalize(value: str) -> str:
    value = re.sub(r"\s+", " ", value)
    if value[0].isdigit():
        value = re.sub(r"(?<=\d),(?=\d{3}\b)", "", value)
    if value[0] in "$£€":
        amount = value[1:].strip().replace(",", "")
        if "." in amount:
            amount = amount.rstrip("0").rstrip(".")
        return value[0] + amount
    if re.fullmatch(CLOCK, value):
        hour, _, minute = value.rstrip("apm ").partition(":")
        h = int(hour)
        if value.endswith("m") and 1 <= h <= 12:
            h = h % 12 + (12 if value.endswith("pm") else 0)
        return f"{h:02}:{minute or '00'}"
    measure = re.fullmatch(rf"({NUMBER})\s*([a-z]+)", value)
    if measure:
        unit = measure[2].removesuffix("s")
        short = UNITS.get(unit + "s", unit)
        if short in UNITS.values():
            return f"{measure[1]} {short}"
    # Keep ambiguous numeric dates literal. Year-first dates have a clear order.
    if re.fullmatch(r"\d{4}[-/]\d{1,2}[-/]\d{1,2}", value):
        year, month, day = re.split(r"[-/]", value)
        return f"{year}-{int(month):02d}-{int(day):02d}"
    # Express whole elapsed durations in the largest exact unit.
    duration = re.fullmatch(r"(\d{1,12})[ -](minute|hour|day|week)s?", value)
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


def within_limit(claim: str, evidence: str) -> bool | None:
    """Check a specific quantity against a strict threshold with the same unit."""
    bound = re.search(rf"\b(over|under|above|below) ({NUMBER}) ([a-z]+)\b", evidence)
    if not bound:
        return None
    amount = re.search(rf"\bof ({NUMBER}) {bound[3]}\b", claim)
    if not amount:
        return None
    limit = Decimal(bound[2].replace(",", ""))
    value = Decimal(amount[1].replace(",", ""))
    return value > limit if bound[1] in {"over", "above"} else value < limit


def bindings(text: str) -> list[tuple[str, str]]:
    """Keep values attached to list items and the endpoints of a change."""
    bindings = []
    for item in re.split(r"\b(?:and|or|plus)\b|[;&]|,(?!\s*\d)", text.lower()):
        matches = list(FACT.finditer(item))
        if len(matches) == 1:
            match = matches[0]
            before = item[:match.start()].strip()
            # In "lends cameras for 2 days", use the noun just before "for".
            if before.endswith(" for"):
                before = before[:-4].split()[-1]
            after = item[match.end():].strip(" .!?")
            label = after or before
            if label:
                bindings.append((match.group(), label))
        elif len(matches) >= 2:
            first, second = matches[:2]
            between = item[first.end():second.start()].strip()
            if item[:first.start()].rstrip().endswith("from") and between == "to":
                bindings.append((first.group(), "starting value"))
                bindings.append((second.group(), "ending value"))
    return bindings
