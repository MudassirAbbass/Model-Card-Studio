# Model Card Studio

Prepare a model card with provenance, intended use, exclusions, limitations and reproducible evaluation results. The proof shows the relationship between the threshold and the metrics attached to the document.

[MiniLM L6 · int8](study.py) · UCI Sentiment · [Command-line guide](guide/cli.md) · [Run locally](#run-locally)

![Model Card Studio — Card proof](guide/screenshots/card-proof.jpg)

## Publish an evaluation record

Enter an owner and set a threshold. Generate the proof and inspect the overall and source-specific counts under **Evaluation slices**. Download the generated card and holdout scores. **Write a card** opens a field-by-field editor for your own model and CSV predictions.

![Model Card Studio — Evaluation slices](guide/screenshots/evaluation-slices.jpg)

## Write a card

Edit the model description and paste binary predictions. Set the threshold and run. Inspect the subgroup metrics and download the printable HTML, Markdown or CSV.

![Model Card Studio — Write a card](guide/screenshots/write-a-card.jpg)

See the [CLI guide](guide/cli.md) for inputs, commands and optional dependencies.

## Where the numbers come from

The reference example fits a sentiment direction using 28 sentences per source and holds out 12 per source. Predictions use a logistic transformation of the centered MiniLM projection. The sample is small and ordered. Metrics are descriptive, and an authored card still requires human review.

### Included reference run

**Fit** 84 · **Held out** 36 · **Groups** 3

The [reference report](reference.json) opens before the first run. Screenshots show fresh local runs. Measurements can vary between machines.

### Files to keep

Download MODEL_CARD.md or printable MODEL_CARD.html. The files metrics.csv, holdout.csv and evaluation.json preserve the calculations behind the proof. Use the saved-run menu to reopen a result. Download the files you need before deleting a run or signing out.

## Run locally

Use Python 3.12 in a fresh environment. The first setup needs internet access for packages and checksum-verified assets.

~~~sh
git clone https://github.com/MudassirAbbass/Model-Card-Studio.git
cd Model-Card-Studio
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-service.txt
python fetch_assets.py
python server.py
~~~

On Windows, run `Setup.cmd` once and then `Start.cmd`. In PowerShell, the activation command is `.\.venv\Scripts\Activate.ps1`.

Open [localhost on port 8932](http://127.0.0.1:8932/). The service binds to loopback by default. Set `PORT` to change the port. In VS Code, open [Model-Card-Studio.code-workspace](Model-Card-Studio.code-workspace) and use **Terminal → Run Task** after setup.

## Verification

Run `python -m unittest -v` for the 11 Python tests. To exercise the interface, keep the local server running on its default port. In a second terminal at the repository root, run the following with Node.js and npm installed.

~~~sh
npm install --no-save --package-lock=false playwright
npx playwright install chromium
node tests/workflow.cjs
~~~

The browser test runs **Card proof**, opens **Evaluation slices**, submits the example in **Write a card**, downloads an artifact and checks saved results and narrow-screen layout. It removes its test runs on success. Set `CAPTURE=1` to refresh the three screenshot files.

## Code and storage

- [frontend/](frontend/) contains the browser interface. [server.py](server.py) serves it with Flask and Waitress, manages sessions and indexes runs in SQLite.
- [study.py](study.py) runs MiniLM L6 · int8 on UCI Sentiment. [fetch_assets.py](fetch_assets.py) defines asset URLs and SHA-256 checks.
- [app.py](app.py) handles inputs for **Write a card**. [main.py](main.py) is the corresponding CLI. Run `python app.py` for that workflow alone.
- Local assets live in `assets/`. Service files stay under `outputs/service/` unless `DATA_DIR` is set. The browser cookie identifies the session. The service retains up to 50 runs per session and cleans expired runs after seven days. Files are unencrypted. Use non-sensitive data only.

The [Dockerfile](Dockerfile) uses internal port 8080 and `/data`. For private network hosting, configure `WORKSPACE_KEY` with at least 24 random characters, terminate TLS, enable `SECURE_COOKIES=1` and use one process per writable data directory. The shared key is a workspace gate. It does not provide per-user accounts. `PUBLIC_DEMO=1` restricts custom uploads when no key is set.

## Data and model credits

- [Sentiment Labelled Sentences](https://archive.ics.uci.edu/dataset/331/sentiment+labelled+sentences), Kotzias et al., CC BY 4.0. First 40 records each from Amazon, Yelp and IMDb.
- [Xenova MiniLM](https://huggingface.co/Xenova/all-MiniLM-L6-v2), quantized all-MiniLM-L6-v2 from sentence-transformers. Attention-masked mean pooling, 128-token limit, unit normalization.
- Model and dataset downloads are pinned by SHA-256. Upstream licences and attribution requirements continue to apply. [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)
