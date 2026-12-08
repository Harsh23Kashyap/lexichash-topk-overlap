"""Sealed evaluation run: seeds 2001 to 2008, one subprocess and one gzip receipt per dataset."""
import json
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, os.environ.get("PRT_TOOLKIT", os.path.join(PKG, "..", "..", "toolkit")))

from prt import integrity  # noqa: E402

EVAL_SEEDS = list(range(2001, 2009))
OUT = os.path.join("results", "extension")


def preflight(pkg):
    """Problems that must stop the run: no seal, a changed sealed file, or an existing output directory."""
    if not os.path.exists(os.path.join(pkg, "results", "freeze.json")):
        return ["no seal: results/freeze.json missing"]
    problems = integrity.check_seal(pkg)
    if os.path.exists(os.path.join(pkg, OUT)):
        problems.append(f"{OUT} exists; results are never overwritten (use a new run directory via an amendment)")
    return problems


def one(seed):
    from lexisim import pipeline
    with open(os.path.join(PKG, "scripts", "config.json")) as f:
        cfg = json.load(f)
    print(json.dumps(pipeline.run_dataset(seed, cfg)))


def main():
    problems = preflight(PKG)
    if problems:
        sys.exit("refusing to run: " + "; ".join(problems))
    out_dir = os.path.join(PKG, OUT)
    os.makedirs(out_dir)
    progress = os.path.join(out_dir, "progress.jsonl")
    recs, failed = [], []
    for seed in EVAL_SEEDS:
        receipt = integrity.run_with_receipt(
            [sys.executable, os.path.abspath(__file__), "--one", str(seed)],
            os.path.join(out_dir, f"receipt-{seed}.json.gz"), cwd=PKG, timeout=1200,
            env={"PATH": "/usr/bin:/bin", "PYTHONHASHSEED": "0"},
            inputs=[os.path.join(PKG, "scripts", "config.json")])
        if receipt["returncode"] != 0:
            failed.append(seed)
            integrity.append_progress(progress, {"seed": seed, "failed": True, "returncode": receipt["returncode"]})
            continue
        rec = json.loads(receipt["stdout"].strip().splitlines()[-1])
        rec["seconds"] = receipt["seconds"]
        recs.append(rec)
        integrity.append_progress(progress, rec)
    with integrity.open_new(os.path.join(out_dir, "datasets.json")) as f:
        json.dump({"seeds": EVAL_SEEDS, "failed": failed, "datasets": recs}, f, indent=1)


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "--one":
        one(int(sys.argv[2]))
    else:
        main()
