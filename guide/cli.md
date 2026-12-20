# Model Card Studio command line

Run commands from the repository root. This guide covers **Write a card** and its command-line equivalents. The model-backed interface uses `python server.py`.

Build a Markdown model card and machine-readable report from metadata and binary predictions.

## Quick start

Run in this directory with Python 3.11 or 3.12. A virtual environment is recommended.

~~~sh
python -m pip install -r requirements.txt
python main.py
python -m unittest test_app test_project
~~~

The default run uses local examples. Results go in `outputs/`. Repeating a command can replace its reports. Use `--out DIRECTORY` to keep runs separate.

## Use your own results

~~~sh
python main.py --card card.json --predictions predictions.csv --threshold 0.5
~~~

Replace all example metadata. Keep the limitations array and document training conditions, dataset provenance, test split, intended uses and limitations. Supply one row per holdout observation with actual (0/1), score (probability of class 1), and optional group. The report includes group confusion counts and metrics. Undefined ratios use null. Thresholds should be set before examining the holdout. Group results with few observations are unstable. Review MODEL_CARD.md before sharing.

Open MODEL_CARD.html for a printable, self-contained card. The same run exports Markdown, a metrics CSV and a JSON report with a checksum of the prediction file.
