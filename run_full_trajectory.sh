#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
variant="${1:-optimized}"
case "$variant" in baseline|optimized) ;; *) echo "Use baseline or optimized"; exit 1;; esac
sh "$variant/build_dbm.sh"
cp data/angular_seeds_table.npy "$variant/angular_seeds_table.npy"
cd "$variant"
python constraint_rerun.py
