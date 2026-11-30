"""Decorators used to log workout storage operations."""

from datetime import datetime
from functools import wraps


def log_action(function):
    """Print the action name and timestamp, then preserve its normal behavior."""

    @wraps(function)
    def wrapper(*args, **kwargs):
        timestamp = datetime.now().isoformat(timespec="seconds")
        print(f"[{timestamp}] {function.__name__}")
        return function(*args, **kwargs)

    return wrapper
