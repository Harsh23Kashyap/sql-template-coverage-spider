"""Coverage table (paper Table 4), frequency groups (Table 7) and bootstrap intervals."""
import math
from collections import Counter

import numpy as np

LEVELS = (10, 30, 50, 70, 90, 100)


def coverage(counts):
    """Templates needed, most frequent first, to cover each percentage level of queries."""
    freq = sorted(counts.values(), reverse=True)
    total = sum(freq)
    n_templates = len(freq)
    cum = np.cumsum(freq)
    out = {}
    for level in LEVELS:
        need = math.ceil(total * level / 100)
        k = int(np.searchsorted(cum, need) + 1)
        out[level] = {"templates": k, "share_pct": round(100 * k / n_templates, 2)}
    return out


def groups(counts):
    g = {"high_100plus": 0, "middle_10_99": 0, "tail_2_9": 0, "once": 0}
    for c in counts.values():
        if c >= 100:
            g["high_100plus"] += 1
        elif c >= 10:
            g["middle_10_99"] += 1
        elif c >= 2:
            g["tail_2_9"] += 1
        else:
            g["once"] += 1
    return g


def summary(templates):
    counts = Counter(templates)
    return {
        "queries": len(templates),
        "distinct_templates": len(counts),
        "coverage": coverage(counts),
        "groups": groups(counts),
        "top5": counts.most_common(5),
    }


def bootstrap_reduction(raw, canon, n_boot=2000, seed=13):
    """Paired bootstrap over queries of the relative drop in distinct templates (percent)."""
    raw = np.asarray(raw, dtype=object)
    canon = np.asarray(canon, dtype=object)
    n = len(raw)
    rng = np.random.default_rng(seed)
    vals = np.empty(n_boot)
    for b in range(n_boot):
        idx = rng.integers(0, n, n)
        r = len(set(raw[idx]))
        c = len(set(canon[idx]))
        vals[b] = 100 * (r - c) / r
    point = 100 * (len(set(raw)) - len(set(canon))) / len(set(raw))
    lo, hi = np.percentile(vals, [2.5, 97.5])
    return {"point_pct": round(point, 3), "ci95": [round(float(lo), 3), round(float(hi), 3)],
            "n_boot": n_boot, "seed": seed}


def cluster_key(db_id, sql):
    """One distinct gold SQL per database; Spider pairs a SQL string with several questions."""
    return (db_id, " ".join(sql.lower().split()))


def clusters(rows, templates):
    out = {}
    for row, t in zip(rows, templates):
        out.setdefault(cluster_key(row["db_id"], row["query"]), []).append(t)
    return out


def dedup_templates(cl):
    return [ts[0] for ts in cl.values()]


def raw_templates(cl):
    return [t for ts in cl.values() for t in ts]


def cluster_bootstrap_share70(cl, n_boot=2000, seed=13):
    """Dedup minus raw share (pp) of templates covering 70%, resampling SQL clusters."""
    keys = list(cl)
    rng = np.random.default_rng(seed)
    diffs = np.empty(n_boot)
    for b in range(n_boot):
        raw, dd = Counter(), Counter()
        for i in rng.integers(0, len(keys), len(keys)):
            ts = cl[keys[i]]
            raw.update(ts)
            dd[ts[0]] += 1
        diffs[b] = coverage(dd)[70]["share_pct"] - coverage(raw)[70]["share_pct"]
    point = coverage(Counter(dedup_templates(cl)))[70]["share_pct"] - coverage(Counter(raw_templates(cl)))[70]["share_pct"]
    lo, hi = np.percentile(diffs, [2.5, 97.5])
    return {"point_pp": round(point, 3), "ci95": [round(float(lo), 3), round(float(hi), 3)],
            "half_width_pp": round(float(hi - lo) / 2, 3), "clusters": len(keys), "n_boot": n_boot, "seed": seed}


def head_duplication(cl, top_share=0.10):
    """Mean questions per distinct SQL, for SQL whose raw template is in the top share of templates versus the rest."""
    counts = Counter(raw_templates(cl))
    k = max(1, int(round(top_share * len(counts))))
    head = {t for t, _ in counts.most_common(k)}
    h = [len(ts) for ts in cl.values() if ts[0] in head]
    r = [len(ts) for ts in cl.values() if ts[0] not in head]
    return {"head_templates": k, "head_mean_questions": round(float(np.mean(h)), 4),
            "rest_mean_questions": round(float(np.mean(r)), 4) if r else None,
            "head_clusters": len(h), "rest_clusters": len(r)}
