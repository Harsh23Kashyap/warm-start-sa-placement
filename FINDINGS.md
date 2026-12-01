# Findings

Study: a netlist-ordered warm start for simulated annealing (SA) placement after arXiv 2510.03126v1 (Daglis and coauthors, nanomodular placement and routing). Our code is a separate Python implementation that covers placement only, scored by pre-routing MST wire length (Psi_r). Evidence label for all numbers below: actual local execution unless marked otherwise.

## Primary result
Over 60 of 60 instances of a 4-bit NAND2 ripple adder (144 transistors, 288 sites, seeds 1 to 60), a warm start at 0.1 N^2 iterations finished with 1.505 times the wire length of a cold start at N^2 (95% CI 1.476 to 1.535). The sealed target was an upper bound of at most 1.03. The hypothesis that the warm start comes within 3% of the N^2 result failed, and the sealed verdict is (b), partial.

The interval half-width is 2.0%, which is inside the 3% precision floor, so the result counts as conclusive.

## Control beside it
At an equal budget of 0.1 N^2, the warm start finished at 0.934 times the cold start wire length (95% CI 0.919 to 0.949) and was lower in 53 of 60 instances. Against a cold start at 3 N^2 the ratio was 1.715 (95% CI 1.690 to 1.741).

Mechanism check: mean initial wire length was 1181.12 for the warm start and 1489.42 for a random start (60 instances each), so the ordering does give the placement some locality. That explains a 6.6% gain at the low budget. It does not explain the gap to N^2.

Wall seconds summed over 60 instances: warm 0.1 N^2 10.1, cold 0.1 N^2 9.9, cold N^2 47.1, cold 3 N^2 127.1.

## Validation and rerun
- A separate validator (validate/validate_extension.py, stdlib only) passed 14 of 14 checks and rejected 7 of 7 corrupted copies of the outputs. Its recomputed primary was 1.5050 (CI 1.4756 to 1.5350). Label: separately implemented local validation.
- A clean rerun reproduced 720 of 720 wire length, initial wire length and T0 values bitwise and reached the same verdict. Label: clean rerun.

## What failed
- The primary hypothesis: 1.505 against a target of at most 1.03.
- The baseline plateau. On a 2-bit slice (3 seeds), our cold SA dropped from 508.79 to 326.68 to 224.65 at 0.01, 0.1 and 1 N^2, the same ordering the paper reports. At 3 N^2 it was still 8.6% below the N^2 value, which is outside our 5% tolerance, so we did not see the plateau near N^2 that the paper's Fig. 4b shows. We attribute this to a difference in setup. The paper gives no numeric T, k_T or epsilon, so the temperature schedule, move radius and pin positions are our own choices. We are not claiming the paper is wrong.

## Limits
- One circuit family (our own NAND2 ripple adders), 144 transistors at evaluation, far smaller than the paper's 4,976-transistor Cir.2. The paper's Synopsys netlists are not released.
- We tested one warm-start temperature scale (T0 x 0.05). A different scale or schedule might narrow the gap.
- Our cold SA had not plateaued at N^2, so the N^2 reference is our own and not the paper's converged point.
- Runtime ratios from the paper (952x, 108x) are out of scope.

## Unrun
- Routing (Algorithm 2), partitioning and virtual pins: not implemented.
- Yosys netlist route for the paper's full adder: not tried. One way to do it is `pip install yowasp-yosys`, then synthesize the 1-bit full adder.
- Novelty search: not searched (quick depth).
- Validator run on results/rerun1 itself: not run, because its progress lines have no psi_r field. validate/compare_rerun.py covers that run.
