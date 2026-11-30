# Gym Workout Tracker

A small Python command-line application for recording workouts in CSV, viewing
records in pages, and calculating training volume and exercise personal records.

Each workout is a dictionary with these fields, in this CSV order:

```text
date,exercise,sets,reps,weight_kg
```

## Project layout

- `main.py` runs the menu and connects validation, storage, statistics, and display.
- `tracker/validators.py` validates dates, exercise names, sets, reps, and weight.
- `tracker/storage.py` reads, saves, and appends CSV workout dictionaries.
- `tracker/stats.py` calculates volume and personal records and filters or sorts rows.
- `tracker/decorators.py` logs storage actions.
- `tracker/generators.py` yields workout pages.
- `tracker/display.py` prints tables with `tabulate`.
- `data/workouts.csv` stores workout records added in the application.
- `tests/` contains tests for the project modules.

## Setup Instructions

Install Python 3.10 or later. From the project directory, create and activate a
virtual environment, then install the required packages with pip:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Alternatively, install `uv` and use it to create the environment and install
the same requirements:

```powershell
uv venv --python 3.14 .venv
uv pip install --python .venv\Scripts\python.exe -r requirements.txt
```

## Run the application

After activating `.venv`, run:

```powershell
python main.py
```

Or run it without activating the environment:

```powershell
.venv\Scripts\python.exe main.py
```

Choose **Add Workout** and enter a date, exercise, sets, reps, and weight. For
example:

```text
Date: 2026-11-30
Exercise: Bench Press
Sets: 3
Reps: 10
Weight in kg: 50
```

**View Workouts** can show all records or search/filter by exercise and date,
then optionally sort by date. Records are displayed in pages of five.
**View Statistics** displays total volume and asks which exercise to check for
its personal record.

## Run the tests

After activating `.venv`, run:

```powershell
python -m pytest -v
```

Or run the tests without activating the environment:

```powershell
.venv\Scripts\python.exe -m pytest -v
```

Storage tests use pytest temporary directories, so they do not modify the sample
CSV file. In VS Code, choose `.venv\Scripts\python.exe` with **Python: Select
Interpreter**; the workspace also includes a Run and Debug configuration for
`main.py`.

## Run in browser

See [BROWSER_SETUP.md](BROWSER_SETUP.md) for opening this project in JupyterLab and running the app and tests.
