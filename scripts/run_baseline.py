"""Development-slice baseline (pre-seal): Psi_r against SA budget with a random start, BASELINE_FIDELITY.md settings."""
import json
import os
import statistics

from runlib import PKG, run_grid

SEEDS = (101, 102, 103)
BUDGETS = (0.01, 0.1, 1.0, 3.0)

grid = [(2, s, s, f, "random") for f in BUDGETS for s in SEEDS] + [(1, s, s, 1.0, "random") for s in SEEDS]
out = run_grid("results/baseline-dev", grid)
rows = [json.loads(line) for line in open(os.path.join(out, "records.jsonl"))]
summary = {}
for bits, frac in [(2, f) for f in BUDGETS] + [(1, 1.0)]:
    vals = [r["psi_r"] for r in rows if r["bits"] == bits and r["budget_frac"] == frac]
    summary[f"{bits}bit_{frac}N2"] = {"n": len(vals), "mean_psi_r": statistics.mean(vals), "values": vals}
m = {f: summary[f"2bit_{f}N2"]["mean_psi_r"] for f in BUDGETS}
summary["ordering_ok"] = m[0.01] > m[0.1] > m[1.0]
summary["plateau_rel_change_3N2_vs_N2"] = (m[3.0] - m[1.0]) / m[1.0]
summary["plateau_ok"] = abs(summary["plateau_rel_change_3N2_vs_N2"]) <= 0.05
with open(os.path.join(out, "summary.json"), "x") as f:
    json.dump(summary, f, indent=1)
print(json.dumps({k: v for k, v in summary.items() if not isinstance(v, dict)}, indent=1))
for k, v in summary.items():
    if isinstance(v, dict):
        print(k, round(v["mean_psi_r"], 2), [round(x, 2) for x in v["values"]])
