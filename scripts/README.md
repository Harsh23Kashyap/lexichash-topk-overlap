# scripts

Run from the package root with `environment/.venv/bin/python`.

- `run_baseline.py`: development seeds 1001 to 1003; refuses if `results/baseline/dev_slice.json` exists.
- `run_extension.py`: the sealed cohort, seeds 2001 to 2008; checks the seal and refuses if `results/extension` exists.
- `analyze.py`: writes `results/extension/analysis.json` from the per-dataset results.
- `rerun_clean.py`: the clean rerun into `results/rerun-1/` and the comparison in `results/rerun.json`.
- `config.json`: the run settings named in PROTOCOL.md.
