# Claims

Every sentence and number meant for the site or the email. Machine-readable copy with display values: claims.json.

| ID | Claim | Label | Evidence |
|---|---|---|---|
| C1 | On 8 of 8 simulated datasets of 1000 reads, averaging the 10 longest LexicHash matches beat the paper's max score on AUC-PRC. | actual local execution, simulated reads | results/extension/analysis.json, results/extension/datasets.json |
| C2 | Mean AUC-PRC gain 0.138, 95% interval 0.134 to 0.142, n = 8 datasets; the registered target of 0.02 was met. | actual local execution, sealed protocol | results/extension/analysis.json, PROTOCOL.md |
| C3 | Mean AUC-PRC was 0.802 for the top-10 mean against 0.664 for the max on the same sketches. | mean over 8 datasets computed from per-dataset values | results/extension/datasets.json |
| C4 | Each dataset has 499,500 pairs, of which 3301 to 3441 are true overlaps, with 100 masks. | actual local execution | results/extension/datasets.json, PROTOCOL.md |
| C5 | Breaking the max score's ties by the top-10 mean gave 0.724 mean AUC-PRC, a gain of 0.060 over the max; the top-10 mean was a further 0.078 higher (interval 0.074 to 0.082, 8 of 8). | registered mechanism check | results/extension/analysis.json |
| C6 | The positive-negative tie rate was lower under the top-10 mean in 8 of 8 datasets (0.0076 against 0.0276 on average). | actual local execution | results/extension/analysis.json, results/extension/datasets.json |
| C7 | AUC-ROC rose by 0.0068 (interval 0.0058 to 0.0078) from a max-score AUC-ROC near 0.97. | secondary measure | results/extension/analysis.json |
| C8 | The paper's ordering held on fresh seeds: the max beat MinHash k=12 by 0.053 AUC-PRC (interval 0.043 to 0.062) and 0.040 AUC-ROC, 8 of 8 datasets. | secondary measure | results/extension/analysis.json |
| C9 | The paper reports AUC-PRC 0.85 for LexicHash on NCTC2218 against 0.73 for MinHash k=12; our simulated data give lower absolute values. | reported by the paper (Fig. 5a) | BASELINE_FIDELITY.md |
| C10 | On development seeds, LexicHash beat MinHash k=12 on AUC-PRC in 3 of 3 datasets, mean gap 0.064. | development slice | BASELINE_FIDELITY.md, results/baseline/dev_slice.json |
| C11 | An independent validator passed 26 of 26 checks and rejected 8 of 8 planted corruptions. | validator | results/extension-validation.json |
| C12 | A clean rerun matched 120 of 120 compared values at 1e-9 with 0 differences. | clean rerun | results/rerun.json |
| C13 | Each dataset took 14.0 to 17.9 seconds on one CPU. | receipts | results/extension/datasets.json |
| C14 | All reads are simulated: a random genome of 1,000,000 bases with 12% per-base error, not real PacBio reads and not DALIGNER ground truth. | study design limit | PROTOCOL.md, scripts/config.json |
| C15 | Not run: real NCTC reads, 1000 masks, the MinHash k grid 7 to 16, the prefix-tree search, and AUC recomputed from per-pair scores. | unrun | PROTOCOL.md, results/extension-validation.json |

The result does not contradict the paper. The paper's ordering (LexicHash above MinHash k=12) was reproduced, and the extension is a change of score on top of the paper's sketches.
