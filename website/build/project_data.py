"""Write public/data.json from validated results only. Fails if a validation did not pass or its input hash changed."""
import hashlib
import json
import os

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(os.path.dirname(__file__), "..", "public", "data.json")
RUN = "results/primary/primary.json"
LEVELS = ("10", "30", "50", "70", "90", "100")


def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def count(n):
    return f"{n:,}"


def share(x):
    return f"{x:g}"


def build_cases(run):
    raw, dedup = run["raw"]["top5"], run["dedup"]["top5"]
    s_rank = {t: i for i, (t, _) in enumerate(dedup)}
    cases = []
    for i, (template, n) in enumerate(raw):
        j = s_rank[template]
        cases.append({
            "id": f"t{i + 1}", "template": template, "claim": "C14",
            "per_question": {"count": count(n), "rank": str(i + 1), "at": f"/raw/top5/{i}/1"},
            "per_sql": {"count": count(dedup[j][1]), "rank": str(j + 1), "at": f"/dedup/top5/{j}/1"},
        })
    return cases


def build_coverage(run):
    rows = []
    for level in LEVELS:
        q, s = run["raw"]["coverage"][level], run["dedup"]["coverage"][level]
        rows.append({"level": level, "claim": "C15",
                     "per_question": {"templates": count(q["templates"]), "share": share(q["share_pct"])},
                     "per_sql": {"templates": count(s["templates"]), "share": share(s["share_pct"])}})
    return rows


def build_headline(run):
    p = run["primary"]
    return {
        "point": f"{p['point_pp']:.2f}", "ci": [f"{p['ci95'][0]:.2f}", f"{p['ci95'][1]:.2f}"],
        "clusters": count(p["clusters"]), "queries": count(run["queries"]), "templates": count(run["raw"]["distinct_templates"]),
        "q70": count(run["raw"]["coverage"]["70"]["templates"]), "q70_share": share(run["raw"]["coverage"]["70"]["share_pct"]),
        "s70": count(run["dedup"]["coverage"]["70"]["templates"]), "s70_share": share(run["dedup"]["coverage"]["70"]["share_pct"]),
        "claims": ["C1", "C2", "C3"],
    }


def main():
    validations = [f for f in os.listdir(os.path.join(PKG, "results")) if f.endswith("-validation.json")]
    assert validations, "no validation results"
    for name in validations:
        rec = json.load(open(os.path.join(PKG, "results", name)))
        assert rec["passed"] is True, f"{name} did not pass"
        for rel, digest in rec["inputs"].items():
            assert sha256(os.path.join(PKG, rel)) == digest, f"{rel} changed after {name}"
    run = json.load(open(os.path.join(PKG, RUN)))
    claims = json.load(open(os.path.join(PKG, "claims.json")))["claims"]
    data = {"schema": 1, "package_version": "1.0.0", "run": RUN, "run_sha256": sha256(os.path.join(PKG, RUN)),
            "claims": [{k: c[k] for k in ("id", "text", "display_values", "label")} for c in claims],
            "headline": build_headline(run), "cases": build_cases(run), "coverage": build_coverage(run)}
    body = json.dumps(data, sort_keys=True)
    data["data_sha256"] = hashlib.sha256(body.encode()).hexdigest()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(data, f, indent=1)
    print("wrote", os.path.relpath(OUT, PKG))


if __name__ == "__main__":
    main()
