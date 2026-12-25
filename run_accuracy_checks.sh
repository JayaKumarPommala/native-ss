#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
# Correctness only; no timing benchmarks and no overwrites of OPT-04 evidence.
out="${1:-$(mktemp -d)}"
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
PYTHONPATH=optimized python -m unittest discover -s tests -p 'test_recovered_*.py'
PYTHONPATH=optimized python -m unittest discover -s tests -p 'test_ss_accuracy.py'
PYTHONPATH=optimized python -m unittest discover -s tests -p 'test_ss_source_rules.py'
PYTHONPATH=optimized python -m unittest discover -s tests -p 'test_ss_accuracy03.py'
PYTHONPATH=optimized python -m unittest discover -s tests -p 'test_ss_accuracy04.py'
PYTHONPATH=optimized python -m unittest discover -s tests -p 'test_ss_accuracy05.py'
