"""Primary and secondary analysis of results/extension/datasets.json, as fixed in PROTOCOL.md."""
import json
import os
import sys

import numpy as np
from scipy import stats

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.environ.get("PRT_TOOLKIT", os.path.join(PKG, "..", "..", "toolkit")))
from prt import integrity  # noqa: E402

MARGIN = 0.01
TARGET = 0.02


def paired(ds, a, b, metric="auc_prc"):
    d = np.array([x[a][metric] - x[b][metric] for x in ds])
    n = len(d)
    hw = stats.t.ppf(0.975, n - 1) * d.std(ddof=1) / np.sqrt(n)
    return {"n": n, "mean": float(d.mean()), "ci95": [float(d.mean() - hw), float(d.mean() + hw)],
            "n_positive": int((d > 0).sum()), "diffs": d.tolist()}


def verdict(p):
    lo, hi = p["ci95"]
    if lo > 0 and p["mean"] >= TARGET:
        return "supported"
    if -MARGIN < lo and hi < MARGIN:
        return "tie"
    if hi < 0:
        return "refuted"
    return "inconclusive"


def main():
    with open(os.path.join(PKG, "results", "extension", "datasets.json")) as f:
        run = json.load(f)
    ds = run["datasets"]
    if run["failed"] or len(ds) < 8:
        sys.exit(f"fewer than 8 completed datasets ({len(ds)}); verdict is inconclusive by protocol")
    prim = paired(ds, "top10", "top1")
    out = {
        "primary_top10_minus_top1_prc": dict(prim, verdict=verdict(prim)),
        "mechanism_top10_minus_top1_tb10_prc": paired(ds, "top10", "top1_tb10"),
        "mechanism_tb10_minus_top1_prc": paired(ds, "top1_tb10", "top1"),
        "tie_rate_lower_under_top10": int(sum(x["top10"]["tie_rate_pos_neg"] < x["top1"]["tie_rate_pos_neg"] for x in ds)),
        "secondary_top10_minus_top1_roc": paired(ds, "top10", "top1", "auc_roc"),
        "secondary_top1_minus_minhash_k12_prc": paired(ds, "top1", "minhash_k12"),
        "secondary_top1_minus_minhash_k12_roc": paired(ds, "top1", "minhash_k12", "auc_roc"),
    }
    with integrity.open_new(os.path.join(PKG, "results", "extension", "analysis.json")) as f:
        json.dump(out, f, indent=1)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
