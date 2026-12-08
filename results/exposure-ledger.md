# Exposure ledger

Every look at outcome data before the seal, newest last.

| Date | What ran | Seeds | Reads per dataset | What was seen | Purpose |
|---|---|---|---|---|---|
| 2026-12-06 | pipeline smoke test (code check) | 99 | 40 (genome 30,000) | AUC-PRC top1 0.876, top10 0.938, MinHash k=12 0.773; tie rate top1 0.028, top10 0.007 | confirm the code runs; seed 99 is excluded from every cohort |
| 2026-12-06 | development-slice baseline, scripts/run_baseline.py | 1001, 1002, 1003 | 1000 (genome 1,000,000) | all of results/baseline/dev_slice.json, including top10 against top1 (AUC-PRC gains 0.128, 0.130, 0.139) | baseline fidelity and the discriminating-power check; these seeds are excluded from the evaluation cohort |
| 2026-12-06 | smoke test of the added top1_tb10 statistic | 99 | 40 (genome 30,000) | top1_tb10 AUC-PRC 0.901 | code check only |
