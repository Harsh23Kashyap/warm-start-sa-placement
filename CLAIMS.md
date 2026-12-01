# Claims

Every sentence and number that may appear on the site or in the email. Machine copy with JSON pointers: claims.json.

| ID | Claim | Label | Evidence |
|---|---|---|---|
| C1 | Over 60 of 60 instances of a 4-bit NAND2 adder (144 transistors, 288 sites), a netlist-ordered warm start at 0.1 N^2 iterations ends with 1.505 times the wire length of a cold start at N^2 (95% CI 1.476 to 1.535). | actual local execution | results/extension-run1/analysis.json, results/extension-validation.json |
| C2 | The sealed target was an upper bound of at most 1.03, so the hypothesis that the warm start matches the N^2 result within 3% failed. | actual local execution | PROTOCOL.md, analysis.json verdict |
| C3 | The 95% interval half-width is 2.0%, inside the 3% precision floor. | separately implemented local validation | extension-validation.json primary_half_width |
| C4 | At an equal budget of 0.1 N^2, the warm start ends at 0.934 times the cold start wire length (95% CI 0.919 to 0.949) and wins in 53 of 60 instances. | actual local execution | analysis.json warm01_over_cold01, warm_wins_at_01 |
| C5 | Against a cold start at 3 N^2 the warm start ratio is 1.715 (95% CI 1.690 to 1.741). | actual local execution | analysis.json warm01_over_cold3 |
| C6 | Mean initial wire length is 1181.12 for the warm start and 1489.42 for a random start over 60 instances each, so the ordering does supply locality. | separately implemented local validation | extension-validation.json recomputed |
| C7 | Summed wall seconds over 60 instances: warm 0.1 N^2 10.1, cold 0.1 N^2 9.9, cold N^2 47.1, cold 3 N^2 127.1. | actual local execution | extension-validation.json wall_seconds_per_arm |
| C8 | A separate validator passed 14 of 14 checks and rejected 7 of 7 corrupted copies of the outputs. | separately implemented local validation | extension-validation.json checks, corruption_tests |
| C9 | A clean rerun reproduced 720 of 720 wire length, initial wire length and T0 values bitwise and gave the same verdict. | clean rerun | results/rerun.json |
| C10 | On a 2-bit development slice (3 seeds) our cold SA fell from 508.79 to 326.68 to 224.65 at 0.01, 0.1 and 1 N^2, but at 3 N^2 it was still 8.6% lower than at N^2, so the plateau the paper shows near N^2 did not appear with our own schedule. | actual local execution | BASELINE_FIDELITY.md, results/baseline-dev/summary.json |
| C11 | Our code is a separate Python implementation of the placement and pre-routing MST wire length only; routing, partitioning and the paper's circuits and runtime ratios are not covered. | separately implemented local validation | PROTOCOL.md, src/nmplace.py |

C10 is a difference in setup (our own temperature schedule, move radius and pin positions; the paper gives no numeric T, k_T or epsilon), not a claim that the paper is wrong.
