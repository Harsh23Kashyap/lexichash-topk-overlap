"""Development-slice baseline: LexicHash (max) against MinHash k=12 and k=16 on seeds 1001 to 1003."""
import json
import os
import sys
import time

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, os.environ.get("PRT_TOOLKIT", os.path.join(PKG, "..", "..", "toolkit")))

from lexisim import pipeline  # noqa: E402
from prt import integrity  # noqa: E402

DEV_SEEDS = [1001, 1002, 1003]


def main():
    out_dir = os.path.join(PKG, "results", "baseline")
    with open(os.path.join(PKG, "scripts", "config.json")) as f:
        cfg = json.load(f)
    progress = os.path.join(out_dir, "progress.jsonl")
    with integrity.open_new(os.path.join(out_dir, "dev_slice.json")) as out:
        recs = []
        for seed in DEV_SEEDS:
            t0 = time.time()
            rec = pipeline.run_dataset(seed, cfg)
            rec["seconds"] = round(time.time() - t0, 1)
            recs.append(rec)
            integrity.append_progress(progress, rec)
            print(json.dumps(rec), flush=True)
        json.dump({"config": cfg, "seeds": DEV_SEEDS, "datasets": recs}, out, indent=1)


if __name__ == "__main__":
    main()
