"""Tests for action logging and lazy workout pagination."""

import re

import pytest

from tracker.decorators import log_action
from tracker.generators import paginate


def test_log_action_keeps_name_result_and_logs_timestamp(capsys):
    @log_action
    def add_numbers(left, right):
        return left + right

    assert add_numbers(5, 6) == 11
    assert add_numbers.__name__ == "add_numbers"
    output = capsys.readouterr().out
    assert "add_numbers" in output
    assert re.search(r"\[\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}\]", output)


def test_log_action_does_not_hide_function_exceptions():
    @log_action
    def fail():
        raise RuntimeError("expected failure")

    with pytest.raises(RuntimeError, match="expected failure"):
        fail()


def test_paginate_returns_full_and_final_partial_pages():
    assert list(paginate([1, 2, 3, 4, 5], 2)) == [[1, 2], [3, 4], [5]]
    assert list(paginate([1, 2, 3, 4], 2)) == [[1, 2], [3, 4]]


def test_paginate_handles_empty_workouts():
    assert list(paginate([], 3)) == []


@pytest.mark.parametrize("page_size", [0, -1, 1.5, True, "2"])
def test_paginate_rejects_invalid_page_sizes(page_size):
    with pytest.raises(ValueError, match="page_size"):
        list(paginate([1, 2], page_size))
