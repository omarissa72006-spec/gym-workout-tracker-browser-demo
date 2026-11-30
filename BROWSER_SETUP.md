# Run Gym Workout Tracker in a browser

Binder opens this public project in JupyterLab and prepares an isolated, temporary workspace for your session. It installs the packages listed in `requirements.txt` while building the environment.

## Run the application

1. In JupyterLab, open **File > New > Terminal**.
2. Run `python main.py`.
3. Enter a menu number and follow the prompts. Use `Ctrl+C` to close the application if needed.

## Run the tests

In the JupyterLab terminal, run `python -m pytest -v`.

Each session is separate. Changes made in a running session are temporary and are discarded after the session ends. The shared CSV starts with its column header only; add your own workout records to try the tracker.