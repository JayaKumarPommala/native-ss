# Native SS engine optimization — OPT-01

**Status:** first optimization pass implemented and regression-tested; original engine preserved. Date: 2026-12-25.

## 1. Scope

Start from Native_SS_Repair_V4 and the current Native_SS_Birth_Trajectory package. Their native_model.py bytes match (SHA-256 15d6b80027a5f5c0de2b6ba830eb7350899dea329e2fbf1c4955508eccfbb637). Do not change physical assumptions to improve timings. The Lagadha module vj.py and the archived chronology constraint functions are byte-identical.

## 2. Changes

| Component | Redundant work removed | Correctness protection |
|---|---|---|
| Native.lum | Repeated mean phase calculation per luminary | Same arithmetic, exact existing jyā/manda correction |
| Native._planet | Allocate epicycle diagnostic dictionary only when trace requested | All original half/full śīghra/manda stage arithmetic retained; subclass trace override respected |
| Native.positions | Reuse mean Sun within nine-body calculation for Sun, Mars, Jupiter, Saturn | Call-local only; no inter-request/epoch cache; polymorphic fallback |
| Inverse moon_brackets | Dense daily lunar scan replaced by conservative coarse bracketing and binary recovery of original daily grid indices | V4 analytic lunar maximum 14.355146°/day (both frames); ≤8-day step and ≤120° bound guarantee no more than one target crossing. Nonpositive/ambiguous increments use old screen. Subclasses use old path. Original fine-grid brackets and bisection preserved. Stop only when adjacent machine-representable times. |
| Family geometry-only | Initialize only mean phases and apsides needed for birth screen; skip unrelated geometry in limb tests | Final geometry gate still full; default full Family unchanged. |
| Common trajectory | B lunar-state screen doesn't compute unrelated planets; reuse already calculated grahas from final state; verify constant K horizon residual once per task | No rule dropped; all witnessed charts include original nine grahas. |

The coarse screen uses the existing conservative upper/lower Lipschitz speed estimates. It does not replace a detailed root with a coarser estimate or narrow the requested window. No historical year preferences or new ephemeris. No new planetary rate, obliquity, precession, or zodiac calibration.

## 3. Performance results

All measurements on the same workspace using the same Python/NumPy and same request inputs. Seven warmed repetitions per variant (median), except the sampled downstream case labeled single run. Times exclude interpreter import; full inverse times include in-engine input parsing, candidate scan, and result construction. Not a claim about network/API latency or physical accuracy.

| Workload | V4 (ms) | OPT-01 (ms) | Speedup | Time reduction | Method |
|---|---:|---:|---:|---:|---|
| 100,000 lunar longitudes (vector) | 11.142 | 9.440 | 1.18× | 15.3% | 7-run warm median |
| 100,000 nine-graha charts (vector) | 187.822 | 165.196 | 1.14× | 12.0% | 7-run warm median |
| 1,000 individual lunar calculations | 77.234 | 59.905 | 1.29× | 22.4% | 7-run warm median |
| 1,527-year inverse scan — external rejection fixture | 327.132 | 196.647 | 1.66× | 39.9% | 7-run warm median |
| 1,527-year inverse scan — native positive fixture | 216.844 | 113.003 | 1.92× | 47.9% | 7-run warm median |
| Common trajectory: 2 million generated seeds (weekday prefilter) | 172.158 | 117.828 | 1.46× | 31.6% | 7-run warm median; screen only |
| Common trajectory: 2,219-witness downstream case | 7522.602 | 3827.731 | 1.97× | 49.1% | single run per variant |

Runtime metadata: Linux-6.18.64-x86_64-with-glibc2.41; Python 3.12.16; NumPy 2.3.5. Repeated samples are in the timing JSONs; absolute speed depends on CPU/platform. The 2M-seed screen uses 285,393 weekday-compatible seeds, not two million full planetary charts.

## 4. Validation

- **1,572,064 scalar/vector values** compared by exact byte hashes over signed dates, both numerical modes and both ayana signs. Includes all Navagraha, stages, bhukti, horizon, noon/midnight, nested PhaseModel/FreePhase and phase event results. No differing hashes.
- **22 inverse cases**: complete result dictionaries identical, including root/interval counts, residuals, endpoint-clipped acceptance, and negative result. 200 additional randomized coarse-bracket tests against original daily brackets (both numerics/signs).
- **2,000,000 seeded draws** under the existing sampling rule; 285,393 weekday seeds, 231 angular-envelope candidates, 84 geometrical candidates. Same exact candidate hashes.
- Three full downstream task comparisons: 2,219 accepted witnesses in one case and zero in two others. Identical counters and canonical JSON SHA-256 for every witness list.
- Frozen baseline kernel SHA-256 and untouched Lagadha/chronology files checked by promotion gate.

**Limit:** This is a performance-equivalence audit of the existing model, not independent historical proof, not a comprehensive numerical accuracy assessment against the real sky, and not a fresh exhaustive common-trajectory rerun. The full bounded rerun has not been benchmarked end-to-end here. The downstream time is a single measured case and is less robust than repeated median timings. External fit errors remain unless independently resolved in the astronomical research track. Do not infer exact historical birth dates from these performance results.

## 5. Next optimization ledger

| Work item | Status |
|---|---|
| Preserve V4 and establish baseline | Done |
| Profile inverse scan, remove duplicate phase computations | Done |
| Conservative lunar-root candidate pruning | Done |
| Geometry-only trajectory screening and chart state reuse | Done |
| Exact regression gate and performance comparison | Done for tested scope |
| Profile complete bounded trajectory loop; find per-seed and DBM bottlenecks | Next |
| Optimize phase/month boundary calculations and repeated interval intersections | Pending profiling |
| Evaluate packed bitwise predicates / compiled vector kernels, only after exact parity | Pending |
| Full archived trajectory rerun and platform-specific benchmark | Pending |

## 6. Provenance
- Common_Trajectory_Constraint_Rerun.zip: SHA-256 `b803227a77ff007341adc7dc03d7255e401f8bbbd8576806d206b04528423450`
- Native_SS_Birth_Trajectory.zip: SHA-256 `49a51dcda93ad62c92033a5f6249f676c44e5ed50309556dd97244b83edfcbd4`
- Native_SS_Repair_V4.zip: SHA-256 `12f90d01707609d651626f6e855b275fb5a643057291a202647a6a848397e45c`

See README.md for reproducible commands.
