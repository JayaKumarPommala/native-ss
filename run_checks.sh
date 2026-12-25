#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
sh baseline/build_dbm.sh
sh optimized/build_dbm.sh
python tests/regression.py baseline --output benchmarks/reference.json
python tests/regression.py optimized --output benchmarks/optimized.json
python tests/trajectory_regression.py baseline --output benchmarks/trajectory_baseline.json
python tests/trajectory_regression.py optimized --output benchmarks/trajectory_optimized.json
python tests/compare.py
python benchmarks/benchmark.py baseline --output benchmarks/timing_baseline.json
python benchmarks/benchmark.py optimized --output benchmarks/timing_optimized.json
