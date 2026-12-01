"""Accept a budget comparison exported by the site only if it matches the published data and claims.json.

Usage: python3 website/tools/check_export.py <export.json>   (run from the package folder)
"""
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.abspath(os.path.join(HERE, "..", ".."))
FIELDS = ("id", "budget_n2", "claim_id", "label", "evidence", "n", "ratio", "lo", "hi", "cold_wall_s", "warm_wall_s")


def load_data():
    for rel in ("dist/data.json", "public/data.json"):
        path = os.path.join(HERE, "..", rel)
        if os.path.exists(path):
            return json.load(open(path))
    raise SystemExit("FAIL no data.json in website/dist or website/public")


def check(export):
    problems = []
    data = load_data()
    body = {k: v for k, v in data.items() if k != "data_sha256"}
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != data["data_sha256"]:
        problems.append("published data.json does not match its own data_sha256")
    if export.get("data_sha256") != data["data_sha256"]:
        problems.append("export data_sha256 differs from the published data")
    if export.get("package_version") != data["package_version"]:
        problems.append("export package_version differs from the published data")
    claims = {c["id"] for c in json.load(open(os.path.join(PKG, "claims.json")))["claims"]}
    ids = export.get("claim_ids", [])
    problems += [f"claim {c} not in claims.json" for c in ids if c not in claims]
    refs = {r["id"]: r for r in data["references"]}
    rows = export.get("rows", [])
    if len(rows) != 2:
        problems.append(f"expected 2 compared rows, found {len(rows)}")
    if export.get("selected") == export.get("compare_with"):
        problems.append("selected and compare_with are the same budget")
    if [r.get("id") for r in rows] != [export.get("selected"), export.get("compare_with")]:
        problems.append("rows do not match selected and compare_with")
    for row in rows:
        ref = refs.get(row.get("id"))
        if ref is None:
            problems.append(f"unknown budget {row.get('id')}")
            continue
        for f in FIELDS:
            if row.get(f) != ref[f]:
                problems.append(f"{row['id']}.{f} is {row.get(f)!r}, published {ref[f]!r}")
        if ref["claim_id"] not in ids:
            problems.append(f"claim_ids lacks {ref['claim_id']} for {row['id']}")
    if "C7" not in ids:
        problems.append("claim_ids lacks C7 for the wall seconds")
    return problems


def main():
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    problems = check(json.load(open(sys.argv[1])))
    for p in problems:
        print("FAIL", p)
    print("export check", "FAIL" if problems else "PASS")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
