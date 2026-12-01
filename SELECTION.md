# Paper selection: Alexandros Daglis

Speed-first rule (Harsh, 1 Dec): at most 2 candidates, take the first that passes feasibility with pip or npm code, public data and a primary run under 30 minutes on CPU. No preliminary review file existed. Candidates came from the arXiv API query `au:Daglis` on 2026-12-01, filtered to papers on which he is an author in his architecture group and whose topic is not a kernel or cycle-level simulator study.

## Candidate 1: Algorithmic Tradeoff Exploration for Component Placement and Wire Routing in Nanomodular Electronics
- Venue and year: arXiv 2510.03126v1, 2025 (venue not stated in the arXiv record)
- Authors: Peidi Song, Alexandros Daglis, Michael Filler, Ahmed Saeed. Daglis is second author. Affiliations from the LaTeX source: Song, Daglis and Saeed at the School of Computer Science, Georgia Institute of Technology; Filler at the School of Chemical and Biomolecular Engineering, Georgia Institute of Technology. Peidi Song is listed as a student on https://adaglis.github.io/.
- Open access: https://arxiv.org/abs/2510.03126 (PDF 11 pages, source bundle available)
- Code: none released. The paper states "We implement our algorithms in C++" and the source bundle has no code link. No license to read.
- Data: circuits are synthesized with Synopsys Design Compiler (paid tool) and the netlists are not released. Cir.4 comes from https://github.com/ash-olakangal/RISC-V-Processor (no LICENSE file found at master or main); Cir.5 from https://github.com/ultraembedded/riscv (LICENSE read: "Copyright (c) 2014, ultraembedded. All rights reserved." followed by BSD-style redistribution terms). Component layouts are randomly generated, so layout data needs no download.
- Feasibility gate:
  - authorship: pass
  - access: pass
  - artifact: FAIL (no released code; the pip or npm criterion is not met)
  - data: partial (Cir.4 source has no license; the paid synthesis step must be replaced by a free tool such as the Yosys pip build `yowasp-yosys`, not yet tried)
  - compute fit: pass for a Python reimplementation at Cir.1 and a reduced Cir.2 scale; the paper's own Cir.2 SA run with T_N = N^2 iterations takes 147 s in C++, so a Python version at full Cir.2 scale would be much slower (unmeasured)
  - scale: the wire length versus partitioning tradeoff (Table III, Psi_r) and the iteration plateau near T_N = N^2 (Fig. 4b) are quality metrics that should still show on small circuits; the headline 952x and 108x figures are wall-clock ratios and are excluded
- Substance scores: scientific value 18/30, centrality 15/25, headroom 14/20, scale invariance 9/15, application and fit 6/10. Total 62/100.

## Candidate 2: Preventing Rowhammer Exploits via Low-Cost Domain-Aware Memory Allocation (Citadel)
- Venue and year: arXiv 2409.15463v1, 2024; MICRO 2025 per the homepage
- Authors: Anish Saxena, Walter Wang, Alexandros Daglis. Daglis is last author. Affiliation fields are absent from the arXiv record and were not checked in the source.
- Open access: https://arxiv.org/abs/2409.15463
- Code: none linked in the source bundle. The method is "1600 LoC" integrated in "Ubuntu 20 (kernel 5.15)".
- Data: workloads run on a server; not checked further.
- Feasibility gate:
  - authorship: pass
  - access: pass
  - artifact: FAIL (no released code)
  - compute fit: FAIL (a modified Linux kernel allocator cannot run on an Apple laptop without a VM and a kernel build)
- Substance scores: not scored, gate failed on compute fit.

## Chosen paper
Chosen: Candidate 1, arXiv 2510.03126v1, as a separately implemented reimplementation, not as a reproduction of released code. Neither candidate passes the pip or npm code criterion, so this choice is conditional and reported as a blocker to the orchestrator. Why candidate 1 won: its placement step (simulated annealing over a random approximate-mesh layout with an MST wire length cost) is small enough to reimplement in Python with numpy, and its wire length and insulator metrics do not depend on wall-clock timing. Candidate 2 needs a kernel build and fails outright. If the orchestrator requires released pip or npm code, the next step is a third candidate, which the 2-candidate cap did not allow in this stage.
