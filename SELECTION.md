# Paper selection

Checked 2026-12-06. Speed-first rule: at most 2 candidates, take the first that passes the gate. Candidate 1 passed, so no further papers were surveyed.

## Candidate 1: LexicHash: sequence similarity estimation via lexicographic comparison of hashes

- Venue and year: Bioinformatics 39(11), btad652, 2023. DOI 10.1093/bioinformatics/btad652.
- Authors: Grant Greenberg, Aditya Narayan Ravi, Ilan Shomorony. Shomorony is last author. All three are listed in the article's contributor information as Department of Electrical and Computer Engineering, University of Illinois at Urbana-Champaign. The paper is listed on his publications page as [J20].
- Open access: CC BY (Europe PMC record PMC10628434), full text at https://pmc.ncbi.nlm.nih.gov/articles/PMC10628434/
- Code: https://github.com/gcgreenberg/LexicHash, commit 39eb919453262d8a1c8180ae4b4b26f46ab24b37 (2024-03-23). Pure Python (numpy, pyfastx, sympy; the metrics module also imports pandas and scikit-learn). No LICENSE file in the repository. The code may be read and run only inside private/; public code must be a fresh reimplementation of the mechanism described in the paper.
- Data: the repository ships NCTC1080 PacBio reads (1003 reads, mean length 12,788 bases, 3.98 MB gzip) with a DALIGNER ground-truth file (10,514 rows), and a P. falciparum set. The paper's data statement points the NCTC sets to https://github.com/TavorB/spectral_jaccard_similarity, which also has no LICENSE file on either default branch name tried; the reads come from the public NCTC 3000 project. Synthetic reads with known overlaps avoid the license question and are the planned public dataset.
- Feasibility gate
  - Authorship: pass (last author, Illinois affiliation stated in the article).
  - Access: pass (CC BY full text; the PDF route is blocked by a bot check, the JATS XML and all 8 figure images were obtained).
  - Artifact: pass with a restriction (unlicensed code, private use only; the mechanism is short enough to reimplement: XOR masks, minimum over kmax-mers, longest common prefix of the min-hashes).
  - Data: pass (public reads plus a synthetic generator written fresh).
  - Compute fit: pass. The reproduced result is Section 3.1 (AUC of precision-recall and ROC, LexicHash versus MinHash, 100 hash functions, about 1000 reads). For 1003 reads with reverse complements that is about 1 million pair scores over 100-entry sketches, which numpy handles in minutes on one CPU. The timing study (Section 3.2, 80 CPUs, 113,378 reads) is excluded as a wall-clock study.
  - Scale: pass. The paper already runs at n of about 1000 reads per dataset, so the effect is claimed at the scale that fits here.
- Substance scores
  - Scientific value 22/30: a clear, testable claim (removing the choice of k in MinHash) with a stated 20.9% mean AUC-PRC gain over 40 datasets.
  - Centrality 20/25: computational biology and sketching, one of his main threads; it builds on his own information-theory work with Kamath.
  - Headroom 15/20: the paper names open directions (dataset-specific masks, weighted masks, the LHS statistic not being a likelihood ratio test) and the MinHash baseline is deliberately vanilla.
  - Scale invariance 13/15: experiments are already at about 1000 reads.
  - Application and fit 8/10: pip-only Python, public or synthetic data, CPU.
  - Total 78/100.

## Candidate 2: Fast multiple sequence alignment via multi-armed bandits

- Venue and year: Bioinformatics 40 (ISMB supplement), i328 to i336, 2024. DOI 10.1093/bioinformatics/btae225. Authors Kayvon Mazooji and Ilan Shomorony.
- Code: https://github.com/ilanshom/adaptiveMSA, GPL-3.0 per the repository metadata (LICENSE file not read, since candidate 1 had already passed).
- Gate: not evaluated in full. The code is a modified UPP that needs bundled HMMER and pplacer binaries and a SEPP installation, which is close to the compile-from-source toolchain the card says to avoid, and its headline result is a runtime reduction, which is a wall-clock timing study.

## Chosen paper

Chosen paper: LexicHash (candidate 1), because it passed every gate item with pip-only code, data that ships with the code or can be simulated, and a primary experiment (AUC-PRC of LexicHash versus MinHash on about 1000 reads) that is not a timing study.
