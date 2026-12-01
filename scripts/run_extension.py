"""Sealed evaluation run (PROTOCOL.md). Refuses to start if the seal is broken or the run directory exists."""
import json
import math
import os
import statistics
import sys

from runlib import PKG, integrity, run_grid

RUN_DIR = "results/extension-run1"
COHORT = range(1, 61)
ARMS = (("warm", 0.1), ("random", 0.1), ("random", 1.0), ("random", 3.0))
T975 = 2.0010  # t quantile, 59 degrees of freedom


def ci(logs):
    m, se = statistics.mean(logs), statistics.stdev(logs) / math.sqrt(len(logs))
    return {"n": len(logs), "ratio": math.exp(m), "lo": math.exp(m - T975 * se), "hi": math.exp(m + T975 * se)}


def analyse(rows):
    by = {(r["layout_seed"], r["start"], r["budget_frac"]): r["psi_r"] for r in rows}
    seeds = [s for s in COHORT if all((s, a, f) in by for a, f in ARMS)]
    pe = ci([math.log(by[(s, "warm", 0.1)] / by[(s, "random", 1.0)]) for s in seeds])
    same = ci([math.log(by[(s, "warm", 0.1)] / by[(s, "random", 0.1)]) for s in seeds])
    vs3 = ci([math.log(by[(s, "warm", 0.1)] / by[(s, "random", 3.0)]) for s in seeds])
    wins = sum(by[(s, "warm", 0.1)] < by[(s, "random", 0.1)] for s in seeds)
    if len(seeds) < 54:
        verdict = "inconclusive: fewer than 54 complete instances"
    elif max(pe["hi"] / pe["ratio"], pe["ratio"] / pe["lo"]) > 1.03:
        verdict = "inconclusive: primary CI half-width above 3%"
    elif pe["hi"] <= 1.03 and same["hi"] < 1.0:
        verdict = "(a) supported"
    elif same["hi"] < 1.0:
        verdict = "(b) partial: warm beats cold at 0.1 N^2 but not within 3% of cold at N^2"
    else:
        verdict = "(c) mechanism fails: warm not lower than cold at 0.1 N^2"
    return {"complete_instances": len(seeds), "primary_warm01_over_cold1": pe, "warm01_over_cold01": same,
            "warm01_over_cold3": vs3, "warm_wins_at_01": wins, "verdict": verdict}


def main():
    problems = integrity.check_seal(PKG)
    if problems:
        raise SystemExit("seal check failed: " + "; ".join(problems))
    grid = [(4, s, s, f, a) for s in COHORT for a, f in ARMS]
    out = run_grid(RUN_DIR, grid)
    rows = [json.loads(line) for line in open(os.path.join(out, "records.jsonl"))]
    result = analyse(rows)
    with integrity.open_new(os.path.join(out, "analysis.json")) as f:
        json.dump(result, f, indent=1)
    print(json.dumps(result, indent=1))


if __name__ == "__main__":
    sys.exit(main())
