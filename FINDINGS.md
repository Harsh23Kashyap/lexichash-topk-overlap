# Findings

LexicHash (Greenberg, Ravi and Shomorony, Bioinformatics 2023, btad652) scores a read pair by the longest match over its hash masks. This study asked whether averaging the 10 longest matches gives a better overlap ranking. All numbers come from actual local execution on simulated reads, not real PacBio reads.

## Primary result

On 8 of 8 sealed evaluation datasets (seeds 2001 to 2008, 1000 reads each, 499,500 pairs each, 3301 to 3441 true overlaps per dataset, 100 masks), the top-10 mean beat the paper's max score on AUC-PRC in every dataset.

- Mean AUC-PRC difference, top-10 mean minus max: 0.138, 95% paired t interval 0.134 to 0.142, n = 8 datasets.
- The registered target was a mean of at least 0.02 with the interval above 0. The verdict is supported, with no amendments.
- Mean AUC-PRC: 0.802 for the top-10 mean against 0.664 for the max (the control, same masks, sketches, reads and ground truth).

## Mechanism check

The max score takes integer values, so many pairs tie. Ordering by the max and breaking ties by the top-10 mean (top1_tb10) gave a mean AUC-PRC of 0.724.

- Tie-breaking alone, top1_tb10 minus max: 0.060 (interval 0.059 to 0.061, 8 of 8 positive).
- Top-10 mean minus top1_tb10: 0.078 (interval 0.074 to 0.082, 8 of 8 positive).
- The registered rule was that a gap above 0.01 with the interval above 0 means agreement across masks adds information beyond tie-breaking. That held. About 0.06 of the 0.138 gain comes from splitting ties, and the remaining 0.078 does not.
- The positive-negative tie rate was lower under the top-10 mean in 8 of 8 datasets (mean 0.0076 against 0.0276 for the max).

## Secondary results

- AUC-ROC, top-10 mean minus max: 0.0068 (interval 0.0058 to 0.0078, 8 of 8 positive). AUC-ROC was already near 0.97 for the max, so the room for gain is small.
- The paper's ordering held on fresh seeds. Max minus MinHash k=12: AUC-PRC 0.053 (interval 0.043 to 0.062), AUC-ROC 0.040 (interval 0.038 to 0.043), 8 of 8 positive on both. This agrees with the paper's direction. Absolute values differ from the paper's NCTC2218 numbers (AUC-PRC 0.85 for LexicHash) because the data and ground truth differ.
- Seconds per dataset: 14.0 to 17.9 on one CPU.

## Checks

- Baseline on development seeds 1001 to 1003: LexicHash above MinHash k=12 on AUC-PRC in 3 of 3, mean gap 0.064, within the tolerance stated before the run.
- An independent validator, which imports none of the study code, passed 26 of 26 checks and rejected 8 of 8 planted corruptions.
- A clean rerun reproduced 120 of 120 compared values (15 fields on 8 datasets) at 1e-9 with 0 differences.

## What failed

Nothing in the sealed run failed: 8 of 8 datasets completed with exit 0. A first validator attempt crashed while writing its record. The truncated fragment was deleted before the real validation run, and that run is the one recorded.

## Limits

- Simulated reads only: uniform random genome of 1,000,000 bases, 12% per-base error. Not real PacBio NCTC reads, and not DALIGNER ground truth. The paper's DALIGNER labels carry noise that this exact ground truth does not.
- 100 masks only. Not 1000 masks, other error rates, or MinHash k values other than 12 and 16.
- The prefix-tree search of the paper's Section 2.2 returns only top pairs and was not evaluated. The top-10 mean needs all 100 per-mask match lengths per pair, so it may not fit that search without changes.
- The run saved no per-pair scores, so the validator checked the reported AUCs for consistency but did not recompute them from pairs.
- No literature search was done for later work on LexicHash score aggregation, so novelty is unchecked.

## Unrun

- A validator that recomputes AUC from per-pair scores, which first needs the pipeline to save those scores.
- Real NCTC reads with DALIGNER ground truth, 1000 masks, and the MinHash k grid 7 to 16.
- A literature search on LexicHash aggregation.
