# Exposure ledger

Every look at data before the seal. Evaluation cohort seeds (4-bit adder, layout seeds 1 to 60) were not run before the seal.

| Date | Run | Slice | What was seen |
|---|---|---|---|
| 2026-12-01 | smoke test in the shell, not kept | 1-bit and 2-bit adder, layout seed 1, SA seed 1 | Psi_r for random and warm start at 0.01, 0.1, 1 N^2 |
| 2026-12-01 | results/baseline-dev | 2-bit adder seeds 101 to 103; 1-bit adder seeds 101 to 103 | cold-start Psi_r at 0.01, 0.1, 1, 3 N^2 |
| 2026-12-01 | results/power-dev | 2-bit adder seeds 101 to 103 | warm-start Psi_r at 0.1 N^2; paired log ratios |
| 2026-12-01 | one timing run, not kept | 4-bit adder seed 101, cold start at N^2 | 0.83 s wall time, Psi_r 447.23 |

WARM_T_SCALE = 0.05 was set before any warm run and was not tuned.
