"""Compare results/rerun1 with results/extension-run1 by the PROTOCOL.md rerun rule:
every Psi_r within 1e-9 relative and the same verdict. Writes results/rerun.json (write-once)."""
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from validate_extension import PKG, recompute, t_quantile, close  # noqa: E402  (validator, not producer)

FLOATS = ("psi_r", "psi_r_initial", "t0")
EXACT = ("bits", "n_logical", "n_physical", "nets_used", "nets_ignored", "layout_seed", "sa_seed", "start",
         "budget_frac", "iterations", "accepted")


def rows(d):
    return [json.loads(l) for l in open(os.path.join(PKG, d, "records.jsonl"))]


def main():
    a, b = rows("results/extension-run1"), rows("results/rerun1")
    prog = [json.loads(l) for l in open(os.path.join(PKG, "results/rerun1/progress.jsonl"))]
    diffs = []
    if len(a) != len(b):
        diffs.append(f"record count {len(a)} vs {len(b)}")
    failed = [p for p in prog if p["status"] != "ok"]
    if failed:
        diffs.append(f"{len(failed)} failed rerun calls")
    for i, (x, y) in enumerate(zip(a, b)):
        if set(x) != set(y):
            diffs.append(f"record {i}: field sets differ")
        for k in EXACT:
            if x.get(k) != y.get(k):
                diffs.append(f"record {i} {k}: {x.get(k)} vs {y.get(k)}")
        for k in FLOATS:
            if not close(x[k], y[k]):
                diffs.append(f"record {i} {k}: {x[k]!r} vs {y[k]!r}")
    tq = t_quantile(0.975, 59)
    ra, rb = recompute(a, tq), recompute(b, tq)
    if ra["verdict"] != rb["verdict"]:
        diffs.append(f"verdict {ra['verdict']} vs {rb['verdict']}")
    for k in ("primary", "warm01_over_cold01", "warm01_over_cold3"):
        for q in ("ratio", "lo", "hi"):
            if not close(ra[k][q], rb[k][q]):
                diffs.append(f"{k}.{q}: {ra[k][q]!r} vs {rb[k][q]!r}")
    if ra["warm_wins_at_01"] != rb["warm_wins_at_01"]:
        diffs.append("warm_wins_at_01 differs")
    exact_float = sum(x[k] == y[k] for x, y in zip(a, b) for k in FLOATS)
    out = {"label": "clean rerun",
           "environment": "same locked environment/.venv (Python 3.13.14, uv.lock), no new build; python -B, "
                          "PYTHONDONTWRITEBYTECODE=1, empty PYTHONPYCACHEPREFIX so no existing bytecode is read, "
                          "PATH=/usr/bin:/bin, PYTHONHASHSEED=0; run through prt heavy",
           "commands": ["cd ../../toolkit && python3 -m prt heavy -- "
                        "/usr/bin/env PYTHONDONTWRITEBYTECODE=1 python3 -B "
                        "<package>/validate/rerun_clean.py",
                        "python3 -B validate/compare_rerun.py"],
           "rerun_dir": "results/rerun1",
           "arms_rerun": "all 4 arms (warm 0.1 N^2; cold 0.1, 1, 3 N^2) for seeds 1 to 60, 240 calls",
           "compared": [f"records[*].{k}" for k in EXACT + FLOATS] +
                       ["verdict", "primary.ratio/lo/hi", "warm01_over_cold01.ratio/lo/hi",
                        "warm01_over_cold3.ratio/lo/hi", "warm_wins_at_01"],
           "excluded_fields": ["records[*].seconds (wall timings)"],
           "tolerances": {"floats": "1e-9 relative (PROTOCOL.md Rerun tolerance)", "other fields": "exact"},
           "bitwise_equal_floats": f"{exact_float} of {len(FLOATS) * min(len(a), len(b))}",
           "verdict_original": ra["verdict"], "verdict_rerun": rb["verdict"],
           "matched": not diffs, "differences": diffs[:50]}
    with open(os.path.join(PKG, "results", "rerun.json"), "x") as f:
        json.dump(out, f, indent=1)
    print(json.dumps({k: out[k] for k in ("matched", "bitwise_equal_floats", "verdict_rerun")}), len(diffs), "differences")


if __name__ == "__main__":
    sys.exit(main())
