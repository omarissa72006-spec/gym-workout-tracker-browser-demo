"""Input validation helpers for workout records."""

from datetime import datetime
import math
import re


_DATE_PATTERN = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}")
_INTEGER_PATTERN = re.compile(r"[+-]?[0-9]+")


def validate_date(value):
    """Return a YYYY-MM-DD date string if it represents a real calendar date."""
    if not isinstance(value, str) or _DATE_PATTERN.fullmatch(value) is None:
        raise ValueError("date must use the YYYY-MM-DD format")

    try:
        datetime.strptime(value, "%Y-%m-%d")
    except ValueError as error:
        raise ValueError("date must be a valid calendar date") from error
    return value


def clean_exercise_name(value):
    """Remove symbols and repeated whitespace while keeping a readable name."""
    if not isinstance(value, str):
        raise ValueError("exercise name must be text")

    cleaned = re.sub(r"[^\w\s'-]", " ", value, flags=re.UNICODE)
    cleaned = re.sub(r"_+", " ", cleaned)
    cleaned = re.sub(r"\s+", " ", cleaned).strip()
    cleaned = re.sub(r"^[\-']+|[\-']+$", "", cleaned).strip()
    if not cleaned:
        raise ValueError("exercise name cannot be empty")
    return cleaned


def parse_positive_int(value, field_name):
    """Convert an integer input and require it to be greater than zero."""
    if isinstance(value, bool):
        raise ValueError(f"{field_name} must be a positive whole number")

    if isinstance(value, int):
        number = value
    elif isinstance(value, str):
        text = value.strip()
        if not text or _INTEGER_PATTERN.fullmatch(text) is None:
            raise ValueError(f"{field_name} must be a positive whole number")
        number = int(text)
    else:
        raise ValueError(f"{field_name} must be a positive whole number")

    if number <= 0:
        raise ValueError(f"{field_name} must be greater than zero")
    return number


def parse_positive_float(value, field_name):
    """Convert a numeric input and require a finite value greater than zero."""
    if isinstance(value, bool):
        raise ValueError(f"{field_name} must be a positive finite number")

    try:
        number = float(value)
    except (TypeError, ValueError, OverflowError) as error:
        raise ValueError(f"{field_name} must be a positive finite number") from error

    if not math.isfinite(number) or number <= 0:
        raise ValueError(f"{field_name} must be a positive finite number")
    return number
