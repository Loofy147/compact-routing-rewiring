# Compact Routing and Rewiring Experiments

This repository contains two related-but-distinct exploratory tracks: graph-based compact routing, and small finite-domain experiments about recovering/representing operations. The code is research/prototype material, not a production routing library or a security boundary.

## 1. Graph-routing experiments

- `routing_frontier.py` compares next-hop policy representations on bounded-degree trees, random cubic graphs, prism graphs, Euclidean MSTs, and Gabriel graphs.
- `rewiring_dose.py` applies degree-preserving double-edge swaps to a prism graph and compares heuristic labeling search with a local improvement phase.

For node (u) and target (t), an allowed next hop is any neighbor that decreases shortest-path distance to (t) by one. Once a target labeling is selected, the code groups consecutive target ranks into runs whose allowed-port masks have a nonempty intersection. The greedy segmentation is optimal for that fixed sequence/order; it does **not** prove that the selected target labeling is globally optimal.

### Interpret the outputs carefully

- The labeling search tests a limited family of candidate orders. Its run counts are attainable upper bounds on the best possible state for the studied graph, not proofs of a minimum over all labelings.
- `part1` reports payload estimates for run-start ranks plus port codes versus a full next-hop table. It excludes run-count headers, the global node/target labeling map, and some runtime bookkeeping.
- `part2` uses a shared, conservative port width derived from the maximum degree across the graph family being compared. Its per-node budget is an upper-bound model for run starts, ports, and the run count; it does not claim a compiler/runtime-specific byte count. Runtime rank adjustment for omitting the current node from its own target sequence is not included in the probe estimate.
- The lossy frontier's route success and stretch are measured on a fixed sample of source-target pairs for each selected graph. They are not universal guarantees.
- Rewiring doses within each replicate are snapshots from the same accepted-swap sequence, and the labeling-search randomness is paired across doses. The program reports accepted swaps, so incomplete doses are visible. This improves the comparison design but does not turn the experiment into a theorem or eliminate graph-sampling uncertainty.

## 2. Finite-domain operation experiments

- `e0_layers.sh` displays one arithmetic function at source, bytecode, assembly, and machine-code layers.
- `e1_selfmod.c` changes instruction bytes in a tiny x86-64 function.
- `e2_bclean.c` compares hill climbing, simulated annealing, and random search over a declared set of 1,280 candidate operations. Each method/budget/seed now receives the same number of candidate evaluations.
- `e3_twin_audit.c` exhaustively groups candidates by behavior on train points, held-out points, and the full declared 256-input domain.
- `e4_compact_state.c` compares a one-operation base with exact patches and a full table for three fixed targets. Patch output values use range offsets, and the lower offset is included in the bit estimate. Fixed schema/header costs remain outside this idealized payload comparison.
- `common.h` contains the shared x86-64 executable-memory harness.

These experiments establish properties only inside their declared candidate classes and finite input domains. They do not establish a general method for reverse engineering arbitrary programs.

## Requirements

- Python 3.9+ and NumPy.
- Linux on x86-64, GCC, and `objdump` for the complete suite.
- Permission to create writable-and-executable (`RWX`) `mmap` pages for `e1`–`e4`. Hardened systems may prohibit this; the suite will fail rather than silently claim success.

Install the Python dependency:

```sh
python3 -m pip install -r requirements.txt
```

## Verify and run

Run the fast regression tests:

```sh
python3 -m unittest discover -s tests -v
```

Run the complete (CPU-intensive) experimental suite:

```sh
./run_all.sh
```

The full runner fails on build or runtime errors, avoids requesting an executable stack, and writes the reproduction output to `results_log.txt`. Generated logs and binaries are not committed. A GitHub Actions workflow runs the Python regression tests and performs C syntax checks; it does not execute the RWX demonstrations.

## Research status

See [`RESULTS.md`](RESULTS.md) for measured outputs tied to a specific source snapshot and environment. See [`FINDINGS.md`](FINDINGS.md) for the claim-status ledger, what the regression tests support, and remaining limits on interpretation.
