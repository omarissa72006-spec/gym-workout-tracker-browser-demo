"""Unit tests for workout calculations, filtering, and ordering."""

import pytest

from tracker.stats import (
    calculate_volume,
    filter_workouts,
    personal_record,
    sort_by_date,
    total_volume,
)


def workout(date, exercise, sets, reps, weight_kg):
    return {
        "date": date,
        "exercise": exercise,
        "sets": sets,
        "reps": reps,
        "weight_kg": weight_kg,
    }


def test_calculate_volume_accepts_numeric_and_csv_string_values():
    assert calculate_volume(workout("2026-11-01", "Bench Press", 3, 10, 50)) == 1500
    csv_record = workout("2026-11-01", "Bench Press", "3", "10", "50")
    assert calculate_volume(csv_record) == 1500


@pytest.mark.parametrize(
    "record",
    [
        workout("2026-11-01", "Bench Press", 0, 10, 50),
        workout("2026-11-01", "Bench Press", 3, "many", 50),
        workout("2026-11-01", "Bench Press", 3, 10, "inf"),
    ],
)
def test_calculate_volume_rejects_invalid_measurements(record):
    with pytest.raises(ValueError):
        calculate_volume(record)


def test_total_volume_supports_empty_single_and_multiple_workouts():
    first = workout("2026-11-01", "Bench Press", 3, 10, 50)
    second = workout("2026-11-02", "Squat", "5", "5", "80.5")

    assert total_volume() == 0
    assert total_volume(first) == 1500
    assert total_volume(first, second) == 3512.5


def test_filter_workouts_accepts_one_or_multiple_criteria():
    first = workout("2026-11-01", "Bench Press", 3, 10, 50)
    second = workout("2026-11-02", "Bench Press", 4, 8, 60)
    third = workout("2026-11-02", "Squat", 5, 5, 80)
    records = [first, second, third]

    assert filter_workouts(records, exercise="Bench Press") == [first, second]
    assert filter_workouts(
        records, exercise="Bench Press", date="2026-11-02"
    ) == [second]
    assert filter_workouts(records, exercise="Deadlift") == []
    assert filter_workouts([], exercise="Bench Press") == []


def test_filter_workouts_returns_no_match_for_missing_key_criterion():
    record = workout("2026-11-01", "Bench Press", 3, 10, 50)
    assert filter_workouts([record], muscle_group="chest") == []


def test_sort_by_date_returns_oldest_first_without_mutating_input():
    late = workout("2026-11-10", "Deadlift", 3, 5, 100)
    early = workout("2026-11-01", "Bench Press", 3, 10, 50)
    records = [late, early]

    assert sort_by_date(records) == [early, late]
    assert records == [late, early]
    assert sort_by_date([]) == []


def test_personal_record_returns_heaviest_weight_for_requested_exercise():
    records = [
        workout("2026-11-01", "Bench Press", 3, 10, "50"),
        workout("2026-11-02", "Bench Press", 4, 6, "75.5"),
        workout("2026-11-03", "Squat", 3, 5, "100"),
    ]

    assert personal_record(records, "Bench Press") == 75.5
    assert personal_record(records, "Deadlift") is None
    assert personal_record([], "Bench Press") is None
