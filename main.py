"""Command-line entry point for the Gym Workout Tracker."""

from importlib import import_module

from tracker.validators import (
    clean_exercise_name,
    parse_positive_float,
    parse_positive_int,
    validate_date,
)

DEFAULT_PAGE_SIZE = 5


def _load_module(module_name, teammate_name):
    """Load a teammate's module without preventing the app from starting."""
    try:
        return import_module(module_name)
    except ModuleNotFoundError as error:
        missing_name = error.name or module_name
        print(
            f"Integration dependency missing: {module_name} "
            f"({teammate_name}) could not be loaded; missing module: {missing_name}."
        )
    except ImportError as error:
        print(f"Integration dependency error in {module_name}: {error}")
    return None


def _get_function(module, module_name, function_name, teammate_name):
    """Return a required integration function, or explain what is missing."""
    function = getattr(module, function_name, None)
    if not callable(function):
        print(
            f"Integration dependency missing: {module_name}.{function_name} "
            f"must be implemented by {teammate_name}."
        )
        return None
    return function


def _load_workouts():
    """Load stored workouts or report a storage problem to the user."""
    module_name = "tracker.storage"
    storage = _load_module(module_name, "storage team")
    if storage is None:
        return None

    load_workouts = _get_function(storage, module_name, "load_workouts", "storage team")
    if load_workouts is None:
        return None

    try:
        return list(load_workouts())
    except FileNotFoundError as error:
        print(f"Workout storage file was not found: {error}")
    except (OSError, TypeError, ValueError) as error:
        print(f"Could not load workouts: {error}")
    return None


def _prompt_validated(prompt, validator, *validator_args):
    """Repeat a prompt until its value passes the supplied validator."""
    while True:
        try:
            return validator(input(prompt), *validator_args)
        except ValueError as error:
            print(f"Invalid input: {error} Please try again.")


def _prompt_optional(prompt, validator):
    """Prompt for an optional filter and validate it when it is provided."""
    while True:
        value = input(prompt).strip()
        if not value:
            return None
        try:
            return validator(value)
        except ValueError as error:
            print(f"Invalid input: {error} Please try again.")


def _prompt_yes_no(prompt):
    """Repeat a yes/no prompt until the answer is clear."""
    while True:
        answer = input(prompt).strip().lower()
        if answer in ("y", "yes"):
            return True
        if answer in ("", "n", "no"):
            return False
        print("Please enter y or n.")


def add_workout():
    """Collect a valid workout and pass it to storage team's storage function."""
    module_name = "tracker.storage"
    storage = _load_module(module_name, "storage team")
    if storage is None:
        return

    append_workout = _get_function(
        storage, module_name, "append_workout", "storage team"
    )
    if append_workout is None:
        return

    print("\nAdd Workout")
    workout = {
        "date": _prompt_validated("Date (YYYY-MM-DD): ", validate_date),
        "exercise": _prompt_validated("Exercise name: ", clean_exercise_name),
        "sets": _prompt_validated("Sets: ", parse_positive_int, "sets"),
        "reps": _prompt_validated("Reps: ", parse_positive_int, "reps"),
        "weight_kg": _prompt_validated(
            "Weight in kg: ", parse_positive_float, "weight_kg"
        ),
    }

    try:
        append_workout(workout)
    except ValueError as error:
        print(f"Workout was not saved: {error}")
    except FileNotFoundError as error:
        print(f"Workout storage file was not found: {error}")
    except OSError as error:
        print(f"Could not save the workout: {error}")
    else:
        print("Workout saved successfully.")


def _display_paginated(
    print_table, paginate, workouts, page_size=DEFAULT_PAGE_SIZE
):
    """Display pages returned by the generator, or a plain collection."""
    try:
        pages = paginate(workouts, page_size=page_size)
        if pages is None:
            print_table(workouts)
            return

        page_iterator = iter(pages)
        first_item = next(page_iterator, None)
        if first_item is None:
            return

        if isinstance(first_item, (list, tuple)):
            print_table(first_item)
            for page in page_iterator:
                print_table(page)
        else:
            # Some simple paginate helpers return a filtered flat collection.
            remaining_items = [first_item, *page_iterator]
            print_table(remaining_items)
    except (TypeError, ValueError) as error:
        print(f"Could not use tracker.generators.paginate(): {error}")


def _select_workouts_for_view(workouts):
    """Optionally search, filter, or sort records using statistics team's helpers."""
    print("\nView options")
    print("1. Show all workouts")
    print("2. Search, filter, or sort workouts")
    while True:
        choice = input("Choose an option: ").strip()
        if choice in ("1", "2"):
            break
        print("Invalid choice. Enter 1 or 2.")

    if choice == "1":
        return workouts

    criteria = {}
    exercise = _prompt_optional(
        "Exercise filter (leave blank to skip): ", clean_exercise_name
    )
    if exercise:
        criteria["exercise"] = exercise

    workout_date = _prompt_optional(
        "Date filter YYYY-MM-DD (leave blank to skip): ", validate_date
    )
    if workout_date:
        criteria["date"] = workout_date

    should_sort = _prompt_yes_no("Sort by date? [y/N]: ")
    if not criteria and not should_sort:
        return workouts

    stats_name = "tracker.stats"
    stats = _load_module(stats_name, "statistics team")
    if stats is None:
        return None

    selected = workouts
    if criteria:
        filter_workouts = _get_function(
            stats, stats_name, "filter_workouts", "statistics team"
        )
        if filter_workouts is None:
            return None
        try:
            selected = filter_workouts(selected, **criteria)
        except (KeyError, TypeError, ValueError) as error:
            print(f"Could not filter workouts: {error}")
            return None

    if should_sort:
        sort_by_date = _get_function(stats, stats_name, "sort_by_date", "statistics team")
        if sort_by_date is None:
            return None
        try:
            selected = sort_by_date(selected)
        except (KeyError, TypeError, ValueError) as error:
            print(f"Could not sort workouts: {error}")
            return None

    return selected


def view_workouts():
    """Load workouts and display them with display team's display module."""
    workouts = _load_workouts()
    if workouts is None:
        return

    if not workouts:
        print("No workouts have been recorded yet.")
        return

    display_name = "tracker.display"
    display = _load_module(display_name, "display team")
    if display is None:
        return
    print_table = _get_function(display, display_name, "print_table", "display team")
    if print_table is None:
        return

    workouts = _select_workouts_for_view(workouts)
    if workouts is None:
        return
    if not workouts:
        print("No workouts match the selected filters.")
        return

    generators_name = "tracker.generators"
    generators = _load_module(generators_name, "display team")
    if generators is None:
        print_table(workouts)
        return

    paginate = _get_function(generators, generators_name, "paginate", "display team")
    if paginate is None:
        print_table(workouts)
        return

    _display_paginated(print_table, paginate, workouts, DEFAULT_PAGE_SIZE)


def view_statistics():
    """Calculate workout statistics using statistics team's stats module."""
    workouts = _load_workouts()
    if workouts is None:
        return

    stats_name = "tracker.stats"
    stats = _load_module(stats_name, "statistics team")
    if stats is None:
        return
    total_volume = _get_function(stats, stats_name, "total_volume", "statistics team")
    personal_record = _get_function(stats, stats_name, "personal_record", "statistics team")
    if total_volume is None or personal_record is None:
        return

    try:
        volume = total_volume(*workouts)
        exercise = _prompt_validated(
            "Exercise name for personal record: ", clean_exercise_name
        )
        record = personal_record(workouts, exercise)
    except (ValueError, TypeError, KeyError) as error:
        print(f"Could not calculate statistics: {error}")
        return

    display_name = "tracker.display"
    display = _load_module(display_name, "display team")
    print_table = (
        _get_function(display, display_name, "print_table", "display team")
        if display is not None
        else None
    )
    if print_table is None:
        print("\nWorkout Statistics")
        print(f"Total volume: {volume}")
        print(f"Personal record for {exercise}: {record}")
        return

    print_table(
        [
            {"statistic": "Total volume", "value": volume},
            {"statistic": f"Personal record ({exercise})", "value": record},
        ]
    )


def main():
    """Run the interactive main menu."""
    print("GYM WORKOUT TRACKER")
    try:
        while True:
            print("\n1. Add Workout")
            print("2. View Workouts")
            print("3. View Statistics")
            print("4. Exit")
            choice = input("Choose an option: ").strip()

            if choice == "1":
                add_workout()
            elif choice == "2":
                view_workouts()
            elif choice == "3":
                view_statistics()
            elif choice == "4":
                break
            else:
                print("Invalid menu choice. Enter a number from 1 to 4.")
    except (EOFError, KeyboardInterrupt):
        print("\nInput ended. Closing the application.")
    else:
        print("Application closed normally.")
    finally:
        print("Thank you for using Gym Workout Tracker.")


if __name__ == "__main__":
    main()
