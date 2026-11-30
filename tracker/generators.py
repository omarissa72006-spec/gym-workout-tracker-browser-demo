"""Lazy pagination helpers for workout records."""


def paginate(workouts, page_size):
    """Yield consecutive workout pages and reject invalid page sizes."""
    if (
        isinstance(page_size, bool)
        or not isinstance(page_size, int)
        or page_size <= 0
    ):
        raise ValueError("page_size must be a positive integer")

    for start in range(0, len(workouts), page_size):
        yield workouts[start : start + page_size]
