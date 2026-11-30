"""Workout volume, filtering, ordering, and personal record calculations."""

from .validators import parse_positive_float, parse_positive_int


def calculate_volume(workout):
    """Calculate sets times reps times weight for one workout dictionary."""
    sets = parse_positive_int(workout["sets"], "sets")
    reps = parse_positive_int(workout["reps"], "reps")
    weight = parse_positive_float(workout["weight_kg"], "weight_kg")
    return sets * reps * weight


def total_volume(*workouts):
    """Return the combined training volume for any number of workouts."""
    total = 0
    for workout in workouts:
        total += calculate_volume(workout)
    return total


def filter_workouts(workouts, **criteria):
    """Return workouts matching every supplied dictionary criterion."""
    matching_workouts = []
    for workout in workouts:
        matches_all_criteria = True
        for key, expected_value in criteria.items():
            if workout.get(key) != expected_value:
                matches_all_criteria = False
                break
        if matches_all_criteria:
            matching_workouts.append(workout)
    return matching_workouts


def sort_by_date(workouts):
    """Return workouts ordered from the earliest date to the latest."""
    return sorted(workouts, key=lambda workout: workout["date"])


def personal_record(workouts, exercise):
    """Return the heaviest recorded weight for an exercise, or None."""
    matching_workouts = filter(
        lambda workout: workout.get("exercise") == exercise, workouts
    )
    weights = map(
        lambda workout: parse_positive_float(workout["weight_kg"], "weight_kg"),
        matching_workouts,
    )
    return max(weights, default=None)
