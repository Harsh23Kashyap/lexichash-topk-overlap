"""One dataset end to end: simulate, sketch, score all pairs, report AUC-PRC and AUC-ROC."""
import numpy as np
from sklearn.metrics import average_precision_score, roc_auc_score

from . import sim, sketch


def run_dataset(seed, cfg):
    reads, spans = sim.simulate(seed, cfg["genome_len"], cfg["n_reads"], cfg["len_lo"], cfg["len_hi"],
                                cfg["p_sub"], cfg["p_ins"], cfg["p_del"])
    y = sim.truth(spans, cfg["min_frac"])
    rc = [sim.revcomp(r) for r in reads]
    rng = np.random.default_rng(seed + 10_000_000)
    masks = sketch.lexichash_masks(rng, cfg["n_hash"], cfg["kmax"])
    lf = np.stack([sketch.lexichash_sketch(r, masks, cfg["kmax"]) for r in reads])
    lr = np.stack([sketch.lexichash_sketch(r, masks, cfg["kmax"]) for r in rc])
    scores = sketch.pair_stats(lf, lr, "lexic", cfg["kmax"], tuple(cfg["top"]))
    for k in cfg["minhash_k"]:
        seeds = sketch.minhash_seeds(rng, cfg["n_hash"])
        mf = np.stack([sketch.minhash_sketch(r, seeds, k) for r in reads])
        mr = np.stack([sketch.minhash_sketch(r, seeds, k) for r in rc])
        scores[f"minhash_k{k}"] = sketch.pair_stats(mf, mr, "minhash")["jaccard"]
    if 1 in cfg["top"] and 10 in cfg["top"]:
        # max with ties broken by the top-10 mean; top1 is an integer and top10 / 1000 < 0.04
        scores["top1_tb10"] = scores["top1"] + scores["top10"] / 1000.0
    rec = {"seed": seed, "n_pairs": int(len(y)), "n_pos": int(y.sum())}
    for name, s in scores.items():
        rec[name] = {"auc_prc": float(average_precision_score(y, s)), "auc_roc": float(roc_auc_score(y, s))}
    for t in cfg["top"]:
        s = scores[f"top{t}"]
        pos, neg = s[y], s[~y]
        rec[f"top{t}"]["tie_rate_pos_neg"] = tie_rate(pos, neg)
    return rec


def tie_rate(pos, neg):
    """Share of (positive, negative) pairs with equal scores, by counting over distinct values."""
    vals, pc = np.unique(pos, return_counts=True)
    nc = np.array([np.count_nonzero(neg == v) for v in vals])
    return float((pc * nc).sum() / (len(pos) * len(neg)))
