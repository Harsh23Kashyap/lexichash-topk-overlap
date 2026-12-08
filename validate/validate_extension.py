"""Independent validator for the sealed extension run.

Reads only raw outputs (receipts, progress.jsonl, datasets.json, analysis.json, freeze.json) and PROTOCOL.md.
Does not import the producer code. Recomputes the primary endpoint, its interval and verdict, every
secondary interval and count, and checks identities, the seed split and file hashes. Corruption tests
apply planted changes to an in-memory copy and require the checks to reject each one.
Run with the package's locked Python: environment/.venv/bin/python validate/validate_extension.py
"""
import copy
import gzip
import hashlib
import json
import math
import os
import sys

import numpy as np

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXT = os.path.join(PKG, "results", "extension")
OUT = os.path.join(PKG, "results", "extension-validation.json")
COHORT = list(range(2001, 2009))
EXCLUDED = [99, 1001, 1002, 1003]
N_READS = 1000
TARGET, MARGIN = 0.02, 0.01
T975_DF7 = 2.364624251592785  # Student t 0.975 quantile, 7 df (standard table value)
TOL = 1e-12
METHODS = ["top1", "top10", "top1_tb10", "minhash_k12", "minhash_k16"]


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        h.update(f.read())
    return h.hexdigest()


def rel(p):
    return os.path.relpath(p, PKG)


def load():
    receipts = {}
    for s in COHORT:
        with gzip.open(os.path.join(EXT, f"receipt-{s}.json.gz"), "rt") as f:
            receipts[s] = json.load(f)
    with open(os.path.join(EXT, "progress.jsonl")) as f:
        progress = [json.loads(line) for line in f if line.strip()]
    with open(os.path.join(EXT, "datasets.json")) as f:
        datasets = json.load(f)
    with open(os.path.join(EXT, "analysis.json")) as f:
        analysis = json.load(f)
    return {"receipts": receipts, "progress": progress, "datasets": datasets, "analysis": analysis}


def t_quantile_check():
    """Check the hard-coded t quantile by bisection on the Student t CDF (numerical integration of the density)."""
    df = 7

    def pdf(x):
        c = math.gamma((df + 1) / 2) / (math.sqrt(df * math.pi) * math.gamma(df / 2))
        return c * (1 + x * x / df) ** (-(df + 1) / 2)

    xs = np.linspace(0, T975_DF7, 200001)
    area = np.trapezoid(pdf(xs), xs) if hasattr(np, "trapezoid") else np.trapz(pdf(xs), xs)
    return abs(0.5 + area - 0.975) < 1e-7


def paired(ds, a, b, metric="auc_prc"):
    d = np.array([x[a][metric] - x[b][metric] for x in ds], dtype=float)
    n = len(d)
    mean = float(d.sum() / n)
    sd = math.sqrt(float(((d - mean) ** 2).sum()) / (n - 1))
    hw = T975_DF7 * sd / math.sqrt(n)
    return {"n": n, "mean": mean, "ci95": [mean - hw, mean + hw], "n_positive": int((d > 0).sum()), "diffs": d.tolist()}


def verdict(p):
    lo, hi = p["ci95"]
    if lo > 0 and p["mean"] >= TARGET:
        return "supported"
    if -MARGIN < lo and hi < MARGIN:
        return "tie"
    if hi < 0:
        return "refuted"
    return "inconclusive"


def close(a, b):
    if isinstance(a, list):
        return isinstance(b, list) and len(a) == len(b) and all(close(x, y) for x, y in zip(a, b))
    if isinstance(a, float) or isinstance(b, float):
        return abs(a - b) <= TOL
    return a == b


def average_precision(y, s):
    """Step-wise average precision with tied scores grouped, the definition of sklearn average_precision_score."""
    order = np.argsort(-s, kind="mergesort")
    y, s = y[order], s[order]
    idx = np.r_[np.where(np.diff(s))[0], len(s) - 1]
    tp = np.cumsum(y)[idx]
    fp = (idx + 1) - tp
    prec = tp / (tp + fp)
    rec = tp / y.sum()
    return float(np.sum(np.diff(np.r_[0.0, rec]) * prec))


def metric_definition_check():
    """Hand-checked example of AP with ties: scores 3,2,2,1 labels 1,0,1,0 -> AP = 0.5*1 + 0.5*(2/3) = 0.8333."""
    y = np.array([1, 0, 1, 0])
    s = np.array([3.0, 2.0, 2.0, 1.0])
    return abs(average_precision(y, s) - (0.5 + 0.5 * 2 / 3)) < 1e-12


def checks(data):
    out = []

    def add(name, ok, detail=""):
        out.append({"name": name, "ok": bool(ok), "detail": detail})

    rc, prog, dsj, an = data["receipts"], data["progress"], data["datasets"], data["analysis"]
    ds = dsj["datasets"]
    seeds = [d["seed"] for d in ds]
    add("cohort seeds are exactly 2001 to 2008 in order", seeds == COHORT and dsj["seeds"] == COHORT, str(seeds))
    add("no evaluation seed is a development or smoke seed", not set(seeds) & set(EXCLUDED))
    add("no failed datasets and 8 of 8 completed", dsj["failed"] == [] and len(ds) == 8, f"{len(ds)} of 8")
    add("every receipt exited 0 without timeout",
        all(rc[s]["returncode"] == 0 and not rc[s]["timed_out"] for s in COHORT))
    add("each receipt ran its own seed", all(rc[s]["cmd"][-2:] == ["--one", str(s)] for s in COHORT))
    raw = {s: json.loads(rc[s]["stdout"].strip().splitlines()[-1]) for s in COHORT}
    add("datasets.json records equal receipt stdout (plus receipt seconds)",
        all(d["seed"] in raw and close(dict(raw[d["seed"]], seconds=rc[d["seed"]]["seconds"]), d) for d in ds))
    add("progress.jsonl equals datasets.json, same order", len(prog) == len(ds) and all(close(p, d) for p, d in zip(prog, ds)))
    add("n_pairs = 1000 * 999 / 2 for every dataset", all(d["n_pairs"] == N_READS * (N_READS - 1) // 2 for d in ds))
    add("0 < n_pos < n_pairs for every dataset", all(0 < d["n_pos"] < d["n_pairs"] for d in ds),
        f"n_pos range {min(d['n_pos'] for d in ds)} to {max(d['n_pos'] for d in ds)}")
    add("every method has AUC-PRC and AUC-ROC in [0, 1]",
        all(0 <= d[m][k] <= 1 for d in ds for m in METHODS for k in ("auc_prc", "auc_roc")))
    add("every AUC-PRC is above the positive rate (better than random)",
        all(d[m]["auc_prc"] > d["n_pos"] / d["n_pairs"] for d in ds for m in METHODS))
    add("tie rates lie in [0, 1]", all(0 <= d[m]["tie_rate_pos_neg"] <= 1 for d in ds for m in ("top1", "top10")))
    # top1_tb10 orders pairs by top1 first, so its AUC-ROC cannot be lower than top1's (ties only split)
    add("identity: AUC-ROC(top1_tb10) >= AUC-ROC(top1) for every dataset",
        all(d["top1_tb10"]["auc_roc"] >= d["top1"]["auc_roc"] - 1e-12 for d in ds))

    prim = paired(ds, "top10", "top1")
    rec = {
        "primary_top10_minus_top1_prc": dict(prim, verdict=verdict(prim)),
        "mechanism_top10_minus_top1_tb10_prc": paired(ds, "top10", "top1_tb10"),
        "mechanism_tb10_minus_top1_prc": paired(ds, "top1_tb10", "top1"),
        "tie_rate_lower_under_top10": int(sum(d["top10"]["tie_rate_pos_neg"] < d["top1"]["tie_rate_pos_neg"] for d in ds)),
        "secondary_top10_minus_top1_roc": paired(ds, "top10", "top1", "auc_roc"),
        "secondary_top1_minus_minhash_k12_prc": paired(ds, "top1", "minhash_k12"),
        "secondary_top1_minus_minhash_k12_roc": paired(ds, "top1", "minhash_k12", "auc_roc"),
    }
    for k, v in rec.items():
        if isinstance(v, int):
            add(f"recomputed {k} matches analysis.json", an.get(k) == v, f"{v}")
            continue
        ok = k in an and set(an[k]) == set(v) and all(
            close(v[f], an[k][f]) if f not in ("ci95", "mean") else
            (abs(v["mean"] - an[k]["mean"]) <= 1e-12 if f == "mean" else all(abs(x - y) <= 1e-9 for x, y in zip(v[f], an[k][f])))
            for f in v)
        add(f"recomputed {k} matches analysis.json", ok, f"mean {v['mean']:.6f} ci95 {v['ci95'][0]:.6f} to {v['ci95'][1]:.6f}")
    add("discordant-pair floor: at least 7 of 8 positive for supported",
        rec["primary_top10_minus_top1_prc"]["verdict"] != "supported" or prim["n_positive"] >= 7, f"{prim['n_positive']} of 8")
    return out, rec


def hash_checks():
    out = []
    with open(os.path.join(PKG, "results", "freeze.json")) as f:
        freeze = json.load(f)
    bad = [p for p, h in freeze["files"].items() if sha(os.path.join(PKG, p)) != h]
    out.append({"name": "every sealed file matches its freeze.json sha256", "ok": not bad,
                "detail": f"{len(freeze['files']) - len(bad)} of {len(freeze['files'])} match"})
    cfg = os.path.join(PKG, "scripts", "config.json")
    ok = True
    for s in COHORT:
        with gzip.open(os.path.join(EXT, f"receipt-{s}.json.gz"), "rt") as f:
            r = json.load(f)
        ok &= all(v == sha(cfg) for v in r["input_sha256"].values())
    out.append({"name": "receipt input hashes equal the current scripts/config.json", "ok": bool(ok)})
    with open(os.path.join(PKG, "PROTOCOL.md")) as f:
        proto = f.read()
    out.append({"name": "PROTOCOL.md names cohort 2001 to 2008 and the 0.02 target",
                "ok": "2001 to 2008" in proto and "at least 0.02" in proto})
    return out


def run_all(data):
    c, rec = checks(data)
    return all(x["ok"] for x in c), c, rec


def corruptions(data):
    tests = []

    def plant(name, fn):
        d = copy.deepcopy(data)
        fn(d)
        ok, c, _ = run_all(d)
        tests.append({"name": name, "rejected": not ok, "failed_checks": [x["name"] for x in c if not x["ok"]]})

    def reorder(d):
        x = d["datasets"]["datasets"]
        x[0], x[1] = x[1], x[0]

    def score_change(d):
        d["datasets"]["datasets"][3]["top10"]["auc_prc"] += 0.001

    def membership_drop(d):
        d["datasets"]["datasets"].pop(5)

    def membership_swap(d):
        d["datasets"]["datasets"][7]["seed"] = 1001

    def label_flip(d):
        d["datasets"]["datasets"][2]["n_pos"] += 1

    def method_label_swap(d):
        x = d["datasets"]["datasets"][4]
        x["top1"], x["top10"] = x["top10"], x["top1"]

    def verdict_flip(d):
        d["analysis"]["primary_top10_minus_top1_prc"]["verdict"] = "inconclusive"

    def receipt_edit(d):
        r = d["receipts"][2006]
        r["stdout"] = r["stdout"].replace('"n_pos": ', '"n_pos": 1', 1)

    for name, fn in [("reorder two datasets", reorder), ("change one AUC-PRC score by 0.001", score_change),
                     ("drop one dataset from the cohort", membership_drop),
                     ("replace a cohort seed with a development seed", membership_swap),
                     ("flip one ground-truth label (n_pos + 1)", label_flip),
                     ("swap the top1 and top10 labels in one dataset", method_label_swap),
                     ("flip the reported verdict", verdict_flip), ("edit a receipt's raw stdout", receipt_edit)]:
        plant(name, fn)
    return tests


def main():
    data = load()
    ok, c, rec = run_all(data)
    c.append({"name": "metric definition: step-wise AP with grouped ties reproduces a hand-worked example",
              "ok": bool(metric_definition_check())})
    c.append({"name": "t 0.975 quantile at 7 df verified by numerical integration", "ok": bool(t_quantile_check())})
    c += hash_checks()
    tests = corruptions(data)
    passed = all(x["ok"] for x in c) and all(t["rejected"] for t in tests)
    inputs = [os.path.join(EXT, f) for f in ("datasets.json", "progress.jsonl", "analysis.json")] + \
             [os.path.join(EXT, f"receipt-{s}.json.gz") for s in COHORT] + \
             [os.path.join(PKG, "results", "freeze.json"), os.path.join(PKG, "PROTOCOL.md")]
    p = rec["primary_top10_minus_top1_prc"]
    out = {"validator": "validate/validate_extension.py", "inputs": {rel(x): sha(x) for x in inputs},
           "passed": passed, "checks": c, "corruption_tests": tests,
           "recomputed": {"primary_endpoint": p["mean"], "primary_ci95": p["ci95"], "primary_verdict": p["verdict"],
                          "primary_n_positive": p["n_positive"], "n_datasets": p["n"],
                          "mechanism_top10_minus_top1_tb10_mean": rec["mechanism_top10_minus_top1_tb10_prc"]["mean"],
                          "tie_rate_lower_under_top10": rec["tie_rate_lower_under_top10"]},
           "limits": "Per-pair scores and labels were not saved by the producer, so AUCs are taken from the receipts "
                     "and not recomputed from pair-level scores; the metric definition is checked on a worked example only."}
    with open(OUT, "x") as f:
        json.dump(out, f, indent=1)
    print(json.dumps({"passed": passed, "checks_ok": sum(x["ok"] for x in c), "checks": len(c),
                      "rejected": sum(t["rejected"] for t in tests), "tests": len(tests)}))
    sys.exit(0 if passed else 1)


if __name__ == "__main__":
    main()
