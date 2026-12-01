# Protocol: warm-start SA placement on approximate-mesh layouts

## Status at registration
UNRUN; locally frozen on 2026-12-01 by `prt seal`. Nothing in the evaluation cohort has been run. Pre-seal looks at data are listed in results/exposure-ledger.md.

## Question
In SA placement for nanomodular electronics after arXiv 2510.03126v1, does a netlist-ordered warm start with a cooler schedule reach the wire length of the paper's cold start at N^2 iterations while using 0.1 N^2 iterations?

## Hypothesis
A breadth-first netlist order laid along a boustrophedon walk of same-type sites supplies the coarse locality that the high-temperature phase of cold SA builds, so SA can start at 0.05 times the calibrated T0. Prediction (a): warm start at 0.1 N^2 has Psi_r at most 3% above cold start at N^2, and below cold start at 0.1 N^2. The development slice (2-bit adder, 3 seeds) already showed warm at 0.1 N^2 about 38% above cold at N^2 and about 5% below cold at 0.1 N^2, so outcome (b) is the expected one; the run tests whether that holds on a larger circuit and a fresh cohort.

## Data
Generated, no download. 4-bit ripple-carry adder from CMOS NAND2 gates: 144 transistors (72 pMOS, 72 nMOS), 288 physical sites on a 17 x 17 approximate mesh with uniform jitter of 0.3 rho, half pMOS and half nMOS sites at random, 14 I/O pins on the perimeter. VDD and GND nets (32 or more pins) are left out of the cost, as in the paper.

## Evaluation cohort
Rule fixed now: layout seeds 1 to 60, SA seed equal to the layout seed, n = 60 instances. The independent unit is the instance (one layout and one SA seed); all four arms of an instance share the layout. The development slice (2-bit adder, seeds 101 to 103) was used before the seal and is excluded.

## Methods
src/nmplace.py, separately implemented: Algorithm 1 style SA with same-type move or swap inside a radius that shrinks with log T, incremental Euclidean MST cost over the nets a move touches, geometric cooling from T0 to T0 * 1e-4 over the iteration budget. T0 is calibrated from the random start so an average uphill move is accepted with probability 0.5. Arms per instance: warm start at 0.1 N^2 with T0 x 0.05; cold (random) start at 0.1 N^2, N^2 and 3 N^2 with T0 x 1. N = 144, so N^2 = 20,736. Runner: scripts/run_extension.py, one gzip receipt per instance and arm.

Mechanism check: mean warm-start initial Psi_r below mean random-start initial Psi_r over the 60 instances. If not, the ordering supplied no locality and any null result is read as such.

## Control
Cold start at 0.1 N^2 (equal budget, equal information on the layout and netlist) is the strongest equally informed control for the mechanism. Cold start at N^2 is the paper's setting and the reference for the primary endpoint.

## Primary endpoint
Geometric mean over instances of Psi_r(warm, 0.1 N^2) / Psi_r(cold, N^2), with a 95% t interval on the mean log ratio. Target for (a): upper bound at most 1.03.

## Analysis plan
- Unit: instance, n = 60, paired across arms; no clustering beyond the pairing.
- Sample size: on the development slice the larger standard deviation of the paired log ratios was 0.072 (3 seeds). For a 95% half-width of 2% (log 1.02) that needs about (2 x 0.072 / 0.0198)^2 = 54 instances; 60 is the smallest round cohort above that. Precision floor: if the achieved half-width of the primary ratio exceeds 3%, the result is inconclusive.
- Verdicts (scripts/run_extension.py `analyse`): (a) primary upper bound at most 1.03 and the warm over cold-at-0.1 ratio upper bound below 1; (b) only the second holds; (c) the warm over cold-at-0.1 upper bound is 1 or more. Equivalence margin for a tie against cold at N^2: 3%.
- Discordant pairs: count of instances where warm beats cold at 0.1 N^2, reported with the interval; no separate floor test at quick depth.
- Fewer than 54 complete instances: inconclusive.
- Seeds as above; no reruns with other seeds count toward the verdict.

## Secondary measures
Warm at 0.1 N^2 over cold at 3 N^2 (the baseline showed our cold SA still falling between N^2 and 3 N^2 on the 2-bit slice); initial Psi_r of each start; accepted move counts; wall seconds per arm.

## Costs
Estimated under 10 minutes of CPU on this laptop from one 0.83 s run at N^2; not yet measured for the cohort.

## Rerun tolerance
The code is deterministic for a given seed (test_deterministic). A clean rerun must reproduce every Psi_r to within 1e-9 relative and the same verdict.

## Failure handling
Failed instances are kept in progress.jsonl with stderr and their receipt; they are not retried inside the run. A fix goes in AMENDMENT-1.md and a new run directory. The runner refuses to overwrite results/extension-run1.

## Validation scope
Psi_r here is MST wire length before routing, on our own adder netlists, in pure Python. It says nothing about routed wire length, insulators, partitioning, the paper's circuits or its runtime ratios.

## Unrun
- The sealed evaluation: `cd <workspace>/toolkit && python3 -m prt heavy -- ./environment/.venv/bin/python ./scripts/run_extension.py`
- Routing (Algorithm 2), partitioning and virtual pins: not implemented.
- Yosys netlist route for the paper's full adder: not tried.
- Novelty search: not searched (quick depth).
