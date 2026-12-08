# Gap

## Demonstrated

LexicHash (Greenberg, Ravi and Shomorony, Bioinformatics 2023, btad652) sketches each read with m random masks and scores a pair by the maximum, over masks, of the longest common prefix of the two lexicographically first kmax-mers. On 40 NCTC PacBio datasets of about 1000 reads each, with DALIGNER ground truth and an alignment-fraction threshold of 0.2, it raised mean AUC-PRC by 20.9% and mean AUC-ROC by 14.7% over vanilla MinHash with k=12 at 100 hash functions (Section 3.1, Fig. 6). On NCTC2218 the AUC-PRC was 0.85 against 0.73. The comparison assumes a vanilla MinHash (no canonical k-mers, no MHAP or minimap2 heuristics) and uniform random masks.

## Reproducible here

The Section 3.1 ordering, on simulated reads with exact ground truth and a fresh reimplementation, at 1000 reads and 100 hash functions. The baseline on 3 development datasets reproduced it: LexicHash AUC-PRC above MinHash k=12 in 3 of 3, mean gap 0.064 (BASELINE_FIDELITY.md). The Section 3.2 timing study on 113,378 reads and 80 CPUs is out of scope, and the NCTC reads ship in an unlicensed repository, so the public runs use simulated data only.

## Weakness

The score keeps one number per pair: the single longest match across all m masks. The paper's Discussion says this max statistic is not claimed optimal and that a likelihood ratio test would be if the score distributions were known. Two consequences follow from the definition. First, the score is an integer between 0 and kmax, so many positive and negative pairs tie; on the development slice 2.4% to 2.9% of (true, false) pairs had equal max scores. Second, a true overlap tends to produce long matches under many masks, while a chance match is long under few, and the max discards that count.

## Prior work

Within the paper: Section 4 names dataset-specific and weighted masks and a likelihood-ratio statistic as directions, without testing another aggregation over masks. The paper compares against MinHash, FracMinHash, strobemers and minimizers but always with its max score for LexicHash. A literature search for later work on LexicHash aggregation was not run (quick depth), so whether a later paper already tested a top-j mean is unknown.

## Outcomes

- Useful: on fresh seeds, replacing the max with the mean of the 10 largest per-mask match lengths raises AUC-PRC by at least 0.02 with a 95% interval above zero, and the mechanism check separates tie-breaking from extra information.
- Tie: the 95% interval of the AUC-PRC difference lies inside plus or minus 0.01.
- Failure: the interval lies below zero, or the run fails the seal or completes fewer than 8 datasets.
