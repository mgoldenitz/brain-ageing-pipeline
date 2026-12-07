#!/usr/bin/env bash
# Runs the analysis steps in the order the real analysis used (see the list printed by
# scripts/14_unblind.py). Steps 01 to 08 and 14 to 17 need the IXI scans, FSL outputs or
# manual ratings, so they are not run here. README.md, section "How to reproduce", lists them.
#
# Usage, from the project folder, in Git Bash or WSL:
#   bash run_all.sh
# Set PYTHON or RSCRIPT if the commands are not on the PATH, for example:
#   PYTHON="$HOME/brainenv/bin/python" bash run_all.sh
#
# Note: steps 15 and 18 write data/brain_ageing.db and results/real/ again.

set -euo pipefail
cd "$(dirname "$0")"
PYTHON="${PYTHON:-python3}"
RSCRIPT="${RSCRIPT:-Rscript}"

run() {
  echo "== $*"
  "$@"
}

run "$PYTHON" scripts/09_build_dataset.py
run "$PYTHON" scripts/10_harmonise.py
run "$RSCRIPT" scripts/11_lifespan_gams.R
run "$PYTHON" scripts/12_brain_age.py
run "$PYTHON" scripts/12b_brainage_figure.py
run "$PYTHON" scripts/13_sample_size.py
run "$PYTHON" scripts/13b_sample_size_all_structures.py
run "$PYTHON" scripts/15_build_database.py
run "$PYTHON" scripts/16_posthoc_checks.py
run "$PYTHON" scripts/18_exploratory_ml.py
echo "Analysis steps finished."
