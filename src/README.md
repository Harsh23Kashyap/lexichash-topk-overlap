# src/lexisim

A fresh reimplementation of the LexicHash mechanism described in the paper (XOR masks over k-mers, the minimum per mask, longest common prefix of the minimum hashes), plus MinHash and the read simulator.

- `sim.py`: random genome, reads with 12% per-base error, exact overlap ground truth.
- `sketch.py`: LexicHash and MinHash sketches, per-mask match lengths and per-pair scores (`pair_stats`).
- `pipeline.py`: `run_dataset` runs one seed end to end and reports AUC-PRC, AUC-ROC and the tie rate per method.

None of the unlicensed upstream code is copied here. Tests: `environment/.venv/bin/python -m pytest -q tests`.
