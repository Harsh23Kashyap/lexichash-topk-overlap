# Environment setup

Needs uv (https://docs.astral.sh/uv/) and network access the first time, to fetch CPython 3.12 and the locked wheels.

```
cd environment
uv sync --frozen
.venv/bin/python -m pytest -q ../tests
```

`uv sync --frozen` installs exactly the versions in uv.lock. The run scripts import the toolkit's integrity helpers (`prt.integrity`) from `../../toolkit` relative to the package, or from the directory in the `PRT_TOOLKIT` environment variable.

Run the baseline and the sealed evaluation from the package root:

```
environment/.venv/bin/python scripts/run_baseline.py     # refuses if results/baseline/dev_slice.json exists
environment/.venv/bin/python scripts/run_extension.py    # refuses without an intact seal or if results/extension exists
environment/.venv/bin/python scripts/analyze.py
```
