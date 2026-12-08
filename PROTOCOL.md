# Protocol: top-10 mean aggregation for LexicHash

## Status at registration

UNRUN; locally frozen on 2026-12-06 by `python3 -m prt seal` (results/freeze.json). The development slice (seeds 1001 to 1003) and two smoke tests (seed 99) were seen before the seal and are listed in results/exposure-ledger.md. No evaluation seed has been run.

## Question

Does scoring a read pair by the mean of its 10 longest per-mask LexicHash match lengths, instead of the single longest (the paper's score), raise AUC-PRC for overlap detection at 100 masks?

## Hypothesis

Yes, by at least 0.02 AUC-PRC, because a true overlap produces long matches under many masks while a chance match is long under few, and the max keeps only one mask's evidence. If the gain is real but comes only from splitting the integer ties of the max, the tie-broken max (top1_tb10) will match the top-10 mean within 0.01.

## Data

Simulated reads from src/lexisim/sim.py with scripts/config.json: uniform random genome of 1,000,000 bases; 1000 reads per dataset, lengths uniform on 3000 to 7000 bases, random strand; per-base error 4% substitution, 5% insertion, 3% deletion. Ground truth is exact: pair (i, j) overlaps when a / (l1 + l2 - a) > 0.2, a the shared genome length, the paper's threshold. 499,500 pairs per dataset, of which about 3200 to 3400 were true overlaps on the development slice.

## Evaluation cohort

Dataset seeds 2001 to 2008 (8 datasets), fixed now. The development seeds 1001 to 1003 and the smoke seed 99 are excluded. The size is the smallest that clears the precision floor in the discriminating-power check (results/power-check.json): with a planning SD of 0.0118 (twice the larger development SD of the paired AUC-PRC differences, 0.0059), the 95% t interval half-width is 0.0099 at n=8 and 0.0109 at n=7, against a floor of 0.01. The same check shows the development effects (0.064 for LexicHash over MinHash k=12, 0.133 for top10 over top1) are each more than 6 times that half-width, so the design can show the paper's ordering and resolve the endpoint at this size.

## Methods

For each dataset seed: simulate; draw 100 uniform random masks of length kmax=32 and 100 MinHash seeds from a generator seeded with seed + 10,000,000; sketch each read and its reverse complement; for each pair i < j, compute the 100 per-mask match lengths (longest common prefix in bases) against both orientations of read j and keep the better orientation for each statistic. Statistics: top1 (the max, the paper's LHS), top10 (mean of the 10 largest), top1_tb10 (top1 + top10 / 1000, which orders by the max and breaks its ties by top10), MinHash k=12 and k=16 (fraction of equal entries). Code: src/lexisim/sketch.py, src/lexisim/pipeline.py, run by scripts/run_extension.py, one subprocess and one gzip receipt per dataset.

## Control

top1, the paper's max statistic, on the same sketches, masks, reads and ground truth. It has exactly the same information available as top10, so it is the strongest equally informed control. top1_tb10 is a second control for the mechanism.

## Primary endpoint

Mean over the 8 datasets of AUC-PRC(top10) minus AUC-PRC(top1), AUC-PRC computed as sklearn average_precision_score. Numerical target: mean at least 0.02 with the 95% interval above 0.

## Analysis plan

- Independent unit: the dataset (seed). Pairs within a dataset share reads and are not independent, so no pair-level test is used; each dataset contributes one paired difference.
- Clustering: none beyond the dataset; datasets share no reads or masks.
- Method: paired t interval (95%, n - 1 degrees of freedom) on the 8 per-dataset differences (scripts/analyze.py).
- Minimum detectable effect and size: with planning SD 0.0118, a two-sided 0.05 test at n=8 has about 80% power for a mean difference of about 0.014 (the 95% half-width 0.0099 times about 1.4); the endpoint target is 0.02.
- Discordant-pair floor: at least 7 of 8 datasets must show top10 above top1 for "supported" to be reported without a caveat; fewer is reported as a sign disagreement next to the verdict.
- Equivalence margin for a tie: 0.01 AUC-PRC. Tie when the whole 95% interval lies inside plus or minus 0.01.
- Verdicts: supported (interval above 0 and mean at least 0.02), tie, refuted (interval below 0), otherwise inconclusive.
- Mechanism check (one): the paired interval of AUC-PRC(top10) minus AUC-PRC(top1_tb10). Above 0.01 with the interval above 0 means agreement across masks adds information beyond tie-breaking; inside plus or minus 0.01 means the gain is tie-breaking.
- Seeds: dataset seeds 2001 to 2008; mask and MinHash seeds derived as above; PYTHONHASHSEED=0.
- Inconclusive also when fewer than 8 datasets complete.

## Secondary measures

- AUC-ROC difference, top10 minus top1.
- Paper ordering on fresh seeds: AUC-PRC and AUC-ROC of top1 minus MinHash k=12.
- Number of datasets (of 8) where the positive-negative tie rate is lower under top10 than under top1.
- Seconds per dataset from the receipts.

## Costs

About 13 s of one CPU per dataset in the baseline, so about 2 minutes for 8 datasets plus subprocess start-up (estimate). No downloads, under 50 MB of outputs expected.

## Rerun tolerance

The pipeline is deterministic given the seeds and the locked environment. A clean rerun must reproduce every per-dataset AUC to within 1e-9; any larger difference is a reproducibility failure to report.

## Failure handling

The runner refuses to start without an intact seal or when results/extension exists. A dataset whose subprocess fails is recorded in progress.jsonl and its receipt is kept; the analysis then reports inconclusive. A fix is written as AMENDMENT-1.md and run into a new directory; the first results stay in place.

## Validation scope

Validation covers simulated reads only. It does not show that the gain holds on real PacBio reads, with DALIGNER ground truth, at 1000 masks, at other error rates, or for the prefix-tree search of Section 2.2, which returns only top pairs and is not evaluated here. A separate validator should recompute AUC-PRC from raw scores without importing src/lexisim.

## Unrun

- The sealed evaluation, from the toolkit directory: `python3 -m prt heavy -- ../projects/lexichash-topk-overlap/environment/.venv/bin/python ../projects/lexichash-topk-overlap/scripts/run_extension.py`
- The analysis, from the package root: `environment/.venv/bin/python scripts/analyze.py`
- A literature search for later work on LexicHash aggregation (quick depth).
- 1000 masks, real NCTC reads, and the MinHash k grid 7 to 16.
