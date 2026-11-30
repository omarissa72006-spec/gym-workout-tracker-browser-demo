"""Tests for tabular rendering and the display empty state."""

from tracker.display import print_table


def test_print_table_shows_dictionary_headers_and_values(capsys):
    print_table(
        [{"date": "2026-11-01", "exercise": "Bench Press", "sets": 3}]
    )

    output = capsys.readouterr().out
    assert "date" in output
    assert "exercise" in output
    assert "Bench Press" in output


def test_print_table_accepts_one_dictionary(capsys):
    print_table({"exercise": "Squat", "weight_kg": 80})
    output = capsys.readouterr().out
    assert "Squat" in output
    assert "80" in output


def test_print_table_handles_empty_values(capsys):
    print_table([])
    print_table(None)

    assert capsys.readouterr().out.count("No data to display.") == 2
