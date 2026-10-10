#!/usr/bin/env bash
# Run the complete experiment suite, fail on any build/runtime error, and log output.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")"

LOG="$PWD/results_log.txt"
BUILD_DIR="$(mktemp -d)"
trap 'rm -rf "$BUILD_DIR"' EXIT
: > "$LOG"

printf 'env: %s | gcc %s | %s | numpy %s\n' \
  "$(uname -sm)" \
  "$(gcc -dumpfullversion -dumpversion)" \
  "$(python3 --version 2>&1)" \
  "$(python3 -c 'import numpy; print(numpy.__version__)')" | tee -a "$LOG"

run_logged() {
  local label="$1"
  shift
  printf '\n##### %s\n' "$label" | tee -a "$LOG"
  "$@" 2>&1 | tee -a "$LOG"
}

# These demonstrations intentionally use writable+executable mmap pages.
# We do not request an executable stack; the code pages themselves are RWX.
for experiment in e1_selfmod e2_bclean e3_twin_audit e4_compact_state; do
  run_logged "build $experiment" gcc -O2 -Wall -Wextra -o "$BUILD_DIR/$experiment" "$experiment.c" -lm
  run_logged "$experiment" "$BUILD_DIR/$experiment"
done

run_logged "e0_layers" ./e0_layers.sh
run_logged "routing_frontier.py (run payload vs table; lossy frontier)" python3 routing_frontier.py
run_logged "rewiring_dose.py (paired rewiring; local-label improvement)" python3 rewiring_dose.py

printf '\nComplete. Reproduction log: %s\n' "$LOG" | tee -a "$LOG"
