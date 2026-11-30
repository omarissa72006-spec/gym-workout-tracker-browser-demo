"""Read and write workout dictionaries in the project's CSV file."""

import csv
from os import PathLike
from pathlib import Path

from .decorators import log_action


FIELDNAMES = ["date", "exercise", "sets", "reps", "weight_kg"]
DEFAULT_PATH = Path(__file__).resolve().parent.parent / "data" / "workouts.csv"


def _validated_workout(workout):
    """Return a row in the agreed column order or reject its keys."""
    if not isinstance(workout, dict):
        raise ValueError("workout must be a dictionary")

    missing = set(FIELDNAMES) - set(workout)
    extra = set(workout) - set(FIELDNAMES)
    if missing or extra:
        details = []
        if missing:
            details.append(f"missing keys: {', '.join(sorted(missing))}")
        if extra:
            details.append(f"unexpected keys: {', '.join(sorted(extra))}")
        raise ValueError(
            "workout keys do not match the CSV columns ("
            + "; ".join(details)
            + ")"
        )

    return {field: workout[field] for field in FIELDNAMES}


def load_workouts(path=DEFAULT_PATH):
    """Load workout rows as dictionaries, preserving CSV values as strings."""
    with open(path, mode="r", newline="", encoding="utf-8") as csv_file:
        reader = csv.DictReader(csv_file)
        if reader.fieldnames != FIELDNAMES:
            raise ValueError(
                "CSV header must be exactly: " + ",".join(FIELDNAMES)
            )

        workouts = []
        for row_number, row in enumerate(reader, start=2):
            if None in row or any(value is None for value in row.values()):
                raise ValueError(f"CSV row {row_number} does not match the header")
            workouts.append({field: row[field] for field in FIELDNAMES})
        return workouts


@log_action
def save_workouts(workouts, path=DEFAULT_PATH):
    """Replace the CSV contents with the supplied workout dictionaries.

    Accept both save_workouts(workouts, path) and the assignment's
    save_workouts(path, workouts) argument order.
    """
    if isinstance(workouts, (str, PathLike)) and not isinstance(
        path, (str, PathLike)
    ):
        workouts, path = path, workouts

    rows = [_validated_workout(workout) for workout in workouts]
    csv_path = Path(path)
    csv_path.parent.mkdir(parents=True, exist_ok=True)
    with open(csv_path, mode="w", newline="", encoding="utf-8") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=FIELDNAMES)
        writer.writeheader()
        writer.writerows(rows)


@log_action
def append_workout(workout, path=DEFAULT_PATH):
    """Append one row without removing earlier workouts or repeating headers.

    Accept both append_workout(workout, path) and the assignment's
    append_workout(path, workout) argument order.
    """
    if isinstance(workout, (str, PathLike)) and isinstance(path, dict):
        workout, path = path, workout

    row = _validated_workout(workout)
    csv_path = Path(path)
    csv_path.parent.mkdir(parents=True, exist_ok=True)

    needs_header = not csv_path.exists() or csv_path.stat().st_size == 0
    if not needs_header:
        with open(csv_path, mode="r", newline="", encoding="utf-8") as csv_file:
            existing_header = next(csv.reader(csv_file), None)
        if existing_header != FIELDNAMES:
            raise ValueError(
                "CSV header must be exactly: " + ",".join(FIELDNAMES)
            )

    with open(csv_path, mode="a", newline="", encoding="utf-8") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=FIELDNAMES)
        if needs_header:
            writer.writeheader()
        writer.writerow(row)
