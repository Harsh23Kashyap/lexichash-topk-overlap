"""Clean rerun of the sealed evaluation into results/rerun-1/, bytecode and caches off, then compare with results/extension/."""
import json
import os
import subprocess
import sys
import tempfile
import time

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PY = os.path.join(PKG, "environment", ".venv", "bin", "python")
OUT = os.path.join(PKG, "results", "rerun-1")
SEEDS = list(range(2001, 2009))
TOL = 1e-9


def flat(d, prefix=""):
    out = {}
    for k, v in d.items():
        p = f"{prefix}.{k}" if prefix else k
        if isinstance(v, dict):
            out.update(flat(v, p))
        else:
            out[p] = v
    return out


def main():
    if os.path.exists(OUT):
        sys.exit(f"{OUT} exists; never overwritten")
    os.makedirs(OUT)
    pycache = tempfile.mkdtemp(prefix="rerun-pycache-")
    env = {"PATH": "/usr/bin:/bin", "PYTHONHASHSEED": "0", "PYTHONDONTWRITEBYTECODE": "1",
           "PYTHONPYCACHEPREFIX": pycache, "PYTHONNOUSERSITE": "1"}
    cmds, recs = [], []
    for seed in SEEDS:
        cmd = [PY, "-B", os.path.join(PKG, "scripts", "run_extension.py"), "--one", str(seed)]
        cmds.append(" ".join(cmd))
        t0 = time.time()
        p = subprocess.run(cmd, cwd=PKG, env=env, capture_output=True, text=True, timeout=1200)
        rec = {"seed": seed, "returncode": p.returncode, "seconds": round(time.time() - t0, 3),
               "stderr_tail": p.stderr[-2000:]}
        if p.returncode == 0:
            rec["result"] = json.loads(p.stdout.strip().splitlines()[-1])
        recs.append(rec)
        with open(os.path.join(OUT, "progress.jsonl"), "a") as f:
            f.write(json.dumps(rec) + "\n")
    leftover = [os.path.join(r, f) for r, _, fs in os.walk(pycache) for f in fs]
    with open(os.path.join(PKG, "results", "extension", "datasets.json")) as f:
        first = {d["seed"]: d for d in json.load(f)["datasets"]}
    diffs, compared = [], set()
    for rec in recs:
        s = rec["seed"]
        if rec["returncode"] != 0:
            diffs.append({"seed": s, "field": "returncode", "value": rec["returncode"]})
            continue
        a = {k: v for k, v in flat(first[s]).items() if k != "seconds"}
        b = flat(rec["result"])
        for k in sorted(set(a) | set(b)):
            compared.add(k)
            if k not in a or k not in b:
                diffs.append({"seed": s, "field": k, "first": a.get(k), "rerun": b.get(k)})
            elif isinstance(a[k], float) or isinstance(b[k], float):
                if abs(a[k] - b[k]) > TOL:
                    diffs.append({"seed": s, "field": k, "first": a[k], "rerun": b[k], "abs_diff": abs(a[k] - b[k])})
            elif a[k] != b[k]:
                diffs.append({"seed": s, "field": k, "first": a[k], "rerun": b[k]})
    out = {"label": "clean rerun",
           "environment": "same locked environment (environment/.venv, uv.lock); no new build; python -B, "
                          "PYTHONDONTWRITEBYTECODE=1, PYTHONPYCACHEPREFIX set to an empty temporary directory so no "
                          "package __pycache__ is read, PYTHONNOUSERSITE=1, PYTHONHASHSEED=0",
           "commands": cmds, "output_dir": "results/rerun-1",
           "compared": [f"datasets[seed].{k}" for k in sorted(compared)],
           "excluded_fields": ["seconds"], "tolerances": {"float fields": TOL, "integer fields": "exact"},
           "methods_and_controls": ["top1", "top10", "top1_tb10", "minhash_k12", "minhash_k16"],
           "seeds": SEEDS, "bytecode_files_written": len(leftover),
           "matched": not diffs and len(recs) == len(SEEDS), "differences": diffs}
    with open(os.path.join(PKG, "results", "rerun.json"), "x") as f:
        json.dump(out, f, indent=1)
    print(json.dumps({"matched": out["matched"], "n_diffs": len(diffs), "bytecode_files_written": len(leftover)}))


if __name__ == "__main__":
    main()
