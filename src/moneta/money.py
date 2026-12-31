"""Money helpers.

Moneta stores all monetary values as integer paise internally, matching the
paisa-precision figures published in the SOP. Display formatting uses Indian
digit grouping.
"""

from decimal import Decimal, ROUND_HALF_UP

PAISE_PER_RUPEE = 100


def to_paise(rupees: int) -> int:
    """Convert whole rupees to paise."""
    return int(rupees) * PAISE_PER_RUPEE


def to_rupees(paise: int) -> Decimal:
    """Convert paise to rupees as an exact Decimal."""
    return Decimal(int(paise)) / PAISE_PER_RUPEE


def _group_indian(digits: str) -> str:
    """Group an integer digit string in the Indian lakh/crore style."""
    if len(digits) <= 3:
        return digits
    last_three = digits[-3:]
    rest = digits[:-3]
    parts: list[str] = []
    while len(rest) > 2:
        parts.insert(0, rest[-2:])
        rest = rest[:-2]
    if rest:
        parts.insert(0, rest)
    parts.append(last_three)
    return ",".join(parts)


def format_inr(paise: int) -> str:
    """Format paise as an Indian-rupee string, e.g. 4_069_508 -> 'Rs 40,695.08'.

    The ASCII form 'Rs' is used in engine output so that reason strings remain
    safe for terminals, logs and plain-text exports; the UI layer may render
    the rupee glyph instead.
    """
    value = int(paise)
    sign = "-" if value < 0 else ""
    value = abs(value)
    rupees_part, paise_part = divmod(value, PAISE_PER_RUPEE)
    return f"{sign}Rs {_group_indian(str(rupees_part))}.{paise_part:02d}"
