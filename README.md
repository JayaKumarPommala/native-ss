# Native Sūrya Siddhānta engine optimization — iteration OPT-04

An isolated copy of the existing V4 engine and its latest shared birth-trajectory solver, not a replacement astronomical theory. Work began 2026-12-25. OPT-02 batches deterministic planetary witness charts and daylight roots. OPT-03 moves witness JSONL and gzip writing to workers and merges compact manifests without altering constraints or astronomical constants. OPT-04 adds recovered source profiles alongside the unchanged inverse and trajectory kernels.

## Current phase: precision and accuracy

[SS-ACCURACY-04: SS-only source profile](research/ss-accuracy/ACCURACY04_REPORT.md) is the active precision path. The master ledger keeps all 14 chapters, 500 Sanskrit verses, and 125 formula groups; 72 exact declared arithmetic groups and 53 partial. No chapter is fully certified. Use `SS_SOURCE_RULES_V4` for source-only operations; archival recovered profiles remain reproducible but are not used by the new path. Run `bash run_ss_only_checks.sh` for correctness without ICRE comparisons or benchmark evidence changes. See the [SS-only binding audit](research/ss-accuracy/SS_ONLY_BINDING_AUDIT_04.csv).

```json
{"mode":"source_accuracy","profile":"SS_SOURCE_RULES_V4","operation":"planet_state","arguments":{"elapsed_days":1811945,"body":"MERCURY","witness":"RANGANATHA_RECURRENCE","motion_radius":"TRIJYA"}}
```

Historical [Accuracy-03 source report](research/ss-accuracy/ACCURACY03_REPORT.md) is retained unchanged.

## Layout

- `baseline/`: exact source from the prior V4 repair and birth-trajectory archives; archived verification fixtures. Do not edit this reference.
- `optimized/`: optimized V4 implementation; identical astronomical constants, phase origins, jyā table, epicycle models, Lagadha calendar, textual constraints and tolerances. Explicit recovered source profiles under `ss_recovered/` retain separate conventions.
- `tests/`: numerical, inverse and common-trajectory regression harness; hard parity gate.
- `benchmarks/`: raw timings, profiler output, comparison JSON and validation log.
- `data/`: unchanged archived phase seeds for the existing full bounded research rerun.
- `ENGINE_OPTIMIZATION_REPORT.md`: archived OPT-01 results and provenance.
- `OPT02_ENGINE_OPTIMIZATION_REPORT.md`: archived OPT-02 end-to-end results, bottleneck profile, numerical validation and limitations.
- `benchmarks/opt02/`: raw OPT-02 timing, profiling and parity evidence.
- [OPT04_SS_SOURCE_INTEGRATION_REPORT.md](OPT04_SS_SOURCE_INTEGRATION_REPORT.md): recovered implementations, source provenance, exact validation and benchmarks.
- `benchmarks/opt04/`: all 49 archive comparisons, profile regression, source manifest, and full benchmark evidence.
- [OPT03_ENGINE_OPTIMIZATION_REPORT.md](OPT03_ENGINE_OPTIMIZATION_REPORT.md): historical benchmark results, output architecture and remaining bottlenecks.
- `benchmarks/opt03/`: raw full-engine trials, paired instrumentation, regression evidence.
- `site/`: static benchmark dashboard generator; GitHub Actions builds and deploys the HTML from this branch.

## Run

Use Python 3.12, NumPy, SciPy, PyArrow and a C++17 compiler. Linux/macOS/WSL supported by the existing DBM build script.

```sh
python -m pip install -r requirements.txt
bash run_checks.sh
```

The regression suite builds the DBM from source, runs both kernels, compares output hashes (including batched state and daylight-cell tests), and benchmarks both. A timing is not a correctness gate. Test and benchmark outputs are regenerated in `benchmarks/opt04/regression/`; OPT-01 through OPT-03 evidence remains archived. On machines without bash, run the commands individually.

Existing inverse API and JSON format:

```sh
cd optimized
python solver_v4.py --input input_1906.json --output inverse_result.json
```

Full original bounded epoch-free trajectory search (writes its own files in the selected variant directory; can take considerably longer):

```sh
bash run_full_trajectory.sh optimized
```

The full-engine benchmark stages all three versions in temporary directories, runs
the original six-worker bounded trajectory search from a fresh process, compares
the complete JSON and decompressed JSONL hashes, and reports rotating-order medians.
Run from a Git checkout containing the pinned OPT-03 commit:

```sh
python benchmarks/opt04_benchmark.py --repeat 3 --output /tmp/opt04-full-engine.json
python benchmarks/opt04/recovered_benchmark.py
# Historical comparison of baseline, OPT-02 and OPT-03
python benchmarks/opt03_benchmark.py --repeat 3 --output /tmp/opt03-full-engine.json
# Archived comparison: baseline vs pinned OPT-01 and OPT-02
python benchmarks/full_engine.py --repeat 3 --output /tmp/opt02-full-engine.json
```

For a focused worker profile:

```sh
python benchmarks/profile_trajectory.py --output benchmarks/opt02/trajectory_profile_opt02.txt
```

This runs the existing sampling procedure, not an exhaustive enumeration of the complete Mahāyuga. The full V3 seed-scan entry point in family_vector.py additionally expects its original external V3 Parquet/event directory; that archive is not included here.

## Recovered SS source requests (OPT-04)

The existing V4 inverse API is unchanged. Use `mode: "source_procedure"` with an explicit
`profile`, `operation` and `arguments` object to access the archived ICRE chapter-closure
or UNVE R94 source procedures directly in-process. No implicit epoch or sine-table
conversion is done. For example:

```json
{"mode":"source_procedure","profile":"UNVE_CORE_R94","operation":"state","arguments":{"julian_day":[2451545.0],"bodies":["Mars"],"with_velocity":true}}
```

Save this as a request JSON and pass it to the same `solver_v4.py --input ... --output ...`
CLI. See the [integration report](OPT04_SS_SOURCE_INTEGRATION_REPORT.md) for the complete
source audit, profiles, limitations, and registry. The source procedures are arithmetic
models, not modern ephemerides or substitute V4 constraints.

## Diagnostic stage loggers

Diagnostics are disabled by default. The optimized trajectory engine records
exclusive stage wall/CPU times for the parent and every worker task, plus
inclusive DBM timings, result-pickle bytes and times, pipe call durations, and
per-process peak RSS. The original numerical outputs are not altered.

```sh
# Use a fresh, empty directory; choose an absolute path for this wrapper.
bash run_full_trajectory.sh optimized --telemetry-dir "$(pwd)/trace-run"

# Aggregate the separate process event files.
python benchmarks/telemetry_run.py --aggregate-only trace-run --output trace-summary.json

# Compare normal execution and instrumentation overhead, with exact parity.
python benchmarks/telemetry_run.py --repeat 3 --output telemetry-benchmark

# Inverse or fixed-time forward request telemetry.
cd optimized
python solver_v4.py --input input_1906.json --output inverse_result.json --telemetry-dir ../trace-inverse
```

For direct legacy-versus-sharded telemetry and parity:

```sh
python benchmarks/opt03_telemetry.py --repeat 2 --output /tmp/opt03-telemetry
# Explicit single gzip member; useful for legacy consumers
bash run_full_trajectory.sh optimized --output-mode legacy
# Build the static evidence dashboard from committed results
python site/build.py --output /tmp/native-ss-site
```

The default sharded path uses standard concatenated gzip members. The decompressed JSONL and final result JSON remain byte-identical; compressed container bytes may differ. Temporary files are cleaned on exit.

See [Telemetry and Bottleneck Report](TELEMETRY_BOTTLENECK_REPORT.md) and
[measured raw logs](benchmarks/telemetry/) for the current diagnostic results.
IPC pipe timings include blocking and waiting. Worker cumulative time is not
serial wall time; overlapping method timers are not additive. Peak RSS is
per process and must not be added as an aggregate peak.

## Rules

No epoch hints, no model calibration, no altered planetary constants, no modern ephemeris substitution. Preserve the baseline's coordinate conventions and unsupported-input behavior. Do not silently relax numerical or textual constraints for speed. Only promote after matching the original engine's numerical and interval outputs. Physical accuracy against externally measured sky positions is a separately tracked research question.
