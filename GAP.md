# Gap: arXiv 2510.03126v1 (Song, Daglis, Filler, Saeed)

## Demonstrated
The paper places and routes transistor-level netlists on randomly perturbed approximate-mesh layouts for nanomodular electronics, where every chip has its own layout. Placement is simulated annealing (SA) over same-type moves and swaps, with the sum of per-net MST lengths as cost (Section V-B, Algorithm 1). Data: five circuits synthesized with Synopsys Design Compiler, from a 42-transistor full adder to a 350,884-transistor RISC-V core (Table II); netlists are not released. Results are C++ on one AMD EPYC 9754. Assumptions: random initial mapping, an iteration budget of T_N = N^2 per block of N components, nets of 32 or more pins left out of the cost. Fig. 4b (Cir.2, 4,976 transistors) shows Psi_r falling steeply with SA iterations and flattening near T_N = N^2. Table III gives Psi_r for the full adder of 123 (Euclidean direct MST after SA) and 168 (routed, Small).

## Reproducible here
No code, netlists or outputs are released, so nothing can be replayed. What can be checked is a separately implemented Python version of the SA placement and its MST cost on our own netlists: ripple-carry adders built from CMOS NAND2 gates (36 transistors per bit). The check is the shape of Fig. 4b (Psi_r falls with the iteration budget, then flattens near N^2), not its numbers. Routing, partitioning, semantics-aware partitioning and every wall-clock ratio (952x, 108x) are out of scope.

## Weakness
SA starts from a random mapping (Algorithm 1, line 1) and the paper spends T_N = N^2 iterations per block. The paper itself puts algorithm runtime on the critical path of chip production (Table IV: 2.8 days of algorithm time for Cir.4 with Small). The early high-temperature phase of SA mainly recovers coarse locality that the netlist structure already implies, and the paper does not test a structured initial mapping that could cut that phase.

## Prior work
In the chosen paper, the closest step is the partition-based floorplanning (Section V-A) and the virtual pins, which give SA a coarse structure per block; neither changes the initial mapping inside a block. Warm-started or low-temperature annealing after a constructive placement is a long-standing practice in VLSI placement, so the idea is not new in general; whether it holds on per-chip random approximate-mesh layouts with twice as many physical sites as transistors was not searched (quick depth).

## Outcomes
- Useful: a netlist-ordered warm start with a cooler SA reaches the cold-start N^2 wire length within 3% at one tenth of the iterations.
- Tie: the warm start helps only at very small budgets and is within 3% of cold start at equal budget; no saving in iterations.
- Failure: the warm start is worse than a random start at the same budget, meaning the cooler schedule traps SA in the poor locality of a 1D ordering on a 2D mesh.
