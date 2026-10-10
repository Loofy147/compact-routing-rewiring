# Reproduced Results Snapshot

**Execution date:** 2026-10-10  
**Source snapshot:** [`854b6d71a31cf86b7ede3eb46e24ff45b0a7d389`](https://github.com/Loofy147/compact-routing-rewiring/commit/854b6d71a31cf86b7ede3eb46e24ff45b0a7d389)  
**Environment:** Linux x86-64; GCC 14.2.0; Python 3.13.5; NumPy 2.3.5  
**Command:** `./run_all.sh`  
**Outcome:** exit code 0; all four C experiments built and ran, the representation-layer demo ran, and both Python experiment programs completed.  
**Full output SHA-256:** `6566b2e9e14134378ed7aa11f3d8dd8e109cba9b0b6b623efe89985501b58c78`  
The full `results_log.txt` is generated locally and intentionally not committed; retain it alongside this summary when auditing exact output.

## Graph state: selected-labeling run counts

The numbers below are mean runs per node across the program's 2–3 graph replicates for each size. Run counts are exact policies for the selected labels, but the search evaluates a limited candidate family; these are not global lower bounds or certified minima.

| n | Tree3 | MST | Cubic | Prism | Gabriel |
|---:|---:|---:|---:|---:|---:|
| 256 | 2.59 | 2.72 | 51.85 | 3.97 | 11.97 |
| 512 | 2.60 | 2.75 | 102.17 | 3.98 | 16.48 |

At n=256, estimated run-payload/full-table ratios were 0.051 (Tree3), 0.053 (MST), 1.017 (Cubic), 0.078 (Prism), and 0.172 (Gabriel). At n=512 the ratios were 0.028, 0.030, 1.100, 0.043, and 0.129 respectively. These payload estimates exclude run-count metadata, the global labeling map, and runtime bookkeeping; they are not measured process memory.

## Lossy routing frontier

This part uses one graph sample per topology and 1,500 source-target pairs shared across the topologies. Route success is a sample estimate, not a universal guarantee.

| Run budget r | Tree3 success | MST success | Cubic success | Prism success | Gabriel success |
|---:|---:|---:|---:|---:|---:|
| 1 | 3.1% | 15.9% | 2.7% | 35.4% | 3.1% |
| 3 | 100.0% | 99.1% | 7.7% | 100.0% | 4.5% |
| 12 | 100.0% | 100.0% | 42.1% | 100.0% | 60.7% |
| 24 | 100.0% | 100.0% | 78.8% | 100.0% | 99.8% |
| 48 | 100.0% | 100.0% | 98.1% | 100.0% | 100.0% |
| 64 | 100.0% | 100.0% | 99.9% | 100.0% | 100.0% |

The measured frontier differs substantially by graph structure at the same run budget. This supports further controlled study; it does not establish a universal law.

## Paired rewiring dose-response

Three replicates were used. All requested swaps were accepted in each replicate. Values below are means across replicates; `swaps/|E|` is swap count divided by the initial edge count, not the fraction of distinct edges changed.

| Accepted swaps | Swaps / |E| | Runs/node | Diameter | Mean shortest-path distance |
|---:|---:|---:|---:|---:|
| 0 | 0.000 | 3.97 | 65.0 | 32.63 |
| 8 | 0.021 | 8.78 | 34.7 | 14.84 |
| 32 | 0.083 | 26.12 | 16.3 | 8.10 |
| 64 | 0.167 | 39.63 | 13.0 | 6.83 |
| 128 | 0.333 | 49.05 | 11.0 | 6.26 |
| 256 | 0.667 | 51.18 | 10.3 | 6.11 |
| 768 | 2.000 | 51.87 | 10.7 | 6.12 |

The 768-swap mean is close to the separate random-cubic reference in this run, while run counts rise strongly from the prism baseline. There are only three paired graph replicates, so this is an exploratory dose-response, not a universal causal result. The algebraic second-largest adjacency eigenvalue and distance statistics are reported in the full log.

For the separate n=128 local-label search, Tree3 changed from 2.57 to 2.57 runs/node (0.0% reduction); the one sampled Cubic graph changed from 28.17 to 28.05 (0.4%). One instance per family is insufficient to generalize the effect of local search.

## Finite-domain operation search

The target was `x XOR 15`, with 16 training inputs and 64 disjoint held-out inputs per seed. The candidate class was five operations with signed 8-bit immediates (1,280 candidates). Forty seeds were paired across budgets.

| Method | Budget | Train-perfect | Mean train error | Mean held-out error |
|---|---:|---:|---:|---:|
| Hill climbing | 300 | 11/40 | 214.65 | 986.73 |
| Hill climbing | 3,000 | 11/40 | 214.65 | 986.73 |
| Simulated annealing | 300 | 22/40 | 75.00 | 374.00 |
| Simulated annealing | 3,000 | 38/40 | 5.75 | 35.35 |
| Random search | 300 | 9/40 | 38.42 | 160.82 |
| Random search | 3,000 | 34/40 | 2.40 | 9.60 |

The longer-budget hill-climb result did not improve on this sample; that is an observed outcome, not a claim that extra hill-climbing evaluations cannot help. Annealing's cooling schedule depends on the total budget, so its two trajectories are paired by seed/random stream but are not nested trajectories. Wilson 95% intervals for train-perfect counts are present in the full log.

## Exhaustive twin audit

Across 15 train splits, the program found 255 non-singleton train-coincident groups per split (3,825 across splits) and no group that diverged on the held-out 64 points or elsewhere in the remaining 240 points. This is only about the declared operation family over inputs 0–255. In full-domain identity grouping, the 1,280 candidates formed 767 singleton groups, 254 groups of size two, and one group of size five. The `XOR,15` target was unique in this candidate space.

## Compact-state bit model

- `x XOR 15`: an 11-bit base operation exactly represented the target versus a 2,048-bit full table (idealized 99.5% payload reduction).
- `(x XOR 15) + 5`: the best one-operation base differed on 192/256 inputs; the adaptive exact mask-hybrid used an estimated 1,806 bits versus 2,051 bits for the range-offset full table (11.9% lower).
- Fixed random permutation: the best one-operation base differed on 252/256 inputs; the full table (2,048 bits) beat the estimated patch encodings.

These are idealized payload estimates, excluding fixed schema, version, and decoder costs. The output-range offset metadata is counted.

## Interpretation boundary

The run confirms that the code executes and produces the measurements above in the recorded environment. It does **not** establish global optimal labeling, a universal relationship between graph structure and minimum routing state, or universal generalization beyond the finite candidate/input domains. Additional independent seeds, uncertainty analysis, and independent labeling optimizers remain necessary.
