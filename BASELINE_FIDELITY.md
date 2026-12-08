# Baseline fidelity

Written 2026-12-06 before the baseline ran. The Verdict section is filled after the run.

## Reported

Greenberg, Ravi and Shomorony, Bioinformatics 39(11) btad652, Section 3.1, Figs 5 and 6, 100 hash functions, kmax 32:

- NCTC2218 (Fig. 5a, b): AUC-PRC 0.85 LexicHash against 0.73 MinHash k=12; AUC-ROC 0.98 LexicHash against 0.94 for the best MinHash (k=10).
- Over 40 NCTC datasets against MinHash k=12: mean AUC-PRC up 20.9% and mean AUC-ROC up 14.7% (the text does not say relative or absolute). Fig. 6b shows per-dataset AUC-PRC differences (LexicHash minus MinHash) mostly between about 0.05 and 0.20, read from the image.
- Ordering to reproduce: LexicHash above MinHash k=12 on AUC-PRC and AUC-ROC.

The authors release code and two read sets but no per-pair scores, curves or logs, so there is no released output to replay. This baseline is therefore the smallest run that can show the reported ordering, on a development slice only.

## Ours

- Code: a fresh reimplementation in src/lexisim (the upstream repository has no license). Masks are uniform random over ACGT; the LexicHash score of a pair is the maximum over masks of the longest common prefix of the two sketch entries, best of the two orientations of the second read. MinHash uses splitmix64 of the k-mer XOR a per-function seed, no canonical k-mers, best of two orientations, score is the fraction of equal entries.
- Data: simulated reads, not PacBio NCTC reads. Uniform random genome of 1,000,000 bases; 1000 reads per dataset, length uniform on 3000 to 7000 bases, random strand; per-base error 4% substitution, 5% insertion, 3% deletion (12% total, chosen to resemble PacBio CLR, not fitted to the NCTC data). Expected true overlaps per read about 6.7 of 999 (0.67%), inside the paper's 0.5 to 2% band.
- Ground truth: exact genome intervals, overlap when a / (l1 + l2 - a) > 0.2, the paper's threshold. The paper used DALIGNER alignments, which miss some true overlaps; ours has no such noise.
- MinHash k: 12 (the paper's headline comparison) and 16 only, not the full 7 to 16 grid.
- Development slice: dataset seeds 1001, 1002, 1003 (3 datasets). The evaluation seeds in PROTOCOL.md are disjoint from these.
- AUC-PRC is sklearn average_precision_score, AUC-ROC is roc_auc_score, as in the upstream metrics module.

## Tolerance

Stated before running. Because the data are synthetic, absolute AUC values are not expected to match the NCTC numbers, so the tolerance is on the ordering and the sign of the gap:

- Pass: LexicHash AUC-PRC above MinHash k=12 AUC-PRC on 3 of 3 development datasets, the mean AUC-PRC difference is at least 0.02, and LexicHash AUC-ROC is above MinHash k=12 AUC-ROC on at least 2 of 3.
- Reported for context only, not part of pass or fail: whether the mean AUC-PRC difference falls inside the 0.05 to 0.20 band read from Fig. 6b.
- Fail: any other outcome. A fail stops the extension design and is recorded here with the per-dataset numbers.

## Verdict

Ran 2026-12-06 with `python3 -m prt heavy -- environment/.venv/bin/python scripts/run_baseline.py`, about 13 seconds per dataset. Output: results/baseline/dev_slice.json and results/baseline/progress.jsonl. Label: actual local execution, on a development slice of simulated reads.

| Seed | True overlaps / pairs | LexicHash AUC-PRC | MinHash k=12 AUC-PRC | MinHash k=16 AUC-PRC | LexicHash AUC-ROC | MinHash k=12 AUC-ROC |
|---|---|---|---|---|---|---|
| 1001 | 3216 / 499,500 | 0.666 | 0.603 | 0.470 | 0.968 | 0.923 |
| 1002 | 3423 / 499,500 | 0.676 | 0.605 | 0.475 | 0.967 | 0.930 |
| 1003 | 3278 / 499,500 | 0.681 | 0.621 | 0.496 | 0.973 | 0.930 |

- LexicHash above MinHash k=12 on AUC-PRC in 3 of 3 datasets; mean difference 0.064 (at least 0.02 required). AUC-ROC higher in 3 of 3.
- Within tolerance: the reported ordering is reproduced on this slice.
- Context only: the mean AUC-PRC gap of 0.064 falls inside the 0.05 to 0.20 band read from Fig. 6b. Absolute AUC-PRC values (about 0.67 for LexicHash) sit below the NCTC2218 value of 0.85; the data and ground truth differ, so this is not a discrepancy against a matched setting.
- Not covered: real PacBio reads, DALIGNER ground truth, MinHash k values other than 12 and 16, and 1000 hash functions.
