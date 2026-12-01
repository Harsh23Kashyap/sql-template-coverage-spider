"""Check a template-comparison export from the site against the package.

Usage: python3 website/tools/check_export.py <export.json>

Accepts the file only if its data hash matches the built data.json, both templates exist with the same fields,
every count and rank is a display value of claim C14, each evidence pointer resolves in the saved run to the count
shown and to the template named, the order flag matches the ranks, and the claim ids are exactly ["C14"].
"""
import hashlib
import json
import os
import sys

WEB = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
PKG = os.path.dirname(WEB)


def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def resolve(doc, ptr):
    for part in ptr.strip("/").split("/"):
        doc = doc[int(part)] if isinstance(doc, list) else doc[part]
    return doc


def check_side(name, entry, cases, data, run, claim, problems):
    case = cases.get(entry.get("case"))
    if not case:
        problems.append(f"{name}: unknown case {entry.get('case')!r}")
        return None
    for key in ("template", "claim"):
        if entry.get(key) != case[key]:
            problems.append(f"{name}: {key} is {entry.get(key)!r}, expected {case[key]!r}")
    for side in ("per_question", "per_sql"):
        got = entry.get(side) or {}
        want = {"count": case[side]["count"], "rank": case[side]["rank"], "evidence": f"{data['run']}#{case[side]['at']}"}
        for key, value in want.items():
            if got.get(key) != value:
                problems.append(f"{name}: {side}.{key} is {got.get(key)!r}, expected {value!r}")
        for key in ("count", "rank"):
            if got.get(key) not in claim["display_values"]:
                problems.append(f"{name}: {side}.{key} {got.get(key)!r} is not a display value of C14")
        ptr = str(got.get("evidence", "")).partition("#")[2]
        try:
            n = resolve(run, ptr)
            row = resolve(run, ptr.rsplit("/", 1)[0])
        except (KeyError, IndexError, ValueError, TypeError) as exc:
            problems.append(f"{name}: {side} evidence does not resolve ({exc})")
            continue
        if f"{n:,}" != got.get("count"):
            problems.append(f"{name}: {side} evidence gives {n}, not {got.get('count')}")
        if row[0] != entry.get("template"):
            problems.append(f"{name}: {side} evidence names {row[0]!r}, not the exported template")
        rank = int(ptr.rstrip("/").split("/")[-2]) + 1
        if str(rank) != got.get("rank"):
            problems.append(f"{name}: {side} rank {got.get('rank')} does not match position {rank}")
    return entry


def main(argv):
    if len(argv) != 2:
        print(__doc__)
        return 2
    rec = load(argv[1])
    data_path = os.path.join(WEB, "dist", "data.json")
    if not os.path.exists(data_path):
        data_path = os.path.join(WEB, "public", "data.json")
    data = load(data_path)
    run_path = os.path.join(PKG, data["run"])
    run = load(run_path)
    claims = {c["id"]: c for c in load(os.path.join(PKG, "claims.json"))["claims"]}
    cases = {c["id"]: c for c in data["cases"]}
    problems = []

    body = {k: v for k, v in data.items() if k != "data_sha256"}
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != data["data_sha256"]:
        problems.append("data.json does not match its own data_sha256")
    if hashlib.sha256(open(run_path, "rb").read()).hexdigest() != data["run_sha256"]:
        problems.append("saved run changed since data.json was built")
    for key, want in (("schema", 1), ("kind", "template comparison"), ("package_version", data["package_version"]),
                      ("data_sha256", data["data_sha256"]), ("claim_ids", ["C14"])):
        if rec.get(key) != want:
            problems.append(f"{key} is {rec.get(key)!r}, expected {want!r}")

    a = check_side("selected", rec.get("selected") or {}, cases, data, run, claims["C14"], problems)
    b = check_side("compared", rec.get("compared") or {}, cases, data, run, claims["C14"], problems)
    if a and b:
        if a["case"] == b["case"]:
            problems.append("selected and compared are the same template")
        same = (int(a["per_question"]["rank"]) < int(b["per_question"]["rank"])) == (int(a["per_sql"]["rank"]) < int(b["per_sql"]["rank"]))
        if rec.get("order_same") is not same:
            problems.append(f"order_same is {rec.get('order_same')!r}, expected {same!r}")

    for p in problems:
        print("FAIL", p)
    if problems:
        print("export check FAIL")
        return 1
    print("export ok:", rec["selected"]["case"], "against", rec["compared"]["case"], "order same" if rec["order_same"] else "order swaps")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
