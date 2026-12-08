"""Accept an exported dataset comparison only if every value matches the shipped data.json and its provenance holds."""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
CANDIDATES = [os.path.join(HERE, "..", "dist", "data.json"), os.path.join(HERE, "..", "public", "data.json")]


def check(export, data):
    problems = []
    if export.get("schema") != 1 or export.get("kind") != "dataset-comparison":
        problems.append("not a dataset comparison export")
    if export.get("data_sha256") != data["data_sha256"]:
        problems.append("data_sha256 does not match the shipped data")
    if export.get("package_version") != data["package_version"]:
        problems.append("package_version differs")
    known = {c["id"] for c in data["claims"]}
    if not export.get("claim_ids") or not set(export["claim_ids"]) <= known:
        problems.append("claim_ids missing or unknown")
    row = next((d for d in data["datasets"] if d["seed"] == export.get("seed")), None)
    if row is None:
        return problems + ["seed not in the shipped datasets"]
    for side in ("a", "b"):
        m = export.get(f"method_{side}")
        if m not in data["methods"]:
            problems.append(f"method_{side} unknown")
            continue
        for field, value in export.get(f"values_{side}", {}).items():
            if row["scores"][m].get(field) != value:
                problems.append(f"{m} {field} differs from data.json")
    a, b = export.get("values_a", {}), export.get("values_b", {})
    if "auc_prc" not in a or "auc_prc" not in b:
        problems.append("auc_prc missing")
    elif abs((a["auc_prc"] - b["auc_prc"]) - export.get("auc_prc_difference", 1e9)) > 1e-12:
        problems.append("auc_prc_difference is not a minus b")
    if export.get("n_pos") != row["n_pos"] or export.get("n_pairs") != row["n_pairs"]:
        problems.append("pair counts differ")
    return problems


def main():
    export = json.load(open(sys.argv[1]))
    path = next((p for p in CANDIDATES if os.path.exists(p)), None)
    if path is None:
        print("FAIL no data.json found")
        sys.exit(1)
    problems = check(export, json.load(open(path)))
    for p in problems:
        print("FAIL", p)
    print("export check", "FAIL" if problems else "PASS")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
