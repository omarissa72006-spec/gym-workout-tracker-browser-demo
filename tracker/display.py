"""Print workout dictionaries and other tabular data with tabulate."""

from tabulate import tabulate


def print_table(data):
    """Print dictionaries in a readable grid, including an empty-state message."""
    if data is None:
        print("No data to display.")
        return

    if isinstance(data, dict):
        rows = [data]
    else:
        rows = list(data)

    if not rows:
        print("No data to display.")
    elif all(isinstance(row, dict) for row in rows):
        print(tabulate(rows, headers="keys", tablefmt="grid"))
    else:
        print(tabulate(rows, tablefmt="grid"))
