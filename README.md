# Compact Routing and Rewiring Experiments

Research code exploring how graph structure affects compact target-indexed routing policies, and how search methods behave when recovering a hidden operation from examples.

## Contents

- `routing_frontier.py` — compares next-hop policy state across tree, cubic, prism, MST, and Gabriel graph topologies; evaluates lossy policies under run budgets.
- `rewiring_dose.py` — studies degree-preserving edge rewiring and labeling-search quality.
- `e0_layers.sh` — demonstrates an operation across source, bytecode, assembly, and machine-code layers.
- `e1_selfmod.c` — demonstrates modifying a small x86-64 function in executable memory.
- `e2_bclean.c` — compares hill-climbing, annealing, and random search with independent per-cell seeds.
- `e3_twin_audit.c` — audits train-set-indistinguishable candidates and full-domain function identities.
- `e4_compact_state.c` — compares compact base-plus-patch representations with full lookup tables.
- `common.h` — shared C harness for the machine-code experiments.
- `run_all.sh` — builds/runs the C experiments and Python analyses, recording output in `results_log.txt`.

## Requirements

- Linux on x86-64 for the executable-memory C experiments.
- GCC and `objdump` (usually provided by `binutils`).
- Python 3.9+ and NumPy.
- An environment that permits writable-and-executable `mmap` pages for `e1`–`e4`; hardened systems may prohibit this.

Install the Python dependency with:

```sh
python3 -m pip install -r requirements.txt
```

## Run

Run the complete suite from the repository directory:

```sh
./run_all.sh
```

Or run an individual Python experiment:

```sh
python3 routing_frontier.py
python3 rewiring_dose.py
```

The complete suite includes CPU-intensive graph experiments, particularly the rewiring dose-response run. Results depend on the platform and toolchain. `run_all.sh` writes a local `results_log.txt`; that generated log is intentionally not tracked.

## Notes

These are exploratory experiments, not a production routing library or a security boundary. The generated machine-code demos intentionally allocate executable memory and are platform-specific. The archive did not include the `FINDINGS.md` file referenced in the original `run_all.sh` comment; no findings document is assumed by this repository README.
