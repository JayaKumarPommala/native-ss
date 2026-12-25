# Native SS engine optimization — OPT-02

**Date:** 2026-12-25

**Source of comparison:** frozen V4 baseline and OPT-01 commit 70be435a8c6a3d2dae7c80c7237fefe6e49dd400.

No astronomical constant, mean-motion rate, ayana sign, epoch origin, jyā table,
Lagadha interval, DBM tolerance, textual constraint or witness selection rule was
altered. The original baseline and source data trees remain byte-identical to
OPT-01. This report concerns computational performance and equivalence, not
historical or physical correctness of the underlying model.

## 1. Measured bottlenecks and changes

The existing regression task (seed [391,-1,42692305]) yielded 2,219 witnesses.
A separate cProfile run on OPT-01 identified repeated planetary chart construction
(including Venus) as the dominant worker cost. The same complete five-person
time vector occurs in multiple feasible DBM cells; Lagadha origin and interval
bounds may differ, so the witnesses themselves must never be deduplicated.

| Profile item | OPT-01 | OPT-02 |
|---|---:|---:|
| Complete worker find(), cumulative seconds | 5.568 | 1.180 |
| state() invocations | 2,219 | 18 |
| state() cumulative seconds | 3.245 | 0.039 |
| a_cells() cumulative seconds | 0.490 | 0.127 |
| daylight() invocations | 24 | 1 |
| Total Python function calls | 3,735,873 | 1,057,453 |

Profile timings include instrumentation overhead, are from a single fixed task
per version, and are not production wall-time benchmarks. Cumulative rows
overlap and must not be summed.

### OPT02-01 — bounded native-state batching

The optimized constraint_rerun.py queues at most 128 prepared DBM witnesses.
Within that seed-local buffer, identical five-time binary64 vectors are
deduplicated by their raw bytes, and chart state and Venus are calculated in one
vector call for the distinct vectors. Original witness iteration order, Lagadha
origin calculation, forward validation, horizon root check, counters, bounds,
metadata and all nine returned grahas are retained. No approximate-time cache,
cross-seed cache or witness deduplication is used. The buffer is bounded by count;
it trades limited working memory for fewer Python/NumPy calls. Aggregate peak
memory has not been instrumented.

### OPT02-02 — vectorized daylight brackets

The optimized chronology.py collects the original day grids for each monotonic
lunar cell, solves dawn and dusk of the distinct days together, then maps the
results back to every original grid in its original order. It calls the **same**
daylight routine with 32 bisections per side, the same bracket and residual
guards, and the same cell intersection and month conditions. All other functions
in chronology, including DBM closure, are untouched; the regression gate verifies
their AST identity against baseline.

## 2. Entire bounded trajectory workload

Three independent fresh-process runs per version, rotated execution order, six
workers for every version. Wall time includes imports, seed generation, weekday
filter, archive input loading, geometric screening, all worker calculations,
interval closures, witness validation, IPC, JSON encoding, gzip file writing and
grouped summary output. Compilation and copying input data to the temporary
working directory are excluded equally. Hashing is performed after timing.

| Version | Run 1 (s) | Run 2 (s) | Run 3 (s) | Median (s) | Speedup vs baseline |
|---|---:|---:|---:|---:|---:|
| Frozen baseline | 30.912 | 30.206 | 30.532 | 30.532 | 1.00× |
| OPT-01 | 18.973 | 19.874 | 18.568 | 18.973 | 1.61× |
| OPT-02 | 8.560 | 8.530 | 8.246 | 8.530 | 3.58× |

**OPT-02: 3.58× faster / 72.1% less time vs baseline; 2.22× faster / 55.0% less time vs OPT-01.**

### Exact full-output promotion gate

All nine runs reproduced these workload/output counts:

| Item | Count |
|---|---:|
| Generated independent phase seeds | 2,000,000 |
| Weekday-compatible independent seeds | 285,393 |
| Independent geometric candidates | 84 |
| Archive geometric candidates (10,000 sampled after weekday filter) | 2,091 |
| Downstream tasks (84 independent + 1 regression + first 250 archive) | 335 |
| DBM closure calls counted by the existing solver | 296,503 |
| Rejected negative cycles | 229,061 |
| Refined monotonic angular boundaries | 1,643 |
| Order-and-age witnesses | 38,018 |
| Nominal-year sensitivity witnesses | 2,570 |
| Total witnesses | 40,588 |
| Distinct output groups | 240 |

All produced byte-identical complete result JSON and decompressed witness JSONL:

- Results SHA-256: 981ff31d4a6082cb680f1173b06572a69510293623aa13e15ff0b3858291ace3
- Witness JSONL SHA-256: 919d34452e29075ef9c574f0c2097537fc49aaa39a1fdddddd9307103afde81a
- Baseline Git tree: e22aa23b910a6e72c6b6ebe70f673619aebc8807
- Data Git tree: 29b04d2b7715f3b015c598d2f387d9ecdaae6e53

Environment: Linux-6.18.64-x86_64-with-glibc2.41; Python 3.12.16; NumPy 2.3.5; SciPy 1.17.0; 9 logical CPUs. Six workers fixed. Raw evidence: benchmarks/opt02/full_engine.json; profile text in the same directory.

## 3. Forward and inverse engine benchmarks

Seven warmed repetitions per variant, same input, independent process per
variant. The chart and inverse numerical kernel is unchanged from OPT-01;
differences in those timings from the earlier report reflect run variation,
not a new algorithmic improvement in the dated kernel.

| Workload | Baseline median (ms) | OPT-02 median (ms) | Speedup |
|---|---:|---:|---:|
| 100,000 lunar longitudes | 11.796 | 9.954 | 1.19× |
| 100,000 Navagraha charts | 174.839 | 162.424 | 1.08× |
| 1,000 scalar lunar calculations | 73.794 | 63.814 | 1.16× |
| 1,527-year inverse rejection | 319.232 | 198.001 | 1.61× |
| 1,527-year positive inverse | 209.967 | 117.436 | 1.79× |
| Two-million-seed screening only | 178.602 | 124.358 | 1.44× |
| Fixed 2,219-witness task (single run, not median) | 7417.243 | 798.792 | 9.29× |

### JSON request-to-response CLI (fresh process)

Three fresh interpreter invocations per variant and fixture. Includes imports,
input JSON parsing, the complete inverse solver, logging and response writing.
Both fixture response hashes match exactly.

| Fixture | Baseline median (s) | OPT-02 median (s) | Speedup |
|---|---:|---:|---:|
| Rejection (REJECTED) | 0.862 | 0.812 | 1.06× |
| Positive (FEASIBLE) | 0.772 | 0.659 | 1.17× |

## 4. Correctness and promotion

- All 1,572,064 original numeric values match by byte hash; all 22 inverse cases match.
- 200 randomized root-bracket comparisons preserve the original daily brackets.
- Additional 167,680 batched chart values match exact row-by-row calculations
  across both numeric modes and both ayana signs, including exact repeated times
  and adjacent representable times.
- 160 daylight day-pairs match individual brackets exactly, and 32 longitudinal
  interval-cell probes match baseline with original root counters.
- The prior 2M-seed campaign and full 2,219-witness regression remain identical.
- Full bounded trajectory output parity extends this to every one of 40,588 witnesses.
- Original baseline/data and unchanged astronomical/DBM files verified with
  Git tree and source/AST checks. Neither the baseline files nor OPT-01 evidence
  were modified.

## 5. Remaining bottlenecks and next work

The current representative profile places witness validation/record creation,
interval enumeration, DBM closure/witness construction, and remaining
phase/month-root computations above planetary chart construction. Do not
replace the exact DBM or change constraint gates merely to improve speed.
Next: profile parent-process JSON encode/gzip and worker IPC on the complete run;
measure aggregate peak memory and evaluate deterministic streaming if that
is the bottleneck. If worker time dominates, test batched DBM operations with
strict/open-cycle and byte-parity gates. Both remain future work.

**Limitations:** This is the complete shipped bounded trajectory execution, not an
exhaustive Mahāyuga search. The legacy external V3 Parquet/event archive required
by another entry point is unavailable; that scan was not run. No physical sky
accuracy claim, historical birth-year determination, service/network latency,
or new astronomical calibration follows from these benchmarks. Raw timings
are machine-specific; byte-for-byte parity is verified on the reported stack.
