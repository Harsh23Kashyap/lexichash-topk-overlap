# Averaging LexicHash matches: a study on simulated reads

An independent study of LexicHash (Greenberg, Ravi and Shomorony, "LexicHash: sequence similarity estimation via lexicographic comparison of hashes", Bioinformatics 2023, doi:10.1093/bioinformatics/btad652). LexicHash scores a read pair by the longest prefix match over its hash masks. The question: does averaging the 10 longest matches rank true overlaps better than the max?

## Finding

On 8 of 8 sealed simulated datasets (1000 reads each, 499,500 pairs each, 3301 to 3441 true overlaps, 100 masks), the top-10 mean beat the max on AUC-PRC in every dataset. The mean difference was 0.138 (95% paired t interval 0.134 to 0.142, n = 8). The control, the paper's max score on the same sketches, reads and ground truth, scored 0.664 mean AUC-PRC against 0.802. Breaking the max score's ties by the top-10 mean explains 0.060 of the gain; 0.078 remains. Main limit: the reads are simulated, not the paper's PacBio NCTC reads.

## What was done

- Reproduced (direction only): the paper's ordering, LexicHash above MinHash k=12 on AUC-PRC, held on 3 of 3 development seeds and 8 of 8 sealed seeds (mean gap 0.053 on the sealed seeds). Absolute values differ from the paper's because the data differ.
- Extended and measured: the top-10 mean and a tie-breaking control, under a protocol sealed before the run (PROTOCOL.md, results/freeze.json).
- Application: the site in `website/` shows each dataset's scores, a compare view, step-through playback and a JSON export with provenance.

## Run it

Needs uv and Python 3.12 (see `environment/README.md`).

```
cd environment && uv sync --frozen && cd ..
environment/.venv/bin/python -m pytest -q tests
environment/.venv/bin/python scripts/run_extension.py    # refuses if results/extension exists
environment/.venv/bin/python scripts/analyze.py
environment/.venv/bin/python scripts/rerun_clean.py      # clean rerun and comparison
```

The validator (`validate/validate_extension.py`) refuses to overwrite its saved record. Site: `cd website && npm ci && npm run build && npm run check && npm run preview`.

## Evidence labels

Results are labelled `actual local execution` (sealed run), `separately implemented local validation` (26 of 26 checks, 8 of 8 planted corruptions rejected), `clean rerun` (120 of 120 values matched at 1e-9) and `locally QA checked` (site, 39 of 39 checks). CLAIMS.md lists every claim with its label and evidence.

## Limits

- Simulated reads only: a random 1,000,000-base genome with 12% per-base error and exact ground truth, not DALIGNER labels.
- 100 masks only; MinHash k of 12 and 16 only.
- The paper's prefix-tree search was not evaluated, and the top-10 mean may not fit it unchanged.
- No per-pair scores were saved, so the validator did not recompute AUCs from pairs.
- No literature search on later LexicHash score aggregation, so novelty is unchecked.

## Licenses and credits

Our code and text: MIT (LICENSE). Data and third-party terms: DATA_AND_LICENSES.md and THIRD_PARTY_NOTICES.md. The upstream LexicHash code has no license, so none of it is included; `src/lexisim` is a fresh reimplementation from the paper.

Built by Harsh Kashyap.

An independent study of LexicHash; not affiliated with or endorsed by its authors.

## Running the scripts from this repository

The scripts import one helper module, prt.integrity (file hashes and run receipts), which is included in vendor/prt/. Run them from the repository root with PYTHONPATH=vendor, for example `PYTHONPATH=vendor python3 -B scripts/<script>.py`. Where a command above sets PYTHONPATH=../../toolkit, use PYTHONPATH=vendor instead.
