"""Unit tests for workout input validators."""

import pytest

from tracker.validators import (
    clean_exercise_name,
    parse_positive_float,
    parse_positive_int,
    validate_date,
)


@pytest.mark.parametrize(
    "value",
    ["2024-02-29", "2000-01-01", "9999-12-31"],
)
def test_validate_date_accepts_real_dates(value):
    assert validate_date(value) == value


@pytest.mark.parametrize(
    "value",
    ["", "2023-02-29", "2024-13-01", "2024-04-31", "24-01-01", "2024/01/01", None],
)
def test_validate_date_rejects_invalid_values(value):
    with pytest.raises(ValueError):
        validate_date(value)


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        ("  Barbell   Bench Press!! ", "Barbell Bench Press"),
        ("push-ups", "push-ups"),
        ("Farmer's Walk", "Farmer's Walk"),
        ("تمرين صدر", "تمرين صدر"),
        ("Dumbbell__Row", "Dumbbell Row"),
    ],
)
def test_clean_exercise_name_keeps_readable_text(value, expected):
    assert clean_exercise_name(value) == expected


@pytest.mark.parametrize("value", ["", "   ", "!@#$", "---", None, 5])
def test_clean_exercise_name_rejects_empty_or_non_text(value):
    with pytest.raises(ValueError):
        clean_exercise_name(value)


@pytest.mark.parametrize(
    ("value", "expected"),
    [(1, 1), ("8", 8), (" +12 ", 12), ("1", 1)],
)
def test_parse_positive_int_accepts_positive_whole_numbers(value, expected):
    assert parse_positive_int(value, "sets") == expected


@pytest.mark.parametrize(
    "value",
    [0, "0", -1, "-3", "", "   ", "2.0", "2.5", "many", 2.0, True, None],
)
def test_parse_positive_int_rejects_invalid_values(value):
    with pytest.raises(ValueError):
        parse_positive_int(value, "sets")


@pytest.mark.parametrize(
    ("value", "expected"),
    [(0.1, 0.1), ("2.5", 2.5), (3, 3.0), ("1e-300", 1e-300)],
)
def test_parse_positive_float_accepts_positive_finite_values(value, expected):
    assert parse_positive_float(value, "weight_kg") == expected


@pytest.mark.parametrize(
    "value",
    [
        0,
        "0",
        -0.5,
        "-2.1",
        "",
        "   ",
        "heavy",
        "NaN",
        "inf",
        "-Infinity",
        float("nan"),
        float("inf"),
        True,
        None,
    ],
)
def test_parse_positive_float_rejects_invalid_values(value):
    with pytest.raises(ValueError):
        parse_positive_float(value, "weight_kg")
