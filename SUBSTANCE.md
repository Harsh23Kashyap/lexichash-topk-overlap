# Substance

## What an expert learns

On simulated 12%-error reads with 100 masks, scoring a LexicHash pair by the mean of its 10 longest per-mask matches instead of the max raised AUC-PRC by 0.138 (interval 0.134 to 0.142, 8 of 8 datasets), and 0.078 of that gain remains after the max's integer ties are broken.

## Strongest objection

The data are simulated with a uniform random genome and exact ground truth. Real PacBio reads have repeats and DALIGNER labels carry noise, and either could shrink the gain. The top-10 mean also needs all 100 match lengths per pair, which the paper's prefix-tree search does not provide, so the gain may cost the method its speed. Neither point was tested here.

## Auditor verdict

Accept. All 15 claims trace to sealed, validated outputs and every display value recomputes from results/extension/datasets.json and analysis.json. The finding is narrow and stated as narrow: simulated reads only, speed cost and real-data transfer untested, both named in the objection above and in the site limits.
