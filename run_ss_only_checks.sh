#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
out="${1:-$(mktemp -d)}"
mkdir -p "$out"
# Preserve baseline/ and all recorded benchmark evidence. Run only SS-native
# baseline parity and SS source-only tests; no ICRE differential diagnostics.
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
PYTHONPATH=optimized python -m unittest discover -s tests -p 'test_recovered_*.py' -v
PYTHONPATH=optimized python -m unittest discover -s tests -p 'test_ss_accuracy04.py' -v
