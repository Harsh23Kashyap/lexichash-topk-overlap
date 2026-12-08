# Feasibility

Checked 2026-12-06 on an arm64 Mac (macOS 26.7.3), one CPU process, 17 GB free disk at check time.

## Tools

- uv 0.11.31 (Homebrew), managed CPython 3.12.13.
- Locked with environment/uv.lock (sha256 c9f9d26db4a0c9a4e713b09363424c4e8663913cc13bdc9afc20708c540e5107) from environment/pyproject.toml (sha256 029f0e8a08ea48ac920559aed111038712e75d7736dc8ca5d018dcce46e408e1).
- Direct pins: numpy 2.2.6, scikit-learn 1.6.1, pytest 8.3.5; scipy 1.18.1 and threadpoolctl 3.8.0 come in through scikit-learn.

## Install commands used

```
cd environment
UV_PYTHON_PREFERENCE=managed uv lock
uv sync
```

## Inputs

- No downloaded data. Every dataset is simulated from a seed by src/lexisim/sim.py with the parameters in scripts/config.json (sha256 39f6a378637441b2c9f075410e8bb519c4eb1c23e3b1d0ba15fcaf261a42937a).
- The upstream code (https://github.com/gcgreenberg/LexicHash at commit 39eb919453262d8a1c8180ae4b4b26f46ab24b37, no license) is not imported or copied; src/lexisim is written from the paper's description.

## Preflight

- `environment/.venv/bin/python -m pytest -q tests`: 8 passed in 0.78 s (match length against string prefixes, sketch entry against a brute-force lexicographic minimum, reverse complements, simulator and ground truth, runner seal and overwrite refusal, verdict rules).
- One dataset of 1000 reads (499,500 pairs, 100 masks, MinHash k=12 and k=16) took 12.2 to 14.0 s in the baseline run. The sealed run of 8 datasets should take about 2 minutes; this is an estimate from those 3 timings, not a measurement.
- Memory: the largest array is the per-chunk match-length matrix (20,000 pairs by 100 masks), well under 1 GB; peak memory was not measured.
