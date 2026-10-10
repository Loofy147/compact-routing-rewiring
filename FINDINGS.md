# Findings and Claim Ledger

This file separates implementation facts, locally tested properties, inferences, and open research questions. Numeric outcomes from a complete successful run are recorded separately in RESULTS.md and tied to a source snapshot and environment.

## Scope

The repository contains two experiment families:

1. Graph-structured target-indexed routing, run-based state compression, lossy policies, and degree-preserving rewiring.
2. Finite-domain operation search, observationally indistinguishable candidates, self-modifying x86-64 code, and idealized compact-state accounting.

These tracks share a concern with compact representations and inference, but they are not one unified theorem or one benchmark score.

## Claim ledger

| ID | Claim | Status | Evidence / boundary |
|---|---|---|---|
| G1 | For a fixed target order and nonempty allowed-port masks, greedy maximal-prefix segmentation minimizes the number of contiguous runs with a common allowed port. | FACT / ESTABLISHED | Greedy takes the longest feasible first interval. Any feasible partition can move its first boundary to that endpoint: the absorbed prefix has a common allowed port, and trimming or removing later intervals cannot increase the number of intervals. Apply the same exchange recursively to the suffix. A regression test also exhausts all nonzero 3-bit masks through length 5. |
| G2 | The next-hop masks identify precisely the neighbors that reduce shortest-path distance by one on the generated connected graphs. | EXPERIMENTALLY_SUPPORTED | Tests check each source/target pair for small tree, cubic, prism, MST, and Gabriel graphs. Not a proof of every possible input graph. |
| G3 | A policy retaining every run found for a fixed labeling routes all tested pairs along shortest paths. | EXPERIMENTALLY_SUPPORTED | All ordered non-self pairs are checked on a small prism graph. It validates the implementation for that case, not all graphs or all labelings. |
| G4 | The observed run count is the minimum possible over all target labelings. | UNKNOWN / OPEN | Only a finite candidate family is searched. Reported counts are achievable upper bounds, not global optimality certificates. |
| G5 | More rewiring necessarily raises routing run count, or there is a universal dose-response law. | UNKNOWN / OPEN | The paired experiment controls the proposal sequence and search RNG across doses, but graph sampling, finite replicates, heuristic label search, and non-monotonic individual swap effects remain. |
| G6 | The lossy policy's measured route-success rate generalizes to every source-target pair or other graphs. | CONTRADICTED as a guarantee | The metric is sample-based and the policy is intentionally approximate. The output is empirical, not a universal guarantee. |
| C1 | The operation-search benchmark covers all possible operations. | CONTRADICTED | Its candidate universe is explicitly 5 operation families × 256 signed 8-bit immediates. Any conclusion is limited to that 1,280-candidate class. |
| C2 | The exhaustive twin audit detects candidates that agree on the chosen train points but differ elsewhere in the 256-input domain. | EXPERIMENTALLY_SUPPORTED, with no such twin observed in this run | `e3_twin_audit.c` exhaustively enumerates the 1,280 candidates. Across 15 seeded splits, every non-singleton train-coincident group was also identical on the remaining 240 inputs; this result is limited to this operation family and input domain. See RESULTS.md. |
| C3 | The compact-state bit totals are exact deployed memory consumption. | CONTRADICTED as stated | They are idealized payload estimates. Headers, schema/version identifiers, runtime code, alignment, and other fixed costs are excluded. Range-offset metadata is counted for patched/table encodings. |
| S1 | `e1` starts from an add-one instruction sequence and mutates the immediate and operation field. | FACT about source after fix; runtime still platform-dependent | The initial immediate is now `0x01`, matching the demonstration's label. The executable-memory experiment requires compatible x86-64/Linux behavior and RWX `mmap`. |
| S2 | Search methods use equal candidate-evaluation budgets in `e2`. | FACT about source; verified in the run | Each method performs one initial evaluation and then `B-1` proposals. The same method/seed random stream is reset across budgets, pairing proposal-stream prefixes; train/test scoring is separate from search-budget evaluations. Annealing uses a budget-dependent cooling schedule. |

## Method and representation notes

- A routing run is an interval in the selected target-rank sequence with at least one common valid outgoing port. The current node's own target is omitted because the route terminates at the target; rank adjustment for that omitted item adds online bookkeeping not shown in the probe estimate.
- A run can be encoded by a start rank and a port identifier if run boundaries are sorted and the final boundary is implicit. The scripts use fixed-width payload arithmetic as an estimate, not serialization measurements.
- The lossy policy keeps longer runs first and assigns uncovered targets a locally frequent allowed port. This is a heuristic policy-construction rule; measured validity, successful delivery, and stretch must be read separately.
- The double-edge-swap operation preserves vertex degrees by construction. Every accepted swap is also checked for connectivity; invalid proposals are rolled back. Dose snapshots are progressive and the reported accepted count is explicit.
- The geometry tests include the Euclidean MST-subset-of-Gabriel property as a structural regression check for the generated samples.

## Reproduction protocol

1. Install `requirements.txt`.
2. Run `python3 -m unittest discover -s tests -v`.
3. Run `./run_all.sh` on Linux x86-64 with GCC, `objdump`, and permission for RWX `mmap`. The recorded run in RESULTS.md used source snapshot `854b6d71a31cf86b7ede3eb46e24ff45b0a7d389`.
4. Keep `results_log.txt` alongside the exact commit SHA and environment when reporting numeric results.
5. Do not promote a numerical trend to an established claim unless it survives repeated seeds and an analysis that accounts for the labeling heuristic, graph sampling, and multiple measured outcomes.

## Open work

- Expand graph replicates and report uncertainty intervals for topology and rewiring comparisons.
- Expand graph replicates and report uncertainty intervals for topology and rewiring comparisons.
- Search target labelings with independent optimization methods and report best-known upper bounds rather than treating local-search results as minima.
- For simulated annealing, budget length changes the cooling schedule; its paired random stream does not make the 300- and 3,000-evaluation trajectories nested. Report budget effects as empirical, with paired-seed uncertainty.
- Separate lookup probes, rank adjustment, stored metadata, and physical byte counts in future state/latency measurements.
- Add runtime C-demo smoke checks only in environments whose executable-memory policy permits them; compile-only CI is not runtime evidence.
