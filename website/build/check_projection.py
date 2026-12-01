"""Compare every field in dist/data.json back to claims.json and results/. Exit 1 on any difference."""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from project_data import PKG, RUN, build_cases, build_coverage, build_headline, sha256  # noqa: E402

DIST = os.path.join(os.path.dirname(__file__), "..", "dist", "data.json")


def main():
    data = json.load(open(DIST))
    claims = {c["id"]: c for c in json.load(open(os.path.join(PKG, "claims.json")))["claims"]}
    run = json.load(open(os.path.join(PKG, RUN)))
    problems = []
    for c in data["claims"]:
        src = claims.get(c["id"])
        if not src:
            problems.append(f"claim {c['id']} not in claims.json")
        elif any(src[k] != c[k] for k in ("text", "display_values", "label")):
            problems.append(f"claim {c['id']} differs from claims.json")
    if data["run_sha256"] != sha256(os.path.join(PKG, RUN)):
        problems.append("run hash differs")
    for key, fn in (("headline", build_headline), ("cases", build_cases), ("coverage", build_coverage)):
        if data[key] != fn(run):
            problems.append(f"{key} differs from {RUN}")
    for case in data["cases"]:
        vals = claims[case["claim"]]["display_values"]
        for side in ("per_question", "per_sql"):
            for v in (case[side]["count"], case[side]["rank"]):
                if v not in vals:
                    problems.append(f"{case['id']} {side} value {v} not a display value of {case['claim']}")
    for row in data["coverage"]:
        vals = claims[row["claim"]]["display_values"]
        for v in [row["level"]] + [row[s][k] for s in ("per_question", "per_sql") for k in ("templates", "share")]:
            if v not in vals:
                problems.append(f"coverage {row['level']} value {v} not a display value of {row['claim']}")
    h = data["headline"]
    shown = set(claims["C1"]["display_values"] + claims["C2"]["display_values"])
    for v in [h["point"], *h["ci"], h["clusters"], h["queries"], h["templates"], h["q70"], h["q70_share"], h["s70"], h["s70_share"]]:
        if v not in shown:
            problems.append(f"headline value {v} not in C1 or C2")
    for p in problems:
        print("FAIL", p)
    print("projection check", "FAIL" if problems else "PASS")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
