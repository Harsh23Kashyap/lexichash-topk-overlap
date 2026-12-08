# Ideas

## Candidates

1. Top-j mean aggregation: score a pair by the mean of its j largest per-mask match lengths instead of the max. Mechanism: uses the number of masks that agree, and splits the integer ties of the max. Cost: one sort per pair, same sketches.
2. Count above a length: score by the number of masks whose match length is at least L (for example 14). Mechanism: same evidence as 1, but a hard threshold that needs tuning per error rate.
3. Composition-aware masks: draw masks from the read set's base composition. The paper's supplement reports better results for dataset-specific masks, so the gain is partly known already.
4. Hash-count sweep: test whether the LexicHash gap over MinHash closes between 100 and 1000 hash functions on simulated data, as the paper reports on NCTC. A replication, not a new mechanism.
5. Error-rate sweep: measure how the LexicHash gap changes from 5% to 15% per-base error. Descriptive; no single mechanism to test.

## Novelty check

Not searched (quick depth). The closest paper met in the reading is the LexicHash paper itself (Greenberg, Ravi and Shomorony, Bioinformatics 39(11) btad652, 2023, https://doi.org/10.1093/bioinformatics/btad652), whose Discussion says the max statistic is not claimed optimal and points to a likelihood ratio test, but does not test a top-j aggregation. MinHash-based tools that count matching sketch entries (the Jaccard estimate in the MinHash baseline) use agreement counts, which is the idea behind candidate 1 applied to a different sketch.

## Chosen hypothesis

Candidate 1 with j=10 at m=100 masks. Hypothesis: on simulated long reads with 12% per-base error, the top-10 mean LexicHash score gives a higher AUC-PRC than the paper's max score, because true overlaps produce long matches under many masks and the max keeps only one.

The mechanism check tells two explanations apart. If the gain came only from breaking the integer ties of the max, then the max with ties broken by the top-10 mean (top1_tb10) would recover nearly all of it, and top10 minus top1_tb10 would be near zero. If the gain comes from using agreement across masks, top10 stays above top1_tb10. The outcomes:

- top10 above top1, and top10 above top1_tb10: agreement across masks carries information beyond tie-breaking.
- top10 above top1, but top10 within 0.01 of top1_tb10: the gain is tie-breaking.
- top10 not above top1: the hypothesis fails.

The development slice (seeds 1001 to 1003) already showed top10 above top1 by 0.128 to 0.139 in AUC-PRC; that exposure is recorded in results/exposure-ledger.md and the evaluation uses fresh seeds.
