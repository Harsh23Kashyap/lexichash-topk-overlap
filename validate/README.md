# validate

`validate_extension.py` checks the sealed run from its raw outputs, PROTOCOL.md and the seal, without importing `src/lexisim` or `scripts/`. It writes `results/extension-validation.json` in exclusive mode, so it refuses to run again while that record exists. The recorded run passed 26 of 26 checks and rejected 8 of 8 planted corruptions.

Limit: the run saved no per-pair scores, so AUCs are checked for consistency, not recomputed from pairs.
