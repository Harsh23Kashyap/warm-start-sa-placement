"""Discriminating-power check on the development slice (pre-seal): warm start at 0.1 N^2 against the baseline cold runs."""
import json
import math
import os
import statistics

from runlib import PKG, run_grid

SEEDS = (101, 102, 103)
out = run_grid("results/power-dev", [(2, s, s, 0.1, "warm") for s in SEEDS])
warm = {r["layout_seed"]: r for r in map(json.loads, open(os.path.join(out, "records.jsonl")))}
cold = {}
for r in map(json.loads, open(os.path.join(PKG, "results/baseline-dev/records.jsonl"))):
    if r["bits"] == 2:
        cold[(r["layout_seed"], r["budget_frac"])] = r
lr_full = [math.log(warm[s]["psi_r"] / cold[(s, 1.0)]["psi_r"]) for s in SEEDS]
lr_same = [math.log(warm[s]["psi_r"] / cold[(s, 0.1)]["psi_r"]) for s in SEEDS]
sd = max(statistics.stdev(lr_full), statistics.stdev(lr_same))
half_width = math.log(1.02)
n_needed = math.ceil((2.0 * sd / half_width) ** 2)
res = {"seeds": SEEDS, "log_ratio_warm01_vs_cold1": lr_full, "log_ratio_warm01_vs_cold01": lr_same,
       "mean_ratio_vs_cold1": math.exp(statistics.mean(lr_full)), "mean_ratio_vs_cold01": math.exp(statistics.mean(lr_same)),
       "sd_log_ratio_max": sd, "precision_floor_half_width_ratio": 1.02, "n_needed_t_approx": n_needed,
       "warm_initial_psi_r": [warm[s]["psi_r_initial"] for s in SEEDS], "cold_initial_psi_r": [cold[(s, 0.1)]["psi_r_initial"] for s in SEEDS],
       "warm_seconds": [warm[s]["seconds"] for s in SEEDS]}
with open(os.path.join(out, "summary.json"), "x") as f:
    json.dump(res, f, indent=1)
print(json.dumps(res, indent=1))
