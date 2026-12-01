"""Baseline on the development slice (Spider validation, 1,034 queries). Refuses to overwrite."""
import json
import os
import sys
import time

import pyarrow.parquet as pq

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, os.path.join(PKG, "..", "..", "toolkit"))

from prt import integrity  # noqa: E402
from coverage import summary, bootstrap_reduction, clusters, cluster_bootstrap_share70, dedup_templates, head_duplication  # noqa: E402
from soft_template import soft_template, ParseFailure  # noqa: E402

CACHE = os.path.join(PKG, "..", "..", "cache", "study-013")
DEV = os.path.join(CACHE, "validation.parquet")
DEV_SHA = "c3e2a46303899a2d4afe3f6a3a62e59f8d589f241b3cbfb52356479b1f054888"


def templates_for(queries, canonical):
    out, failed = [], []
    for i, q in enumerate(queries):
        try:
            out.append(soft_template(q, canonical))
        except ParseFailure as e:
            failed.append({"index": i, "error": str(e)[:200]})
    return out, failed


def main(out_dir):
    if integrity.sha256_file(DEV) != DEV_SHA:
        sys.exit("development slice hash mismatch")
    rows = pq.read_table(DEV).select(["db_id", "query"]).to_pylist()
    queries = [r["query"] for r in rows]
    t0 = time.time()
    raw, failed = templates_for(queries, ())
    canon, _ = templates_for(queries, ("drop_alias", "sort_ops"))
    alias_only, _ = templates_for(queries, ("drop_alias",))
    sort_only, _ = templates_for(queries, ("sort_ops",))
    cl = clusters(rows, raw) if not failed else None
    result = {
        "slice": "spider validation (development)", "input_sha256": DEV_SHA,
        "parse_failures": len(failed), "failures": failed,
        "raw": summary(raw),
        "power_check": {
            "canonical_both": {"distinct": len(set(canon)), **bootstrap_reduction(raw, canon)},
            "alias_only_distinct": len(set(alias_only)),
            "sort_only_distinct": len(set(sort_only)),
        },
        "dedup_power_check": None,
        "dedup": summary(dedup_templates(cl)) if cl else None,
        "seconds": round(time.time() - t0, 2),
    }
    if cl:
        result["dedup_power_check"] = {**cluster_bootstrap_share70(cl), "mechanism": head_duplication(cl)}
    with integrity.open_new(os.path.join(out_dir, "baseline-dev.json")) as f:
        json.dump(result, f, indent=1)
    with integrity.open_new(os.path.join(out_dir, "baseline-dev-templates.jsonl")) as f:
        for q, r in zip([q for i, q in enumerate(queries) if i not in {x["index"] for x in failed}], raw):
            f.write(json.dumps({"sql": q, "soft": r}) + "\n")
    print(json.dumps({k: result[k] for k in ("parse_failures", "seconds")}))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else os.path.join(PKG, "results", "baseline"))
