# OPT-03 — Native SS engine: remove bulk witness serialization and IPC

2026-12-25 · Same dedicated feature branch. No model calibration, constants, tolerances, chronology or archived seed changes.

## Measured end-to-end result

| Run | Frozen baseline (s) | Pinned OPT-02 (s) | OPT-03 (s) |
|---|---:|---:|---:|
| 1 | 31.091 | 8.334 | 6.470 |
| 2 | 30.073 | 8.900 | 6.139 |
| 3 | 29.629 | 8.255 | 6.342 |
| Median | 30.073 | 8.334 | 6.342 |

**4.74× speedup vs baseline, 78.91% lower elapsed time; 1.31× vs OPT-02, 23.90% lower elapsed time.**
Six workers, rotating order, each fresh interpreter. Full bounded workload includes imports, independent and archive seed screening, interval solver, witness validation, IPC, gzip output and final result JSON; compiler and input staging excluded. Environment: Linux-6.18.64-x86_64-with-glibc2.41, Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0, 9 logical CPUs. Timings are specific to this measured host, not universal guarantees.

## Root cause and implementation

The previous parent received every witness as a nested Python dictionary/list structure using ProcessPoolExecutor pickle, deserialized it, encoded each record as compact JSON, compressed it, and updated group counts, extrema, and representatives. OPT-03 preserves all original solver paths up to the validated witness, but sends the record to a worker-local sink. Each task opens a gzip member only if it produces witnesses. This worker does its own JSONL encoding and gzip writes and maintains group representatives and exact extrema. The parent receives only counters, count, group representatives/extrema and file sizes. It reads ordered manifests, copies complete compressed members without decompression or re-encoding, and removes consumed temporary shards. Strict first-witness tie selection, group insertion order, numpy min/max semantics and task/witness order are preserved. Temporary directory on the destination filesystem and final witness os.replace avoid exposing partial output. Summary written as before; the witness and summary files are not published as a single atomic transaction.

The default output is concatenated standard gzip members. Compressed bytes and size differ from the old single member (this is intentional). Consumers must support concatenated gzip; use `--output-mode legacy` for a single member. Decompressed JSONL and final result JSON are byte-identical. Disk staging remains; workers still build each individual witness record, JSON and gzip remain necessary, and compact result pickle/IPC remains. This removes bulk result IPC and serial parent encoding, not all serialization in the process.

## Paired logger evidence

Two rotated diagnostic runs per mode, logging enabled in both. Legacy median 8.476s; sharded 6.879s. Normal benchmark above is separate, no instrumentation. All six workers and all 335 tasks are included. Result pickle size is measured exactly at the sender and verified at the receiver (not total pipe traffic).

| IPC metric | Legacy | Sharded |
|---|---:|---:|
| Result chunks | 112 | 112 |
| Result payload bytes | 67,951,165 | 495,088 |
| Max result chunk bytes | 4,456,646 | 30,064 |
| Worker result pickle cumulative s | 0.724 | 0.015 |
| Parent result unpickle cumulative s | 1.309 | 0.051 |

**99.27% fewer result payload bytes (137.3× smaller).**

Exclusive parent wall time (seconds, median of two instrumented runs):

| Stage | Legacy | Sharded |
|---|---:|---:|
| JSON encoding | 3.709 | 0.000 |
| Gzip writes | 1.764 | 0.000 |
| Ordered result waiting | 1.623 | 5.711 |
| Group aggregation/merge | 0.326 | 0.003 |
| Compressed shard copy | 0.000 | 0.024 |
| Summary JSON encode | 0.054 | 0.058 |

The parent now waits for ordered task completion rather than serializing results. Waiting includes worker computation and order dependency; it must not be interpreted as pure IPC time. Further improvement needs worker/task scheduling analysis, not more parent JSON optimizations.

### Remaining hot stages (sharded worker cumulative wall seconds)

| Stage | Median |
|---|---:|
| final_interval_enumeration | 9.221 |
| B_middle_day_state | 4.565 |
| A_daylight_month_cells | 4.445 |
| worker_witness_json_encode | 4.225 |
| witness_forward_validation | 3.584 |
| preliminary_interval_enumeration | 1.587 |
| witness_record_build | 1.385 |
| K_month_screen | 0.937 |
| worker_gzip_write | 0.801 |
| witness_native_chart | 0.777 |
| worker_group_aggregation | 0.500 |
| H_noon_planet_screen | 0.349 |
| Y_noon_lunar_screen | 0.072 |
| B_weekday_lunar_screen | 0.064 |
| witness_batch_prepare | 0.051 |
| worker_gzip_finalize | 0.015 |
| initialization | 0.014 |

Worker stage sums overlap across processes. The largest remaining work is final interval enumeration; B middle-day state and A daylight/month cells also remain significant. The next step should profile interval enumeration and native DBM preparation/root calls while preserving witness parity. Worker encoding remains a required output cost, now parallelized.

## Exactness and reproducibility

- Frozen baseline tree: `e22aa23b910a6e72c6b6ebe70f673619aebc8807`.
- Frozen input data tree: `29b04d2b7715f3b015c598d2f387d9ecdaae6e53`.
- 2,000,000 independent draw attempts, 335 tasks, 40,588 witnesses, 240 groups; 296,503 solver closures and 40,588 witness closures. All paired logger trial aggregates confirm exact sender/receiver result payloads and closure counts.
- Result JSON SHA-256: `981ff31d4a6082cb680f1173b06572a69510293623aa13e15ff0b3858291ace3`.
- Decompressed witness JSONL SHA-256: `919d34452e29075ef9c574f0c2097537fc49aaa39a1fdddddd9307103afde81a`.
- Nine ordinary runs and four instrumented runs match archived OPT-02 hashes.
- Regression suite includes 22 inverse cases, all forward numerical comparisons, trajectory probes, group-order/tie tests and exact single- vs multi-member output. See `benchmarks/opt03/regression/validation.log`.
- Bounded sample, not exhaustive Mahāyuga scan. The external V3 Parquet/event archive is not part of this repo and its separate seed-scan entry point is not benchmarked.

```sh
bash run_checks.sh /tmp/ss-regression
python benchmarks/opt03_benchmark.py --repeat 3 --output /tmp/ss-full.json
python benchmarks/opt03_telemetry.py --repeat 2 --output /tmp/ss-telemetry
python site/build.py --output /tmp/ss-dashboard
```

The static dashboard is built from committed evidence; the Actions workflow uploads and deploys it without rerunning expensive benchmarks on every push.
