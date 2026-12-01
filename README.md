# Warm-start simulated annealing placement: a small local study

## What this is
A separate Python implementation of the simulated annealing (SA) placement step from arXiv 2510.03126v1 (Song, Daglis, Filler, Saeed, "Algorithmic Tradeoff Exploration for Component Placement and Wire Routing in Nanomodular Electronics"), plus one measured extension. It covers placement only, scored by pre-routing MST wire length (Psi_r). It is a reimplementation, not a run of released code: the paper has no released code.

## The question
Does a netlist-ordered warm start, with the start temperature scaled by 0.05, at 0.1 N^2 iterations come within 3% of a cold random start at N^2 iterations?

## The finding
- Primary, over 60 of 60 instances of a 4-bit NAND2 ripple adder (144 transistors, seeds 1 to 60): warm 0.1 N^2 over cold N^2 = 1.505 (95% CI 1.476 to 1.535). The sealed target was an upper bound of at most 1.03, so the hypothesis failed. Sealed verdict (b), partial.
- Control at equal budget: warm 0.1 N^2 over cold 0.1 N^2 = 0.934 (95% CI 0.919 to 0.949); the warm start was lower in 53 of 60 instances.
- Against cold 3 N^2: 1.715 (95% CI 1.690 to 1.741).

## Reproduced, extended, applied
- Reproduced (2-bit slice, 3 seeds): the paper's ordering of wire length over 0.01, 0.1 and 1 N^2 held (508.79, 326.68, 224.65). The plateau near N^2 did not: 3 N^2 was 8.6% below N^2, outside our 5% tolerance. See BASELINE_FIDELITY.md.
- Extended: the warm-start protocol in PROTOCOL.md, sealed in results/freeze.json before the run.
- Application: website/ lets you pick a cold budget, compare the warm start against it with intervals, and export the comparison as JSON that website/tools/check_export.py checks.

## Install and run
```
cd environment && uv sync && cd ..
environment/.venv/bin/python -B -m pytest -q tests
python3 -B validate/validate_extension.py --out results/extension-validation.check.json
cd website && npm ci && npm run build && npm run check && npm run preview
```
The sealed run itself is `environment/.venv/bin/python scripts/run_extension.py` (about 8 minutes on a laptop). The clean rerun is `environment/.venv/bin/python -B validate/rerun_clean.py`, then `python3 -B validate/compare_rerun.py`; both refuse to overwrite existing results.

## Evidence labels
actual local execution (baseline, extension), locally frozen (protocol), separately implemented local validation (14 of 14 checks, 7 of 7 corruptions rejected), clean rerun (720 of 720 values bitwise equal), locally QA checked (site), awaiting deployment (hosting).

## Limits
- One circuit family, 144 transistors, far smaller than the paper's 4,976-transistor Cir.2, whose netlists are not released.
- One warm-start temperature scale tested.
- Our cold SA had not plateaued at N^2, so the N^2 reference is ours, not the paper's converged point.
- Routing, partitioning, virtual pins and the paper's runtime ratios are out of scope.

## Licenses and credits
Our code: MIT (LICENSE). Third-party credits: THIRD_PARTY_NOTICES.md. Data and source terms: DATA_AND_LICENSES.md.

Written with AI assistance and checked by Harsh Kashyap. Not affiliated with or endorsed by the paper's authors or their institutions.
