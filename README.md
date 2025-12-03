# Model Card Studio

## Open this project

This folder runs independently. Extract it completely. On Windows double-click Start.cmd. If Python packages are missing, use Setup.cmd to create a local virtual environment and install the base dependencies, then reopen Start.cmd. Python 3.11 or 3.12 is recommended. Where the installed Codex runtime is available, the launcher can use it directly. No other project directory is needed.

On any supported desktop, run these commands in this directory using the same Python environment.

~~~sh
python -m pip install -r requirements.txt
python app.py
~~~

The app opens in your browser on a loopback address. If it does not open, use the URL printed in the terminal. Keep the terminal open while working and press Ctrl+C to exit.

## Workflow

Edit the model description and paste binary predictions. Set the threshold and run. Inspect the subgroup metrics and download the printable HTML, Markdown or CSV.

The initial page displays a saved example. Use **Generate model card** for a new result. The browser saves each run under outputs/runs with separate input and result files. Previous runs reopens reports and does not restore input fields. The command line defaults to outputs. Only use trusted files. Uploads and results remain locally in plain text or their original format, including any partially completed run. For upload-enabled projects keep the batch below 32 MB.

## Verification

Run python -m unittest -v to exercise core functions, the local server, an end-to-end run and downloads. Tests use temporary folders. The base path is tested on Windows with Python 3.12. The supplied examples are for checking the workflow. They do not establish accuracy on a real dataset.

## Command line

Build a Markdown model card and machine-readable report from metadata and binary predictions.

## Quick start

Run in this directory with Python 3.11 or 3.12. A virtual environment is recommended.

~~~sh
python -m pip install -r requirements.txt
python main.py
python -m unittest -v
~~~

The default run uses local examples. Results go in `outputs/`. Repeating a command can replace its reports. Use `--out DIRECTORY` to keep runs separate.

## Use your own results

~~~sh
python main.py --card card.json --predictions predictions.csv --threshold 0.5
~~~

Replace all example metadata. Keep the limitations array and document training conditions, dataset provenance, test split, intended uses and limitations. Supply one row per holdout observation with actual (0/1), score (probability of class 1), and optional group. The report includes group confusion counts and metrics. Undefined ratios use null. Thresholds should be set before examining the holdout. Group results with few observations are unstable. Review MODEL_CARD.md before sharing.

Open MODEL_CARD.html for a printable, self-contained card. The same run exports Markdown, a metrics CSV and a JSON report with a checksum of the prediction file.
