"""Separate validation of results/primary/primary.json.

Built from PROTOCOL.md, the paper's Table 4 and Table 7 definitions and the raw Spider parquet.
It does not import anything from src/ or scripts/. Soft templates are extracted again here
with an independent sqlglot tree walk, then every reported count is recomputed.

Usage: python validate/validate_primary.py [results/primary/primary.json] [out.json]
"""
import copy
import hashlib
import json
import math
import os
import re
import sys
from collections import Counter

import numpy as np
import pyarrow.parquet as pq
import sqlglot
from sqlglot import exp

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CACHE = os.path.normpath(os.path.join(PKG, "..", "..", "cache", "study-013"))
TRAIN_SHA = "cb4b681558f6f8f428e516fb94c5a1cb19c5a0a0c153c0618c8cc4a28115d4cb"
DEV_SHA = "c3e2a46303899a2d4afe3f6a3a62e59f8d589f241b3cbfb52356479b1f054888"
LEVELS = (10, 30, 50, 70, 90, 100)
CI_TOL = 0.01
ISO_DATE = re.compile(r"^\d{4}-\d{2}-\d{2}([ T]\d{2}:\d{2}(:\d{2})?)?$")


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


# Soft template extraction (PROTOCOL Methods; paper Appendix D and its worked example)

def single_quote_values(sql):
    out, i = [], 0
    while i < len(sql):
        if sql[i] == '"':
            j = i + 1
            buf = []
            while j < len(sql):
                if sql[j] == '"' and j + 1 < len(sql) and sql[j + 1] == '"':
                    buf.append('"')
                    j += 2
                elif sql[j] == '"':
                    break
                else:
                    buf.append(sql[j])
                    j += 1
            if j >= len(sql):
                out.append(sql[i:])
                break
            out.append("'" + "".join(buf).replace("'", "''") + "'")
            i = j + 1
        else:
            out.append(sql[i])
            i += 1
    return "".join(out)


def abstract(node):
    if isinstance(node, exp.Null):
        return exp.var("others")
    if isinstance(node, exp.Boolean):
        return exp.var("boolean")
    if isinstance(node, exp.Literal):
        if not node.is_string:
            return exp.var("num")
        return exp.var("date" if ISO_DATE.match(node.this) else "string")
    if isinstance(node, exp.Column):
        return exp.Star() if isinstance(node.this, exp.Star) else exp.column("variable")
    if isinstance(node, exp.Table):
        node.set("this", exp.to_identifier("variable"))
        for k in ("db", "catalog"):
            node.set(k, None)
    elif isinstance(node, exp.TableAlias):
        node.set("this", exp.to_identifier("variable"))
        node.set("columns", [])
    elif isinstance(node, exp.Alias):
        node.set("alias", exp.to_identifier("variable"))
    return node


def drop_alias(node):
    if isinstance(node, exp.Table) and node.args.get("alias") is not None:
        node.set("alias", None)
    return node


def sort_chains(node):
    for kind in (exp.And, exp.Or):
        if isinstance(node, kind) and not isinstance(node.parent, kind):
            parts = sorted(node.flatten(), key=lambda e: e.sql())
            acc = parts[0]
            for p in parts[1:]:
                acc = kind(this=acc, expression=p)
            return acc
    return node


def sort_pairs(node):
    if isinstance(node, (exp.And, exp.Or, exp.EQ, exp.NEQ, exp.Add, exp.Mul)):
        a, b = node.this, node.expression
        if a is not None and b is not None and b.sql() < a.sql():
            node.set("this", b)
            node.set("expression", a)
    return node


def template(sql, canonical=False):
    tree = sqlglot.parse_one(single_quote_values(sql), read="sqlite")
    if tree is None:
        raise ValueError("empty parse")
    tree = tree.transform(abstract, copy=True)
    if canonical:
        tree = tree.transform(drop_alias, copy=False)
        tree = tree.transform(sort_chains, copy=False)
        tree = tree.transform(sort_pairs, copy=False)
    return " ".join(tree.sql(dialect="sqlite", normalize_functions="upper").split())


# Metric definitions (paper Table 4 coverage and Table 7 frequency groups)

def coverage_table(counter):
    freqs = sorted(counter.values(), reverse=True)
    total, n = sum(freqs), len(freqs)
    table = {}
    for level in LEVELS:
        target = math.ceil(total * level / 100)
        running, k = 0, 0
        while running < target:
            running += freqs[k]
            k += 1
        table[str(level)] = {"templates": k, "share_pct": round(100 * k / n, 2)}
    return table


def share70(counter):
    return coverage_table(counter)["70"]["share_pct"]


def freq_groups(counter):
    g = {"high_100plus": 0, "middle_10_99": 0, "tail_2_9": 0, "once": 0}
    for c in counter.values():
        g["high_100plus" if c >= 100 else "middle_10_99" if c >= 10 else "tail_2_9" if c >= 2 else "once"] += 1
    return g


def arm_summary(templates):
    c = Counter(templates)
    top = sorted(c.items(), key=lambda kv: -kv[1])[:5]
    return {"queries": len(templates), "distinct_templates": len(c), "coverage": coverage_table(c),
            "groups": freq_groups(c), "top5": [[t, n] for t, n in top]}


def build_clusters(rows, temps):
    cl = {}
    for r, t in zip(rows, temps):
        cl.setdefault((r["db_id"], " ".join(r["query"].lower().split())), []).append(t)
    return cl


def paired_bootstrap(cl, n_boot=2000, seed=13):
    groups = list(cl.values())
    rng = np.random.default_rng(seed)
    diffs = []
    for _ in range(n_boot):
        per_q, per_sql = Counter(), Counter()
        for i in rng.integers(0, len(groups), len(groups)):
            per_q.update(groups[i])
            per_sql[groups[i][0]] += 1
        diffs.append(share70(per_sql) - share70(per_q))
    lo, hi = np.percentile(np.array(diffs), [2.5, 97.5])
    return [round(float(lo), 3), round(float(hi), 3)]


def recompute(rows, temps, canon, with_bootstrap=True):
    cl = build_clusters(rows, temps)
    per_q = [t for ts in cl.values() for t in ts]
    per_sql = [ts[0] for ts in cl.values()]
    raw, dedup = arm_summary(per_q), arm_summary(per_sql)
    point = round(dedup["coverage"]["70"]["share_pct"] - raw["coverage"]["70"]["share_pct"], 3)
    out = {"raw": raw, "dedup": dedup, "point_pp": point, "clusters": len(cl)}
    qc = Counter(per_q)
    k = max(1, int(round(0.10 * len(qc))))
    head = {t for t, _ in sorted(qc.items(), key=lambda kv: -kv[1])[:k]}
    hs = [len(ts) for ts in cl.values() if ts[0] in head]
    rs = [len(ts) for ts in cl.values() if ts[0] not in head]
    out["mechanism"] = {"head_templates": k, "head_mean_questions": round(sum(hs) / len(hs), 4),
                        "rest_mean_questions": round(sum(rs) / len(rs), 4),
                        "head_clusters": len(hs), "rest_clusters": len(rs)}
    out["canonical_distinct"] = len(set(canon))
    ccl = build_clusters(rows, canon)
    out["canonical_dedup_share70"] = coverage_table(Counter(ts[0] for ts in ccl.values()))["70"]
    if with_bootstrap:
        out["ci95"] = paired_bootstrap(cl)
    return out


def compare(rep, rc):
    """Checks of a reported primary.json against a recomputation. Returns a list of (name, ok, detail)."""
    checks = []

    def eq(name, a, b):
        checks.append((name, a == b, f"reported {a!r}, recomputed {b!r}" if a != b else f"{b!r}"))

    for arm in ("raw", "dedup"):
        for key in ("queries", "distinct_templates", "groups", "top5"):
            eq(f"{arm}.{key}", rep[arm][key], rc[arm][key])
        eq(f"{arm}.coverage", rep[arm]["coverage"], rc[arm]["coverage"])
        g = rep[arm]["groups"]
        eq(f"{arm}.groups sum to distinct templates", sum(g.values()), rep[arm]["distinct_templates"])
    eq("primary.point_pp", rep["primary"]["point_pp"], rc["point_pp"])
    eq("identity: point = dedup share70 minus raw share70",
       round(rep["dedup"]["coverage"]["70"]["share_pct"] - rep["raw"]["coverage"]["70"]["share_pct"], 3),
       rep["primary"]["point_pp"])
    eq("primary.clusters", rep["primary"]["clusters"], rc["clusters"])
    eq("identity: dedup queries = clusters", rep["dedup"]["queries"], rep["primary"]["clusters"])
    lo, hi = rep["primary"]["ci95"]
    eq("identity: half_width = (hi - lo) / 2", round((hi - lo) / 2, 3), rep["primary"]["half_width_pp"])
    if "ci95" in rc:
        ok = all(abs(a - b) <= CI_TOL for a, b in zip(rep["primary"]["ci95"], rc["ci95"]))
        checks.append(("primary.ci95 within 0.01", ok, f"reported {rep['primary']['ci95']}, recomputed {rc['ci95']}"))
    eq("mechanism", rep["mechanism"], rc["mechanism"])
    eq("secondary canonical_distinct", rep["secondary_canonical"]["canonical_distinct"], rc["canonical_distinct"])
    eq("secondary raw_distinct", rep["secondary_canonical"]["raw_distinct"], rc["raw"]["distinct_templates"])
    eq("secondary canonical dedup share70", rep["secondary_canonical_dedup_share70"], rc["canonical_dedup_share70"])
    eq("secondary canonical point_pct",
       rep["secondary_canonical"]["point_pct"],
       round(100 * (rc["raw"]["distinct_templates"] - rc["canonical_distinct"]) / rc["raw"]["distinct_templates"], 3))
    return checks


def main():
    rel = sys.argv[1] if len(sys.argv) > 1 else "results/primary/primary.json"
    out_rel = sys.argv[2] if len(sys.argv) > 2 else "results/primary-validation.json"
    rep_path = os.path.join(PKG, rel)
    rep = json.load(open(rep_path))
    train = os.path.join(CACHE, "train.parquet")
    dev = os.path.join(CACHE, "validation.parquet")
    checks = []
    tsha, dsha = sha256(train), sha256(dev)
    checks.append(("train parquet sha256 matches FEASIBILITY.md", tsha == TRAIN_SHA, tsha))
    checks.append(("reported input_sha256 is the train split", rep["input_sha256"] == TRAIN_SHA, rep["input_sha256"]))
    checks.append(("development slice is a different file", dsha == DEV_SHA and dsha != tsha, dsha))
    freeze = json.load(open(os.path.join(PKG, "results", "freeze.json")))
    bad = [f for f, h in freeze["files"].items() if sha256(os.path.join(PKG, f)) != h]
    checks.append(("sealed files match results/freeze.json", not bad, f"changed: {bad}" if bad else f"{len(freeze['files'])} of {len(freeze['files'])} match"))

    rows = pq.read_table(train).select(["db_id", "query"]).to_pylist()
    dev_rows = pq.read_table(dev).select(["db_id", "query"]).to_pylist()
    checks.append(("cohort is 7,000 train rows", len(rows) == 7000 == rep["queries"], f"{len(rows)} rows, reported {rep['queries']}"))
    dev_keys = {(r["db_id"], " ".join(r["query"].lower().split())) for r in dev_rows}
    overlap = sum(1 for r in rows if (r["db_id"], " ".join(r["query"].lower().split())) in dev_keys)
    checks.append(("no train SQL cluster shares a database and SQL with the development slice", overlap == 0, f"{overlap} of {len(rows)} train rows"))
    kept, temps, canon, fails = [], [], [], 0
    for r in rows:
        try:
            temps.append(template(r["query"]))
            canon.append(template(r["query"], canonical=True))
            kept.append(r)
        except Exception:
            fails += 1
    checks.append(("parse failures", fails == rep["parse_failures"], f"recomputed {fails}, reported {rep['parse_failures']}"))
    rc = recompute(kept, temps, canon)
    checks += compare(rep, rc)

    corrupt = []

    def corrupted(name, mutate):
        bad_rep = copy.deepcopy(rep)
        mutate(bad_rep)
        corrupt.append({"name": name, "rejected": not all(ok for _, ok, _ in compare(bad_rep, rc))})

    def reorder(r):
        r["raw"]["top5"][0], r["raw"]["top5"][1] = r["raw"]["top5"][1], r["raw"]["top5"][0]

    def score(r):
        r["dedup"]["coverage"]["70"]["share_pct"] = round(r["dedup"]["coverage"]["70"]["share_pct"] + 0.1, 2)

    def label_flip(r):
        g = r["dedup"]["groups"]
        g["once"], g["tail_2_9"] = g["tail_2_9"], g["once"]

    def arm_flip(r):
        r["raw"], r["dedup"] = r["dedup"], r["raw"]

    def ci_shift(r):
        r["primary"]["ci95"] = [r["primary"]["ci95"][0] - 0.05, r["primary"]["ci95"][1]]

    corrupted("reorder: swap ranks 1 and 2 of raw top5", reorder)
    corrupted("score change: dedup 70% share plus 0.1", score)
    corrupted("label flip: dedup once and tail_2_9 swapped", label_flip)
    corrupted("label flip: raw and dedup arms swapped", arm_flip)
    corrupted("score change: CI lower bound minus 0.05", ci_shift)
    drop = recompute(kept[1:], temps[1:], canon[1:], with_bootstrap=False)
    corrupt.append({"name": "membership change: first train row removed from the cohort",
                    "rejected": not all(ok for _, ok, _ in compare(rep, drop))})
    # A row from a singleton cluster would only rename its key, so move one from a shared cluster.
    sizes = Counter((r["db_id"], " ".join(r["query"].lower().split())) for r in kept)
    j = next(i for i, r in enumerate(kept) if sizes[(r["db_id"], " ".join(r["query"].lower().split()))] > 1)
    sub = kept[:]
    sub[j] = dict(sub[j], db_id=sub[j]["db_id"] + "_other")
    moved = recompute(sub, temps, canon, with_bootstrap=False)
    corrupt.append({"name": f"membership change: row {j} (in a multi-question cluster) moved to another database",
                    "rejected": not all(ok for _, ok, _ in compare(rep, moved))})

    record = {
        "validator": "validate/validate_primary.py",
        "inputs": {rel: sha256(rep_path), os.path.relpath(train, PKG): tsha},
        "passed": all(ok for _, ok, _ in checks) and all(c["rejected"] for c in corrupt),
        "checks": [{"name": n, "ok": ok, "detail": d} for n, ok, d in checks],
        "corruption_tests": corrupt,
        "recomputed": {"primary_endpoint": rc["point_pp"], "ci95": rc["ci95"], "clusters": rc["clusters"],
                       "raw_distinct_templates": rc["raw"]["distinct_templates"],
                       "canonical_distinct_templates": rc["canonical_distinct"]},
    }
    out_path = os.path.join(PKG, out_rel)
    with open(out_path, "x") as f:
        json.dump(record, f, indent=1)
    failed = [c["name"] for c in record["checks"] if not c["ok"]] + [c["name"] for c in corrupt if not c["rejected"]]
    print(json.dumps({"passed": record["passed"], "failed": failed, "recomputed": record["recomputed"]}, indent=1))
    sys.exit(0 if record["passed"] else 1)


if __name__ == "__main__":
    main()
