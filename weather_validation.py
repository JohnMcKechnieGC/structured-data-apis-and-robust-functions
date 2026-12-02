"""Small reusable validators shared by the weather demos (Python 3.10+)."""

import math


def validate_number(
    value: float, minimum: float, maximum: float, field_name: str
) -> float:
    """Return a number between the minimum and maximum, including both limits.

    Raise TypeError for a wrong type, or ValueError for an invalid value.
    Reject NaN (not a number) and infinity, which are not usable measurements.
    Reject True and False: Python otherwise treats these as integers too.
    The ranges in these demos are classroom rules, not universal weather limits.
    """
    if isinstance(value, bool):
        raise TypeError(f"{field_name} must not be a Boolean.")
    if not isinstance(value, (int, float)):
        raise TypeError(f"{field_name} must be numerical.")
    if minimum > maximum:
        raise ValueError("Invalid validation range.")
    if not math.isfinite(value):
        raise ValueError(f"{field_name} must be finite.")
    if not minimum <= value <= maximum:
        raise ValueError(f"{field_name} must be between {minimum} and {maximum}.")
    return float(value)


def parse_number(text: str, field_name: str) -> float:
    """Convert non-empty text to a decimal number; check its range separately.

    float() accepts NaN and infinity, so conversion alone is insufficient.
    """
    if not isinstance(text, str):
        raise TypeError(f"{field_name} must be text.")
    if not text.strip():
        raise ValueError(f"{field_name} is missing.")
    try:
        return float(text)
    except ValueError as error:
        raise ValueError(f"{field_name} is not numerical: {text!r}") from error
