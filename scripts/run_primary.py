"""Primary run on the evaluation cohort (Spider train, 7,000 queries).

Default mode checks the seal, then reruns itself with --compute inside a gzip receipt.
Refuses to start if the output directory already holds results.
"""
import json
import os
import sys
import time
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, os.path.join(PKG, "..", "..", "toolkit"))

from prt import integrity  # noqa: E402

CACHE = os.path.join(PKG, "..", "..", "cache", "study-013")
EVAL = os.path.join(CACHE, "train.parquet")
EVAL_SHA = "cb4b681558f6f8f428e516fb94c5a1cb19c5a0a0c153c0618c8cc4a28115d4cb"
CANONICAL = ("drop_alias", "sort_ops")


def compute(out_dir):
    import pyarrow.parquet as pq
    from coverage import (summary, bootstrap_reduction, clusters, cluster_bootstrap_share70,
                          dedup_templates, head_duplication, coverage)
    from soft_template import soft_template, ParseFailure

    if integrity.sha256_file(EVAL) != EVAL_SHA:
        sys.exit("evaluation cohort hash mismatch")
    rows = pq.read_table(EVAL).select(["db_id", "query"]).to_pylist()
    progress = os.path.join(out_dir, "progress.jsonl")
    kept, raw, canon, failed = [], [], [], []
    for i, r in enumerate(rows):
        try:
            t, c = soft_template(r["query"]), soft_template(r["query"], CANONICAL)
        except ParseFailure as e:
            failed.append({"index": i, "error": str(e)[:200]})
            continue
        kept.append(r)
        raw.append(t)
        canon.append(c)
        if (i + 1) % 1000 == 0:
            integrity.append_progress(progress, {"done": i + 1, "t": time.time()})
    cl = clusters(kept, raw)
    canon_cl = clusters(kept, canon)
    result = {
        "cohort": "spider train (evaluation)", "input_sha256": EVAL_SHA,
        "queries": len(rows), "parse_failures": len(failed), "failures": failed,
        "raw": summary(raw),
        "dedup": summary(dedup_templates(cl)),
        "primary": cluster_bootstrap_share70(cl),
        "mechanism": head_duplication(cl),
        "secondary_canonical": {"raw_distinct": len(set(raw)), "canonical_distinct": len(set(canon)),
                                **bootstrap_reduction(raw, canon)},
        "secondary_canonical_dedup_share70": coverage(Counter(dedup_templates(canon_cl)))[70],
    }
    with integrity.open_new(os.path.join(out_dir, "primary.json")) as f:
        json.dump(result, f, indent=1)
    print(json.dumps({"primary": result["primary"], "parse_failures": len(failed)}))


def launch(out_dir):
    changed = integrity.check_seal(PKG)
    if changed:
        sys.exit("seal check failed: " + "; ".join(changed))
    if os.path.exists(os.path.join(out_dir, "primary.json")):
        sys.exit(f"refusing to overwrite {out_dir}/primary.json")
    os.makedirs(out_dir, exist_ok=True)
    rec = integrity.run_with_receipt([sys.executable, os.path.abspath(__file__), "--compute", out_dir],
                                     os.path.join(out_dir, "receipt.json.gz"), cwd=PKG, timeout=1800,
                                     inputs=(EVAL,))
    print(rec["stdout"], rec["stderr"], sep="\n")
    sys.exit(0 if rec["returncode"] == 0 else 1)


if __name__ == "__main__":
    args = sys.argv[1:]
    if args and args[0] == "--compute":
        compute(args[1])
    else:
        launch(args[0] if args else os.path.join(PKG, "results", "primary"))
