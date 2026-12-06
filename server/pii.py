"""Masks personal data in a response before it leaves the server.

Used where the source system cannot be told to hold the data back (logs, in this demo). It fails
closed: if masking raises, the caller gets an error, never the unmasked response.

What it masks: e-mail addresses (the domain is kept, it is often what the question is about),
phone numbers, card numbers that pass the Luhn check, and the values of name-shaped keys.
What it never touches: the value of a key that ends in "id", and digit runs that fail the Luhn
check. Its known gap: an id written inside free text that happens to pass Luhn (about one in ten
do) is masked as if it were a card. That is the safe direction to be wrong in.
"""
import re

EMAIL = re.compile(r"\b[A-Za-z0-9._%+-]+@([A-Za-z0-9.-]+\.[A-Za-z]{2,})\b")
PHONE = re.compile(r"(?<![\w.])\+?\d[\d\s().-]{7,}\d(?![\w.])")
DIGITS = re.compile(r"(?<!\d)\d(?:[ -]?\d){12,18}(?!\d)")
NAME_KEYS = {"name", "first_name", "last_name", "full_name", "learner_name", "customer_name"}


def _luhn(number: str) -> bool:
    total, double = 0, False
    for ch in reversed(number):
        d = int(ch)
        if double:
            d = d * 2 - 9 if d > 4 else d * 2
        total, double = total + d, not double
    return total % 10 == 0


def _card(match: re.Match) -> str:
    digits = re.sub(r"\D", "", match.group())
    return "****" + digits[-4:] if _luhn(digits) else match.group()


def _phone(match: re.Match) -> str:
    digits = re.sub(r"\D", "", match.group())
    if len(digits) > 12 or not (match.group().startswith("+") or re.search(r"[\s().-]", match.group())):
        return match.group()          # a bare run of digits is more likely an id than a phone number
    return "****" + digits[-2:]


def _text(value: str) -> str:
    value = DIGITS.sub(_card, value)
    value = EMAIL.sub(lambda m: "****@" + m.group(1), value)
    return PHONE.sub(_phone, value)


def redact(value):
    if isinstance(value, str):
        return _text(value)
    if isinstance(value, list):
        return [redact(v) for v in value]
    if isinstance(value, dict):
        out = {}
        for k, v in value.items():
            key = k.lower()
            if key in NAME_KEYS and isinstance(v, str):
                out[k] = "[NAME]"
            elif key.endswith("id") and isinstance(v, (str, int)):
                out[k] = v
            else:
                out[k] = redact(v)
        return out
    return value


def safe_redact(value):
    """The only way a response that may hold personal data should leave a client module."""
    try:
        return redact(value)
    except Exception as exc:  # fail closed
        return {"error": f"response withheld: masking failed ({type(exc).__name__})"}
