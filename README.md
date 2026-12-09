# Task & Productivity Tracker

A menu-driven Python application for task planning, JSON persistence, and productivity analysis using Pandas and Matplotlib.

## Features
- Add, update, delete, search, display, and complete tasks.
- Validate titles, categories, priorities, dates, and task IDs.
- Persist records in `tasks.json`.
- Calculate task totals, completion rate, pending tasks, and overdue tasks.
- Export analysis to CSV and generate labelled charts.
- Run automated tests for normal, invalid, and boundary cases.

## Requirements
Python 3.10 or newer.

## Run the application
```bash
python -m pip install -r requirements.txt
python main.py
``

Use menu option 7 to generate productivity metrics and charts.

## Run the tests
```bash
python -m unittest -v
``

## Project structure
- `main.py` — application features and analytics.
- `tasks.json` — sample task records and persistent storage.
- `test_main.py` — automated test suite.
- `requirements.txt` — project dependencies.
- `charts/` — generated productivity visualisations.
- `evidence/` — sample records, execution trace, and test output.
- `task_analysis.csv` — sample analysis export.
- `metrics.json` — sample productivity metrics.
- `report.txt` — concise project report.

## Chart evidence
The repository includes three SVG chart previews in `charts/`. Running analysis from the application also generates PNG charts in the same directory.

The detailed academic report, including the five-phase assignment mapping, design, results, charts, tests, and demonstration evidence, is submitted separately.
