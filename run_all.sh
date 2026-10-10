#!/bin/sh
# Reproduce every number in FINDINGS.md.  Needs: x86-64 Linux, gcc, python3+numpy, executable mmap allowed.
cd "$(dirname "$0")"
LOG=results_log.txt; : > $LOG
say(){ printf '\n##### %s\n' "$1" | tee -a $LOG; }
{ echo "env: $(uname -sm) | $(gcc --version | head -1) | $(python3 --version) | numpy $(python3 -c 'import numpy;print(numpy.__version__)')"; } | tee -a $LOG
for e in e1_selfmod e2_bclean e3_twin_audit e4_compact_state; do
  say "$e"; gcc -O2 -z execstack -o $e $e.c -lm && ./$e | tee -a $LOG
done
say "e0_layers"; ./e0_layers.sh 2>&1 | tee -a $LOG
say "e5a routing_frontier.py (exact state vs n; lossy frontier)"; python3 routing_frontier.py 2>&1 | tee -a $LOG
say "e5b rewiring_dose.py (one-factor structure test; labeling-search stress)"; python3 rewiring_dose.py 2>&1 | tee -a $LOG
