"""Mocked integration tests for the command-line application."""

from types import SimpleNamespace
from unittest.mock import Mock, call

import main


def _record(date, exercise, sets=3, reps=8, weight_kg=40.0):
    return {
        "date": date,
        "exercise": exercise,
        "sets": sets,
        "reps": reps,
        "weight_kg": weight_kg,
    }


def _patch_modules(monkeypatch, **modules):
    module_map = {f"tracker.{name}": module for name, module in modules.items()}
    monkeypatch.setattr(
        main,
        "_load_module",
        lambda module_name, teammate: module_map.get(module_name),
    )


def test_add_workout_retries_invalid_values_and_saves_dictionary(monkeypatch):
    append_workout = Mock()
    _patch_modules(monkeypatch, storage=SimpleNamespace(append_workout=append_workout))
    answers = [
        "2026-02-30",
        "2026-11-30",
        "@@@ Bench Press!!",
        "0",
        "4",
        "10",
        "Infinity",
        "60.5",
    ]
    monkeypatch.setattr("builtins.input", lambda prompt: answers.pop(0))

    main.add_workout()

    append_workout.assert_called_once_with(
        {
            "date": "2026-11-30",
            "exercise": "Bench Press",
            "sets": 4,
            "reps": 10,
            "weight_kg": 60.5,
        }
    )
    assert answers == []


def test_view_workouts_uses_generators_and_prints_each_page(monkeypatch):
    records = [_record("2026-11-01", "Bench Press"), _record("2026-11-02", "Squat")]
    pages = [records[:1], records[1:]]
    print_table = Mock()
    paginate = Mock(return_value=iter(pages))
    storage = SimpleNamespace(load_workouts=Mock(return_value=records))
    display = SimpleNamespace(print_table=print_table)
    generators = SimpleNamespace(paginate=paginate)
    _patch_modules(
        monkeypatch, storage=storage, display=display, generators=generators
    )
    monkeypatch.setattr("builtins.input", lambda prompt: "1")

    main.view_workouts()

    paginate.assert_called_once_with(records, page_size=5)
    assert print_table.call_args_list == [call(page) for page in pages]


def test_view_workouts_filters_and_sorts_using_stats_helpers(monkeypatch):
    late = _record("2026-11-10", "Bench Press")
    early = _record("2026-11-01", "Bench Press")
    other = _record("2026-11-02", "Squat")
    records = [late, other, early]

    filter_workouts = Mock(return_value=[late, early])
    sort_by_date = Mock(return_value=[early, late])
    stats = SimpleNamespace(
        filter_workouts=filter_workouts,
        sort_by_date=sort_by_date,
    )
    print_table = Mock()
    display = SimpleNamespace(print_table=print_table)
    generators = SimpleNamespace(paginate=Mock(return_value=[[early, late]]))
    storage = SimpleNamespace(load_workouts=Mock(return_value=records))
    _patch_modules(
        monkeypatch,
        storage=storage,
        display=display,
        generators=generators,
        stats=stats,
    )
    answers = ["2", "Bench Press", "", "y"]
    monkeypatch.setattr("builtins.input", lambda prompt: answers.pop(0))

    main.view_workouts()

    filter_workouts.assert_called_once_with(records, exercise="Bench Press")
    sort_by_date.assert_called_once_with([late, early])
    print_table.assert_called_once_with([early, late])
    assert answers == []


def test_view_statistics_expands_workouts_and_cleans_exercise(monkeypatch):
    records = [_record("2026-11-01", "Bench Press")]
    total_volume = Mock(return_value=960.0)
    personal_record = Mock(return_value=40.0)
    storage = SimpleNamespace(load_workouts=Mock(return_value=records))
    stats = SimpleNamespace(
        total_volume=total_volume,
        personal_record=personal_record,
    )
    print_table = Mock()
    display = SimpleNamespace(print_table=print_table)
    _patch_modules(monkeypatch, storage=storage, stats=stats, display=display)
    answers = ["@@@", "Bench Press"]
    monkeypatch.setattr("builtins.input", lambda prompt: answers.pop(0))

    main.view_statistics()

    total_volume.assert_called_once_with(*records)
    personal_record.assert_called_once_with(records, "Bench Press")
    print_table.assert_called_once_with(
        [
            {"statistic": "Total volume", "value": 960.0},
            {"statistic": "Personal record (Bench Press)", "value": 40.0},
        ]
    )
    assert answers == []


def test_missing_storage_module_is_reported_without_crashing(monkeypatch, capsys):
    def raise_missing_module(module_name):
        raise ModuleNotFoundError(
            f"No module named '{module_name}'", name=module_name
        )

    monkeypatch.setattr(main, "import_module", raise_missing_module)

    main.add_workout()

    assert "Integration dependency missing" in capsys.readouterr().out


def test_view_workouts_reports_missing_csv_without_crashing(monkeypatch, capsys):
    storage = SimpleNamespace(
        load_workouts=Mock(side_effect=FileNotFoundError("missing CSV"))
    )
    _patch_modules(monkeypatch, storage=storage)

    main.view_workouts()

    assert "Workout storage file was not found" in capsys.readouterr().out


def test_invalid_menu_choice_does_not_stop_application(monkeypatch, capsys):
    answers = ["invalid", "4"]
    monkeypatch.setattr("builtins.input", lambda prompt: answers.pop(0))

    main.main()

    output = capsys.readouterr().out
    assert "Invalid menu choice" in output
    assert "Application closed normally" in output
