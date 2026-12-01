# Baseline fidelity

Written before the baseline ran. Results are appended under Verdict.

## Reported
Fig. 4b of arXiv 2510.03126v1 (page 8, Cir.2, 4,976 transistors, Small approach): Psi_r falls steeply as the SA iteration count grows and plateaus; the paper places convergence near T_N = N^2 iterations. Table III (page 7) gives Psi_r 123 for the 42-transistor full adder (Cir.1) under Euclidean direct MST after SA. No code, netlists or outputs are released, so no released-output replay is possible.

## Ours
- Separately implemented Python SA (src/nmplace.py), not the authors' C++.
- Netlist: our own ripple-carry adder from CMOS NAND2 gates, 36 transistors per bit, not the Synopsys netlists. Development slice: 2-bit adder (72 transistors, 144 physical sites), layout seeds 101, 102, 103, SA seed equal to the layout seed.
- Budgets: 0.01, 0.1, 1 and 3 times N^2 iterations, N = 72 logical transistors. Random initial mapping (the paper's setting).
- Cost: Euclidean MST per net, pins at component centers, I/O pins fixed on the perimeter, nets of 32 or more pins dropped (VDD here). Temperature schedule and move radius are our own (see the module docstring), since the paper gives no numeric T, k_T or epsilon.
- One small 1-bit check (36 transistors, seeds 101 to 103, budget N^2) for scale against the Table III value, reported but not tested, since the netlists differ.

## Tolerance
The baseline reproduces the reported ordering if, for the mean over the 3 seeds: Psi_r(0.01 N^2) > Psi_r(0.1 N^2) > Psi_r(N^2), and Psi_r(3 N^2) is within 5% of Psi_r(N^2) (the plateau). Absolute Psi_r is not compared with the paper.

## Verdict
Run 2026-12-01 through `prt heavy`, output in results/baseline-dev/ (records.jsonl, summary.json, progress.jsonl, 15 gzip receipts). Evidence label: actual local execution, separately implemented.

| Budget (x N^2) | 2-bit mean Psi_r over 3 seeds | Per seed (101, 102, 103) |
|---|---|---|
| 0.01 | 508.79 | 495.21, 520.52, 510.64 |
| 0.1 | 326.68 | 319.07, 341.69, 319.28 |
| 1 | 224.65 | 235.94, 211.55, 226.46 |
| 3 | 205.25 | 208.53, 204.11, 203.11 |

- Ordering Psi_r(0.01) > Psi_r(0.1) > Psi_r(1): within tolerance (3 of 3 budget steps fall, in the mean).
- Plateau: Psi_r(3 N^2) is 8.6% below Psi_r(N^2), outside the 5% tolerance. Our SA has not flattened at N^2 on a 72-transistor adder.
- 1-bit adder (36 transistors) at N^2: mean Psi_r 127.08 (118.50, 137.54, 125.22). The paper's Cir.1 value is 123 for a different 42-transistor netlist; not compared.

Discrepancy decision: the steep fall is reproduced and the plateau position is not. Likely causes, untested: our own temperature schedule (T0 * 1e-4 end point, move radius rule) and pins at component centers. We do not tune the schedule to force a plateau. The protocol keeps the paper's N^2 budget as the reference and adds cold start at 3 N^2 as a secondary measure, so a result against N^2 is read with this gap in view.
