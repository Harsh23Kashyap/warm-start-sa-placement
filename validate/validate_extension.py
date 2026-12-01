"""Independent validator for results/extension-run1 (stdlib only, no producer import).

Recomputes the PROTOCOL.md primary endpoint (geometric mean of Psi_r(warm, 0.1 N^2) / Psi_r(cold, N^2)
with a 95% t interval on the mean log ratio), the secondary ratios, the discordant count, the
mechanism check and the verdict, and checks records against receipts, progress, grid and hashes.
Usage: validate_extension.py [RUN_DIR] [--out results/NAME-validation.json] [--compare-only]
"""
import copy
import glob
import gzip
import hashlib
import json
import math
import os
import sys

PKG = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
N = 144
N2 = N * N
ARMS = (("warm", 0.1), ("random", 0.1), ("random", 1.0), ("random", 3.0))
SEEDS = list(range(1, 61))
REL = 1e-9


def sha(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def t_quantile(p, df):
    """Student t quantile by bisection on a Simpson-integrated density (own implementation)."""
    c = math.exp(math.lgamma((df + 1) / 2) - math.lgamma(df / 2)) / math.sqrt(df * math.pi)

    def cdf(x):
        n = 4000
        h = x / n
        f = lambda t: c * (1 + t * t / df) ** (-(df + 1) / 2)
        s = f(0) + f(x) + sum((4 if k % 2 else 2) * f(k * h) for k in range(1, n))
        return 0.5 + s * h / 3

    lo, hi = 0.0, 10.0
    for _ in range(60):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if cdf(mid) < p else (lo, mid)
    return (lo + hi) / 2


def interval(logs, tq):
    n = len(logs)
    m = sum(logs) / n
    sd = math.sqrt(sum((x - m) ** 2 for x in logs) / (n - 1))
    se = sd / math.sqrt(n)
    return {"n": n, "ratio": math.exp(m), "lo": math.exp(m - tq * se), "hi": math.exp(m + tq * se)}


def recompute(rows, tq):
    by = {}
    for r in rows:
        by[(r["layout_seed"], r["start"], r["budget_frac"])] = r
    seeds = [s for s in SEEDS if all((s, a, f) in by for a, f in ARMS)]
    psi = lambda s, a, f: by[(s, a, f)]["psi_r"]
    pe = interval([math.log(psi(s, "warm", 0.1) / psi(s, "random", 1.0)) for s in seeds], tq)
    same = interval([math.log(psi(s, "warm", 0.1) / psi(s, "random", 0.1)) for s in seeds], tq)
    vs3 = interval([math.log(psi(s, "warm", 0.1) / psi(s, "random", 3.0)) for s in seeds], tq)
    wins = sum(psi(s, "warm", 0.1) < psi(s, "random", 0.1) for s in seeds)
    half = max(pe["hi"] / pe["ratio"], pe["ratio"] / pe["lo"])
    if len(seeds) < 54:
        verdict = "inconclusive"
    elif half > 1.03:
        verdict = "inconclusive"
    elif pe["hi"] <= 1.03 and same["hi"] < 1.0:
        verdict = "(a)"
    elif same["hi"] < 1.0:
        verdict = "(b)"
    else:
        verdict = "(c)"
    init_w = [by[(s, "warm", 0.1)]["psi_r_initial"] for s in seeds]
    init_r = [by[(s, "random", 0.1)]["psi_r_initial"] for s in seeds]
    secs = {f"{a} {f}": round(sum(by[(s, a, f)]["seconds"] for s in seeds), 1) for a, f in ARMS}
    return {"complete_instances": len(seeds), "primary_endpoint": pe["ratio"], "primary": pe,
            "warm01_over_cold01": same, "warm01_over_cold3": vs3, "warm_wins_at_01": wins,
            "primary_half_width": half - 1, "verdict": verdict,
            "mean_initial_warm": sum(init_w) / len(init_w), "mean_initial_random": sum(init_r) / len(init_r),
            "wall_seconds_per_arm": secs}


def close(a, b, rel=REL):
    return abs(a - b) <= rel * max(abs(a), abs(b), 1e-300)


def load(run_dir):
    d = os.path.join(PKG, run_dir)
    rows = [json.loads(l) for l in open(os.path.join(d, "records.jsonl"))]
    prog = [json.loads(l) for l in open(os.path.join(d, "progress.jsonl"))]
    receipts = [json.loads(gzip.open(p).read()) for p in sorted(glob.glob(os.path.join(d, "receipts", "*.json.gz")))]
    analysis = json.load(open(os.path.join(d, "analysis.json"))) if os.path.exists(os.path.join(d, "analysis.json")) else None
    return {"rows": rows, "progress": prog, "receipts": receipts, "analysis": analysis}


def run_checks(data, freeze, tq):
    rows, prog, recs = data["rows"], data["progress"], data["receipts"]
    checks = []
    add = lambda name, ok, detail="": checks.append({"name": name, "ok": bool(ok), "detail": detail})
    grid = [(s, a, f) for s in SEEDS for a, f in ARMS]
    add("count records == 240", len(rows) == 240, f"{len(rows)} records")
    add("count receipts == 240", len(recs) == 240, f"{len(recs)} receipts")
    ok_prog = [p for p in prog if p.get("status") == "ok"]
    add("progress: 240 ok, 0 failed", len(ok_prog) == 240 and len(prog) == 240,
        f"{len(ok_prog)} ok of {len(prog)} lines")
    # grid order and identity of each record
    order_ok = len(rows) == len(grid) and all(
        (r["layout_seed"], r["start"], r["budget_frac"]) == g and r["sa_seed"] == r["layout_seed"]
        for r, g in zip(rows, grid))
    add("records follow sealed grid order, sa_seed == layout_seed", order_ok)
    keys = [(r["layout_seed"], r["start"], r["budget_frac"]) for r in rows]
    add("no duplicate (seed, start, budget)", len(set(keys)) == len(keys))
    seeds = sorted({r["layout_seed"] for r in rows})
    add("split: cohort seeds exactly 1..60, dev seeds 101..103 absent", seeds == SEEDS, f"{len(seeds)} seeds")
    add("circuit: bits 4, N 144 logical, 288 sites, VDD/GND ignored",
        all(r["bits"] == 4 and r["n_logical"] == N and r["n_physical"] == 288 and sorted(r["nets_ignored"]) == ["GND", "VDD"]
            for r in rows))
    add("iterations == round(budget * N^2)",
        all(r["iterations"] == int(round(r["budget_frac"] * N2)) for r in rows))
    # receipts: command matches record, stdout matches record
    rec_ok, hash_ok = True, True
    want = {"src/nmplace.py": freeze["files"]["src/nmplace.py"], "scripts/place_one.py": freeze["files"]["scripts/place_one.py"]}
    for i, (r, rc) in enumerate(zip(rows, recs)):
        out = json.loads(rc["stdout"]) if rc.get("returncode") == 0 else None
        exp_cmd = ["4", str(r["layout_seed"]), str(r["sa_seed"]), str(r["budget_frac"]), r["start"]]
        stripped = {k: v for k, v in r.items() if k != "seconds"}
        if out != stripped or rc["cmd"][-5:] != exp_cmd or r["seconds"] != rc["seconds"]:
            rec_ok = False
        for p, h in rc["input_sha256"].items():
            rel = os.path.relpath(p, PKG)
            if want.get(rel) != h:
                hash_ok = False
    add("each record equals its receipt stdout, command and seconds", rec_ok and len(rows) == len(recs))
    add("receipt input hashes equal the sealed hashes in results/freeze.json", hash_ok)
    add("progress psi_r equals record psi_r in order",
        len(ok_prog) == len(rows) and all(p["psi_r"] == r["psi_r"] for p, r in zip(ok_prog, rows)))
    # within-instance identities
    by = {(r["layout_seed"], r["start"], r["budget_frac"]): r for r in rows}
    ident = True
    for s in SEEDS:
        try:
            cold = [by[(s, "random", f)] for f in (0.1, 1.0, 3.0)]
            w = by[(s, "warm", 0.1)]
        except KeyError:
            ident = False
            continue
        if len({c["psi_r_initial"] for c in cold}) != 1 or len({c["t0"] for c in cold}) != 1:
            ident = False
        if not close(w["t0"], 0.05 * cold[0]["t0"], 1e-12):
            ident = False
        if any(r["psi_r"] > r["psi_r_initial"] + 1e-9 for r in [w] + cold):
            ident = False
    add("identities: cold arms share start and T0; warm T0 = 0.05 x cold T0; final <= initial", ident)
    rc = recompute(rows, tq)
    a = data["analysis"]
    if a is not None:
        match = (rc["complete_instances"] == a["complete_instances"] and rc["warm_wins_at_01"] == a["warm_wins_at_01"]
                 and a["verdict"].startswith(rc["verdict"]))
        for mine, theirs in (("primary", "primary_warm01_over_cold1"), ("warm01_over_cold01", "warm01_over_cold01"),
                             ("warm01_over_cold3", "warm01_over_cold3")):
            match = match and close(rc[mine]["ratio"], a[theirs]["ratio"]) and rc[mine]["n"] == a[theirs]["n"]
            match = match and close(rc[mine]["lo"], a[theirs]["lo"], 1e-5) and close(rc[mine]["hi"], a[theirs]["hi"], 1e-5)
        add("recomputed endpoint, intervals, wins and verdict equal analysis.json", match,
            "ratio to 1e-9 relative; bounds to 1e-5 (runner uses t = 2.0010, validator computes t from the density)")
    add("mechanism check: mean warm initial Psi_r below mean random initial",
        rc["mean_initial_warm"] < rc["mean_initial_random"],
        f"{rc['mean_initial_warm']:.2f} vs {rc['mean_initial_random']:.2f}")
    return checks, rc


def corruptions(data):
    out = []
    d = copy.deepcopy(data); d["rows"][0], d["rows"][1] = d["rows"][1], d["rows"][0]
    out.append(("reorder: swap records 0 and 1", d))
    d = copy.deepcopy(data); d["rows"][2]["psi_r"] *= 1.001
    out.append(("score change: cold N^2 Psi_r of seed 1 times 1.001", d))
    d = copy.deepcopy(data); d["rows"][2]["psi_r"] *= 0.7; d["progress"][2]["psi_r"] = d["rows"][2]["psi_r"]
    out.append(("score change in record and progress together", d))
    d = copy.deepcopy(data); del d["rows"][4:8]
    out.append(("membership change: drop all four arms of seed 2", d))
    d = copy.deepcopy(data)
    for r in d["rows"][4:8]:
        r["layout_seed"] = r["sa_seed"] = 101
    out.append(("membership change: seed 2 relabelled as dev seed 101", d))
    d = copy.deepcopy(data); d["rows"][0]["start"], d["rows"][1]["start"] = "random", "warm"
    out.append(("label flip: warm and cold 0.1 N^2 of seed 1 swapped", d))
    d = copy.deepcopy(data); d["receipts"][0]["input_sha256"] = {k: "0" * 64 for k in d["receipts"][0]["input_sha256"]}
    out.append(("hash change: receipt 0 input hash altered", d))
    return out


def main():
    args = sys.argv[1:]
    run_dir = args[0] if args and not args[0].startswith("--") else "results/extension-run1"
    out_path = args[args.index("--out") + 1] if "--out" in args else "results/extension-validation.json"
    freeze = json.load(open(os.path.join(PKG, "results", "freeze.json")))
    tq = t_quantile(0.975, 59)
    data = load(run_dir)
    checks, rc = run_checks(data, freeze, tq)
    ctests = []
    for name, bad in corruptions(data):
        bad_checks, _ = run_checks(bad, freeze, tq)
        failed = [c["name"] for c in bad_checks if not c["ok"]]
        ctests.append({"name": name, "rejected": bool(failed), "failed_checks": failed})
    files = ["records.jsonl", "progress.jsonl", "analysis.json"]
    inputs = {f"{run_dir}/{f}": sha(os.path.join(PKG, run_dir, f)) for f in files if os.path.exists(os.path.join(PKG, run_dir, f))}
    inputs["PROTOCOL.md"] = sha(os.path.join(PKG, "PROTOCOL.md"))
    inputs["results/freeze.json"] = sha(os.path.join(PKG, "results", "freeze.json"))
    inputs[f"{run_dir}/receipts (240 files, sha256 of sorted concatenation)"] = hashlib.sha256(
        b"".join(open(p, "rb").read() for p in sorted(glob.glob(os.path.join(PKG, run_dir, "receipts", "*.json.gz"))))).hexdigest()
    result = {"validator": "validate/validate_extension.py", "inputs": inputs,
              "passed": all(c["ok"] for c in checks) and all(t["rejected"] for t in ctests),
              "checks": checks, "corruption_tests": ctests, "t_quantile_0975_df59": tq,
              "recomputed": {"primary_endpoint": rc["primary_endpoint"], **{k: v for k, v in rc.items() if k != "primary_endpoint"}}}
    path = os.path.join(PKG, out_path)
    with open(path, "x") as f:
        json.dump(result, f, indent=1)
    print(json.dumps({"passed": result["passed"], "failed": [c["name"] for c in checks if not c["ok"]],
                      "not_rejected": [t["name"] for t in ctests if not t["rejected"]],
                      "primary": rc["primary"], "verdict": rc["verdict"]}, indent=1))


if __name__ == "__main__":
    sys.exit(main())
