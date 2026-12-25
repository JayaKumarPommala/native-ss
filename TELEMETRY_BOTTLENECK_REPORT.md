# Native SS engine — instrumented bottleneck investigation

**Date:** 2026-12-25

**Reference:** OPT-02, commit fe850c2b2aff3e040c2927b651f1e80f4232ab8c.

This pass implements diagnostic loggers, not an optimization of the mathematical
kernels. Baseline, seed data, planetary constants, Lagadha rates, root
tolerances, DBM algorithm and output semantics are preserved. The current
normal path keeps diagnostic instrumentation disabled.

## 1. Logger design

The optimized engine accepts an optional --telemetry-dir argument, which must
point to a fresh empty directory. Each process appends its own machine-readable
JSONL events. No stage timing fields are injected into astronomical results.

- **Parent:** seed generation, weekday/filter/archive work, geometry, task
  submission, ordered-result wait, JSON encoding, gzip text-write, grouping,
  pool shutdown and final summary output.
- **Workers:** every task/seed with source, stage timings, witnesses, constraint
  counters, CPU time, elapsed time, and process peak RSS. Early-rejected tasks
  are included.
- **DBM:** constructor, copy, closure, native ctypes call and witness timing,
  accurate counts and closure statuses. Method times are inclusive and nested.
- **Multiprocessing:** actual pickle encode/decode timing and serialized byte
  size, plus POSIX pipe send/receive timings. Pipe calls may block; the logged
  elapsed time is not a pure wire/transport duration.
- **Forward/inverse CLI:** request reading/decoding, conversion, lunar grid,
  brackets/bisection, planetary gate, interval refinement, fixed-time forward
  chart and final response encoding/writing.

Monotonic stage buckets partition each task/parent's elapsed time exactly.
The worker task time is measured before writing its event. The parent's process
CPU clock includes its queue/management threads. The parent instrumentation
restores its multiprocessing functions after the pool closes. The code does not
patch the DBM, native code or multiprocessing in the default normal path.

## 2. Paired full-engine benchmark

Three paired trials, alternating order; six workers in both modes. Each trial
is a fresh Python process and includes the complete bounded trajectory search,
IPC and output files. Compilation/data staging are excluded equally.

| Mode | Round 1 (s) | Round 2 (s) | Round 3 (s) | Median (s) |
|---|---:|---:|---:|---:|
| Normal | 8.528 | 8.578 | 8.688 | 8.578 |
| Telemetry | 9.496 | 9.689 | 9.669 | 9.669 |

Diagnostic overhead in these trials: **12.7%**.
The normal median of 8.578 s is essentially the same
scale as the original OPT-02 median of 8.530 s. Diagnostic mode is for
investigation and should remain off for throughput benchmarks.

All six runs have the exact OPT-02 summary and complete decompressed witness
stream SHA-256 hashes, including 335 tasks, 40,588 witnesses, and 240 groups.

- Results SHA-256: 981ff31d4a6082cb680f1173b06572a69510293623aa13e15ff0b3858291ace3
- Witness JSONL SHA-256: 919d34452e29075ef9c574f0c2097537fc49aaa39a1fdddddd9307103afde81a

### Parent critical path — mutually exclusive elapsed buckets

The median instrumented parent timeline (excluding process startup/import
before its clock begins) is 8.987 s.
The independent stage medians below need not sum exactly to that median.

| Stage | Median elapsed (s) | Approx. share of median parent timeline |
|---|---:|---:|
| witness_json_encode | 4.0882 | 45.49% |
| gzip_text_write | 1.9533 | 21.73% |
| ordered_result_wait | 1.9491 | 21.69% |
| group_aggregation | 0.3634 | 4.04% |
| independent_geometry_screen | 0.1214 | 1.35% |
| archive_geometry_screen | 0.1205 | 1.34% |
| seed_generation | 0.0623 | 0.69% |
| summary_json_encode | 0.0568 | 0.63% |
| archive_load_filter_shuffle | 0.0533 | 0.59% |
| pool_startup_submit | 0.0492 | 0.55% |
| weekday_filter | 0.0256 | 0.28% |
| task_construction | 0.0173 | 0.19% |
| pool_shutdown | 0.0090 | 0.10% |
| progress_logging | 0.0036 | 0.04% |
| parent_result_accounting | 0.0027 | 0.03% |
| gzip_open | 0.0023 | 0.03% |
| summary_file_write | 0.0007 | 0.01% |
| gzip_finalize | 0.0002 | 0.00% |
| summary_build | 0.0002 | 0.00% |

**Primary finding:** JSON encoding plus compressed text writing account for
about 67.7% of the parent timeline (combined stage median
6.084 s). These operations run serially in the parent for all
40,588 witnesses. The gzip bucket includes UTF-8/text buffering, compression,
and underlying file writes; their individual shares are not isolated here.
The parent result wait includes scheduling, ordered delivery and IPC readiness,
so it is not labeled as pure IPC latency.

## 3. Worker bottlenecks

Median aggregate worker task elapsed time: 31.854 s;
aggregate task CPU time: 31.284 s.
These are sums over parallel workers, **not** serial end-to-end runtime.

| Worker stage | Median cumulative worker-seconds | Approx. share |
|---|---:|---:|
| final_interval_enumeration | 10.3791 | 32.58% |
| A_daylight_month_cells | 5.5641 | 17.47% |
| B_middle_day_state | 5.3836 | 16.90% |
| witness_forward_validation | 3.9035 | 12.25% |
| witness_record_build | 2.1593 | 6.78% |
| preliminary_interval_enumeration | 1.8951 | 5.95% |
| K_month_screen | 1.0781 | 3.38% |
| witness_native_chart | 0.8357 | 2.62% |
| H_noon_planet_screen | 0.4113 | 1.29% |
| Y_noon_lunar_screen | 0.0872 | 0.27% |
| B_weekday_lunar_screen | 0.0702 | 0.22% |
| witness_batch_prepare | 0.0638 | 0.20% |
| initialization | 0.0120 | 0.04% |

Final interval enumeration remains the dominant worker stage. Daylight/month
and middle-day state screening are the next worker targets. Native batched
witness chart calculation is now a small share of worker work, validating
the previous optimization direction.

### DBM inclusive timings

| Method/detail | Exact total calls | Median cumulative worker-seconds |
|---|---:|---:|
| dbm.close | 337,091 | 2.8373 |
| dbm.witness | 40,588 | 2.4507 |
| nominal.enumeration | 38,018 | 2.0944 |
| dbm.copy | 286,905 | 1.7370 |
| dbm.__init__ | 337,091 | 1.6171 |
| dbm.native_close | 337,091 | 1.0993 |

The original counter reports 296,503 solver closure calls. Witness construction
performs an additional 40,588 calls, so the logger observes 337,091 actual
native closures: 229,061 negative cycles and 108,030 successes. No strict-cycle
replacements or rejected inputs were skipped. The native-call timer includes
ctypes dispatch; DBM method times nest, so do not add its rows to claim total time
or subtract them as precise pure C++ vs Python timings.

## 4. IPC and output-size measurements

| Result exchange | Calls | Bytes | Median cumulative elapsed (s) |
|---|---:|---:|---:|
| Worker result pickle encoding | 112 | 67,951,165 | 0.8697 |
| Parent result pickle decoding | 112 | 67,951,165 | 1.4398 |
| Worker pipe send (including backpressure) | 118 | 67,951,195 | 1.1723 |
| Parent pipe receive (including waiting) | 225 | 67,951,165 | 0.5378 |

The 112 result chunks carry 67,951,165 bytes (67.95 MB),
largest chunk 4,456,646 bytes. Sender/receiver pickle byte and chunk
counts match exactly. The gzip witness artifact is 13,345,850
bytes and summary output is 1,591,809 bytes. Control messages
explain the differing pipe call counts. Parent pickle decoding runs on a
background management thread, overlaps other activity, and **cannot be added**
to the parent exclusive timeline.

Peak process RSS observed: parent up to 339.5 MiB,
individual worker up to 103.9 MiB.
These are individual lifetime peaks; they are not simultaneous aggregate RSS or
unique physical memory. The logs retain each worker's complete task list and
top ten slow tasks for further load-balancing analysis.

## 5. Inverse solver diagnostics

Single logged run each of the complete 1,527-year negative and positive
fixtures, measured inside the CLI after imports. Both response files match
the existing OPT-02 SHA-256 exactly. No algorithmic change is made.

| Stage | Rejection (ms) | Positive (ms) |
|---|---:|---:|
| inverse_moon_brackets | 25.089 | 17.519 |
| inverse_lunar_bisection | 94.726 | 73.801 |
| inverse_planetary_gate | 75.537 | 20.456 |
| inverse_interval_refinement | 0.023 | 6.746 |
| inverse_result_build | 1.581 | 0.979 |

Lunar bisection and the planetary gate remain the main inverse costs. The
fixed-time forward chart also supports the logger; its exact nine-graha output
was independently checked with telemetry on and off.

## 6. Ordered improvement ledger

| Priority | Next performance experiment | Required gate |
|---|---|---|
| 1 | Move deterministic JSON encoding off the parent critical path; compare batch/stream designs and compact worker result transport | Preserve ordered JSONL and complete result bytes, quantify IPC and aggregate memory |
| 2 | Reduce repeated Python witness dictionary/list construction and parent group operations | Exact witness and group output parity |
| 3 | Profile final DBM interval enumeration and Python allocation/bridge overhead; only then consider batched closure | Strict/open-cycle semantics and exact outputs |
| 4 | Profile middle-day, month and daylight stages further | Identical roots, bounds and counters |
| 5 | Optimize lunar-root bisection and planetary gate independently for inverse requests | Exact inverse interval/output parity |

No new optimization is promoted in this diagnostics-only pass. In particular,
we do not assume a different JSON encoder is equivalent; text formatting and
floating-point round-trip behavior must be verified. Reducing worker time alone
may have little wall-time benefit while serial encoding dominates.

## 7. Verification and scope

- The complete frozen baseline and data Git trees are unchanged.
- Six paired trials match the existing OPT-02 full result and witness hashes.
- Fresh post-cleanup smoke trial, inverse positive/rejection fixtures, and
  fixed-time forward chart pass exact comparison.
- Original regression suite: 1,572,064 numerical values, 22 inverse cases,
  167,680 batched chart values, 160 daylight days, and 32 cell probes pass.
- Logger lifecycle, pickle round trip/restoration, empty-directory guard and
  stage sum conservation are tested.

Raw logs of the first diagnostic run, the inverse logs, all paired timings
and aggregated analyses are in benchmarks/telemetry. Reproduce using
benchmarks/telemetry_run.py. Separate process logs are preserved; further
diagnostic runs can be generated with a new directory.

Limitations: this is the complete shipped bounded trajectory workload, not an
exhaustive Mahāyuga enumeration. The telemetry is diagnostic, not zero overhead,
and the recorded instrumentation changes scheduling/timing. The detailed parent
and worker measurements overlap in real time. POSIX pipe hooks use CPython
multiprocessing internals and are diagnostic-only; other platforms may provide
only pickle measurements. No aggregate simultaneous physical-memory peak or
external V3 archive scan is claimed. No astronomical accuracy or historical date
conclusion follows from this performance profiling.
