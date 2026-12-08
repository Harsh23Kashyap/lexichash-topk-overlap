"""Write public/data.json from validated results only. Fails if a validation did not pass or its input hash changed."""
import hashlib
import json
import os

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(os.path.dirname(__file__), "..", "public", "data.json")
METHODS = ["top10", "top1_tb10", "top1", "minhash_k12", "minhash_k16"]
FIELDS = ["auc_prc", "auc_roc", "tie_rate_pos_neg"]


def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def project_datasets(raw):
    rows = []
    for d in raw["datasets"]:
        row = {"seed": d["seed"], "n_pairs": d["n_pairs"], "n_pos": d["n_pos"], "seconds": d["seconds"], "scores": {}}
        for m in METHODS:
            row["scores"][m] = {f: d[m][f] for f in FIELDS if f in d[m]}
        rows.append(row)
    return rows


def main():
    validations = [f for f in os.listdir(os.path.join(PKG, "results")) if f.endswith("-validation.json")]
    assert validations, "no validation results"
    for name in validations:
        rec = json.load(open(os.path.join(PKG, "results", name)))
        assert rec["passed"] is True, f"{name} did not pass"
        for rel, digest in rec["inputs"].items():
            assert sha256(os.path.join(PKG, rel)) == digest, f"{rel} changed after {name}"
    claims = json.load(open(os.path.join(PKG, "claims.json")))["claims"]
    raw = json.load(open(os.path.join(PKG, "results", "extension", "datasets.json")))
    assert not raw["failed"], "a dataset failed"
    data = {"schema": 1, "package_version": "1.0.0", "claims": [{k: c[k] for k in ("id", "text", "display_values")} for c in claims],
            "methods": METHODS, "datasets": project_datasets(raw), "dataset_claim_ids": ["C3", "C4", "C6", "C13"]}
    body = json.dumps(data, sort_keys=True)
    data["data_sha256"] = hashlib.sha256(body.encode()).hexdigest()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(data, f, indent=1)
    print("wrote", os.path.relpath(OUT, PKG))


if __name__ == "__main__":
    main()
