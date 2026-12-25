#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
# Keep earlier OPT-01 and OPT-02 measurements intact by default.
out="${1:-benchmarks/opt04/regression}"
mkdir -p "$out"
sh baseline/build_dbm.sh
sh optimized/build_dbm.sh
python tests/regression.py baseline --output "$out/reference.json"
python tests/regression.py optimized --output "$out/optimized.json"
python tests/trajectory_regression.py baseline --output "$out/trajectory_baseline.json"
python tests/trajectory_regression.py optimized --output "$out/trajectory_optimized.json"
python tests/batched_regression.py baseline --output "$out/batched_baseline.json"
python tests/batched_regression.py optimized --output "$out/batched_optimized.json"
python tests/compare.py --benchmark-dir "$out"
python tests/telemetry_smoke.py
python tests/witness_output_smoke.py
PYTHONPATH=optimized python -m unittest discover -s tests -p "test_recovered_*.py"
python tests/recovered_profile_regression.py
python benchmarks/benchmark.py baseline --output "$out/timing_baseline.json"
python benchmarks/benchmark.py optimized --output "$out/timing_optimized.json"
python benchmarks/inverse_cli.py --output "$out/inverse_cli.json"
