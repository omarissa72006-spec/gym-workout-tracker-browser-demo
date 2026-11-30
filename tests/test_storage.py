"""Tests for CSV storage; all file operations use pytest temporary paths."""

import csv

import pytest

from tracker.storage import FIELDNAMES, append_workout, load_workouts, save_workouts


SAMPLE = [
    {
        "date": "2026-11-01",
        "exercise": "Bench Press",
        "sets": "4",
        "reps": "10",
        "weight_kg": "60",
    },
    {
        "date": "2026-11-02",
        "exercise": "Squat",
        "sets": "5",
        "reps": "5",
        "weight_kg": "80.5",
    },
]


def test_save_then_load_preserves_values_and_dictionary_keys(tmp_path):
    csv_path = tmp_path / "workouts.csv"

    save_workouts(SAMPLE, csv_path)

    loaded = load_workouts(csv_path)
    assert loaded == SAMPLE
    assert list(loaded[0]) == FIELDNAMES


def test_save_and_append_accept_assignment_path_first_order(tmp_path):
    csv_path = tmp_path / "path_first.csv"

    save_workouts(csv_path, [SAMPLE[0]])
    append_workout(csv_path, SAMPLE[1])

    assert load_workouts(csv_path) == SAMPLE


def test_load_missing_file_raises_file_not_found(tmp_path):
    with pytest.raises(FileNotFoundError):
        load_workouts(tmp_path / "missing.csv")


def test_load_rejects_wrong_header(tmp_path):
    csv_path = tmp_path / "wrong_header.csv"
    with open(csv_path, mode="w", encoding="utf-8") as csv_file:
        csv_file.write("date,name,sets,reps,weight_kg\n")

    with pytest.raises(ValueError, match="CSV header"):
        load_workouts(csv_path)


def test_append_creates_parent_and_writes_one_header(tmp_path):
    csv_path = tmp_path / "new_folder" / "workouts.csv"

    append_workout(SAMPLE[0], csv_path)

    with open(csv_path, newline="", encoding="utf-8") as csv_file:
        rows = list(csv.reader(csv_file))
    assert rows[0] == FIELDNAMES
    assert len(rows) == 2
    assert load_workouts(csv_path) == [SAMPLE[0]]


def test_append_preserves_existing_rows_and_does_not_repeat_header(tmp_path):
    csv_path = tmp_path / "workouts.csv"
    save_workouts([SAMPLE[0]], csv_path)

    append_workout(SAMPLE[1], csv_path)

    assert load_workouts(csv_path) == SAMPLE
    with open(csv_path, mode="r", encoding="utf-8") as csv_file:
        text = csv_file.read()
    assert text.count(",".join(FIELDNAMES)) == 1


def test_append_to_empty_file_writes_header(tmp_path):
    csv_path = tmp_path / "empty.csv"
    with open(csv_path, mode="w", encoding="utf-8") as csv_file:
        csv_file.write("")

    append_workout(SAMPLE[0], csv_path)

    assert load_workouts(csv_path) == [SAMPLE[0]]


def test_append_rejects_dictionary_with_wrong_keys(tmp_path):
    csv_path = tmp_path / "invalid.csv"
    invalid = {**SAMPLE[0], "weight": "60"}

    with pytest.raises(ValueError, match="workout keys"):
        append_workout(invalid, csv_path)
    assert not csv_path.exists()


def test_append_rejects_existing_file_with_wrong_header(tmp_path):
    csv_path = tmp_path / "wrong_header.csv"
    original = "date,exercise,load\n"
    with open(csv_path, mode="w", encoding="utf-8") as csv_file:
        csv_file.write(original)

    with pytest.raises(ValueError, match="CSV header"):
        append_workout(SAMPLE[0], csv_path)

    with open(csv_path, mode="r", encoding="utf-8") as csv_file:
        assert csv_file.read() == original
