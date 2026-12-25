#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
variant="${1:-optimized}"
if [ "$#" -gt 0 ]; then shift; fi
case "$variant" in baseline|optimized) ;; *) echo "Use baseline or optimized"; exit 1;; esac
if [ "$variant" = baseline ] && [ "$#" -ne 0 ]; then
  echo "The frozen baseline does not support telemetry arguments" >&2
  exit 1
fi
sh "$variant/build_dbm.sh"
cp data/angular_seeds_table.npy "$variant/angular_seeds_table.npy"
cd "$variant"
python constraint_rerun.py "$@"
