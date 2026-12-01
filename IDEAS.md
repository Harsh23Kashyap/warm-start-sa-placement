# Ideas

## Candidates
1. Warm start: map transistors in breadth-first netlist order along a boustrophedon walk of same-type physical sites, then run SA with the start temperature scaled down, and ask whether 0.1 N^2 iterations reach the cold-start N^2 wire length.
2. Budget scaling: measure the iteration count at which Psi_r reaches within 1% of its value at 3 N^2 for adders of 2, 4 and 8 bits, and test whether it grows as N^2 (the paper's budget) or slower.
3. Pin offsets: the paper places pins at component locations; give each of the three pins a distinct offset inside the component and measure how much Psi_r changes, which bears on whether the MST cost tracks routed length.

## Novelty check
Not searched (quick depth). The closest paper met in the reading is the chosen paper itself, arXiv 2510.03126v1, whose virtual pins (Section V-B) and partition floorplanning (Section V-A) add coarse structure before SA but keep a random initial mapping within each block. No citing work was looked up.

## Chosen hypothesis
Candidate 1. Mechanism: on a random mesh, the first part of a cold SA run spends its high-temperature moves building coarse locality. A breadth-first netlist ordering already places most transistors that share a net near each other along the walk, so SA can start cooler and skip that phase. Prediction: at a budget of 0.1 N^2 iterations, warm-start SA gives Psi_r no more than 3% above cold-start SA at N^2, and lower than cold-start SA at the same 0.1 N^2. Outcomes that can be told apart: (a) both hold, the saving is real; (b) warm beats cold at 0.1 N^2 but stays more than 3% above cold at N^2, the warm start helps only partly; (c) warm is not lower than cold at 0.1 N^2, the mechanism fails. A mechanism check: the warm start's initial Psi_r must be below the random start's initial Psi_r; if it is not, the ordering supplied no locality and outcome (c) is expected for that reason.
