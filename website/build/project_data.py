"""Write public/data.json from validated results only. Fails if a validation did not pass or its input hash changed."""
import hashlib
import json
import os

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(os.path.dirname(__file__), "..", "public", "data.json")


def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


REFERENCES = [
    ("cold01", "0.1", "C4", "warm01_over_cold01", "random 0.1", "results/extension-run1/analysis.json#/warm01_over_cold01"),
    ("cold1", "1", "C1", "primary", "random 1.0", "results/extension-run1/analysis.json#/primary_warm01_over_cold1"),
    ("cold3", "3", "C5", "warm01_over_cold3", "random 3.0", "results/extension-run1/analysis.json#/warm01_over_cold3"),
]


def fmt(x):
    return f"{x:.3f}"


def references():
    """Warm start at 0.1 N^2 over each cold start budget, from the separate validator's recomputation."""
    rec = json.load(open(os.path.join(PKG, "results", "extension-validation.json")))["recomputed"]
    claims = {c["id"]: c for c in json.load(open(os.path.join(PKG, "claims.json")))["claims"]}
    wall = rec["wall_seconds_per_arm"]
    out = []
    for ref_id, budget, claim_id, key, wall_key, evidence in REFERENCES:
        r = rec[key]
        row = {"id": ref_id, "budget_n2": budget, "claim_id": claim_id, "label": claims[claim_id]["label"], "evidence": evidence,
               "n": r["n"], "ratio": fmt(r["ratio"]), "lo": fmt(r["lo"]), "hi": fmt(r["hi"]),
               "cold_wall_s": f"{wall[wall_key]:.1f}", "warm_wall_s": f"{wall['warm 0.1']:.1f}"}
        for field in ("ratio", "lo", "hi"):
            assert row[field] in claims[claim_id]["display_values"], f"{ref_id} {field} {row[field]} not in {claim_id}"
        assert row["cold_wall_s"] in claims["C7"]["display_values"] and row["warm_wall_s"] in claims["C7"]["display_values"]
        out.append(row)
    return out


def main():
    validations = [f for f in os.listdir(os.path.join(PKG, "results")) if f.endswith("-validation.json")]
    assert validations, "no validation results"
    for name in validations:
        rec = json.load(open(os.path.join(PKG, "results", name)))
        assert rec["passed"] is True, f"{name} did not pass"
        for rel, digest in rec["inputs"].items():
            if rel.endswith("(240 files, sha256 of sorted concatenation)"):
                folder = os.path.join(PKG, rel.split(" (")[0])
                parts = sorted(os.path.join(folder, f) for f in os.listdir(folder) if f.endswith(".json.gz"))
                actual = hashlib.sha256(b"".join(open(f, "rb").read() for f in parts)).hexdigest()
            else:
                actual = sha256(os.path.join(PKG, rel))
            assert actual == digest, f"{rel} changed after {name}"
    claims = json.load(open(os.path.join(PKG, "claims.json")))["claims"]
    data = {"schema": 1, "package_version": "1.0.0", "claims": [{k: c[k] for k in ("id", "text", "display_values")} for c in claims]}
    data["references"] = references()
    body = json.dumps(data, sort_keys=True)
    data["data_sha256"] = hashlib.sha256(body.encode()).hexdigest()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(data, f, indent=1)
    print("wrote", os.path.relpath(OUT, PKG))


if __name__ == "__main__":
    main()
