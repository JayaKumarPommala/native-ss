# Native Sūrya Siddhānta engine optimization — iteration OPT-01

An isolated copy of the existing V4 engine and its latest shared birth-trajectory solver, not a replacement astronomical theory. Work began 2026-12-25.

## Layout

- `baseline/`: exact source from the prior V4 repair and birth-trajectory archives; archived verification fixtures. Do not edit this reference.
- `optimized/`: optimized implementation; identical astronomical constants, phase origins, jyā table, epicycle models, Lagadha calendar, textual constraints and tolerances.
- `tests/`: numerical, inverse and common-trajectory regression harness; hard parity gate.
- `benchmarks/`: raw timings, profiler output, comparison JSON and validation log.
- `data/`: unchanged archived phase seeds for the existing full bounded research rerun.
- `ENGINE_OPTIMIZATION_REPORT.md`: measured findings, limitations, next work.

## Run

Use Python 3.12, NumPy, SciPy, PyArrow and a C++17 compiler. Linux/macOS/WSL supported by the existing DBM build script.

```sh
python -m pip install -r requirements.txt
bash run_checks.sh
```

The regression suite builds the DBM from source, runs both kernels, compares output hashes, and benchmarks both. A timing is not a correctness gate. Test and benchmark outputs are regenerated in `benchmarks/`. On machines without bash, run the commands individually.

Existing inverse API and JSON format:

```sh
cd optimized
python solver_v4.py --input input_1906.json --output inverse_result.json
```

Full original bounded epoch-free trajectory search (writes its own files in the selected variant directory; can take considerably longer):

```sh
bash run_full_trajectory.sh optimized
```

This runs the existing sampling procedure, not an exhaustive enumeration of the complete Mahāyuga. The full V3 seed-scan entry point in family_vector.py additionally expects its original external V3 Parquet/event directory; that archive is not included here.

## Rules

No epoch hints, no model calibration, no altered planetary constants, no modern ephemeris substitution. Preserve the baseline's coordinate conventions and unsupported-input behavior. Do not silently relax numerical or textual constraints for speed. Only promote after matching the original engine's numerical and interval outputs. Physical accuracy against externally measured sky positions is a separately tracked research question.
