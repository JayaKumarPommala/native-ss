# OPT-04 — Recovered Sūrya Siddhānta implementations

**Date:** 2026-12-25 · **Branch:** feature/native-ss-engine-optimization

## 1. Source audit and promotion decision

All 49 recovered ZIPs from the shared UNVE and Calendar Engine folders were verified against their retrieval SHA-256 and ZIP CRC. The inventory contains 2,149 source entries, representing 377 distinct source-content hashes. The static comparison covered file-by-file code content, Python definitions, archived test counts, selected native constants and overlap with R94, ICRE chapter closure and ICRE consolidated audit. See [archive comparison](benchmarks/opt04/archive_comparison.json), including every archive, and [source manifest](benchmarks/opt04/source_manifest.json), with original ZIP member and SHA-256 for all 15 byte-identical adopted files.

| Recovered lineage | Decision |
|---|---|
| UNVE integrated R83, core R86–R94; native graha V06/V07 | Reuse R94's standalone received longitude module and source eclipse/projection rules. The same source files occur in earlier revisions; avoid duplicate runtime copies. |
| ICRE implementation increments through chapter closure; connected procedures, verse integrations, workflows and source trace | Reuse chapter closure's independent tabular engine, numeric profile and source procedure modules. It contains the connected native procedures missing from the consolidated core; the consolidated core's numerical engine and profile are byte-identical. |
| ICRE consolidated audit, bīja root cause audit and RSB year-first | Retain as research/control candidates, not automatic corrections. The latter two contain the closure source modules; no bīja, residual fit or alternative search model is promoted. |
| UNVE accuracy audits, historical drift, worker V34/V35, Navagraha root/refinement, physical/geometric models, retrograde/solar/chakra, binary packages | Retain as separate audit/experiment lineages. Do not import calibrated, physical, modern or differently parameterized computations into V4. |
| Birth chronology V2/V3 | Retain the existing native-ss V4 and bounded trajectory pipeline as the reference; no alternate chronology search model substituted. |

This is an exhaustive **static audit of the 49 recovered ZIPs**, not a claim that every archived implementation or revision passed a fresh standalone numerical suite. All promoted JSON operations have new regression coverage and original-archive comparison. The full R94 eclipse test import depends on unavailable Numba via unrelated physical simulation code; the original R94 projection tests and isolated source eclipse tests (with the exact archived independent disk arithmetic isolated from that dependency) pass. The original ICRE pytest suite could not run wholesale because pytest is not installed; the promoted operators were instead compared directly to the actual extracted original modules.

## 2. Explicit native profiles; no cross-model substitution

The V4 engine still uses its existing signed Kali day convention, jyā witness, phase and ordering. R94's standalone native module uses Julian day with epoch `588465.5 - (75 + 46/60)/360`. R94 jyā entries at indices 18 and 22 are 3177 and 3409; V4 uses 3179 and 3401. ICRE loads its own received-text numerical parameter and sine profile. The [cross-profile numerical comparison](benchmarks/opt04/profile_comparison.json) evaluates 1,024 equal elapsed native-day arguments at the respective profile origins and reports wrapped longitude RMS/max differences for the five common tārāgrahas. It is not an equal-historical-instant assertion or observational accuracy ranking. Differences are nonzero (e.g. V4/R94 Venus RMS ~0.01696°, max ~0.10286°). Therefore no silent replacement in the default inverse engine is justified.

The existing endpoint `solver_v4.run_request` now supports a strict, explicit source request. The current inverse/forward path is unchanged. Recovered modules import lazily and execute in the same process; no IPC, subprocess, or internal JSON round-trip. ICRE retains its scalar source code, cached numerical profile, native daily-motion/lagna/metrology and other procedures. R94 evaluates its five-planet state in batched NumPy, retaining original unwrapped longitudes and also providing normalization explicitly. Velocity is opt-in; ICRE's skipped-velocity NaN and misleading stationary label are represented as null, not a fabricated measurement. Neither profile fabricates a nine-body state.

### Requests

```json
{
  "mode": "source_procedure",
  "profile": "ICRE_SS_NATIVE_CHAPTER_CLOSURE_20261026",
  "operation": "local_rising_table",
  "arguments": {"equinoctial_shadow_angula": 3}
}
```

```json
{
  "mode": "source_procedure",
  "profile": "UNVE_CORE_R94",
  "operation": "state",
  "arguments": {"julian_day": [2451545.0, 2451546.0], "bodies": ["Mercury", "Saturn"], "with_velocity": true}
}
```

ICRE state accepts `ahargana`, optional uppercase names from SUN/MOON/MERCURY/VENUS/MARS/JUPITER/SATURN, and `with_velocity`. UNVE state accepts `julian_day`, optional title-case names from Mercury/Venus/Mars/Jupiter/Saturn, and `with_velocity`. Each accepts 1–100,000 dates. No ambiguous epoch conversion or automatic astronomical calibration. Source calls return the explicit profile and qualification; the operator-specific result retains reading, units and source status where present.

Full operator registry: [api.py](optimized/ss_recovered/api.py). Example argument sets for all 38 non-state operators: [recovered_profile_regression.py](tests/recovered_profile_regression.py). Callback-dependent research operators are preserved inside the archived modules, not exposed as JSON requests. ICRE's declared stellar catalog is traditional source data, not a modern stellar catalog.

## 3. Whole bounded trajectory benchmark

Three rotating-order trials per variant, fresh process each time and unchanged six workers. Includes seed loading/screening, 335 tasks, 296,503 DBM calls, JSONL/gzip and result writing. Build/input staging excluded. Every execution must match the exact previously committed result JSON and decompressed JSONL hashes.

| Variant | Trial 1 | Trial 2 | Trial 3 | Median |
|---|---:|---:|---:|---:|
| Frozen baseline | 31.429 | 31.375 | 30.393 | 31.375 s |
| Pinned OPT-03 | 6.971 | 6.680 | 6.328 | 6.680 s |
| OPT-04 | 6.552 | 6.780 | 6.476 | 6.552 s |

OPT-04 is 4.79× faster than baseline, 79.12% lower median elapsed time. The 1.90% change relative to OPT-03 is too small to infer a reliable improvement from three samples; the integration is additive, not a change to the trajectory solver. The archived V3 Parquet/event seed-scan is not included. This is the complete existing bounded trajectory workload, not an exhaustive Mahāyuga scan.

- Result JSON SHA-256: `981ff31d4a6082cb680f1173b06572a69510293623aa13e15ff0b3858291ace3`
- Decompressed JSONL SHA-256: `919d34452e29075ef9c574f0c2097537fc49aaa39a1fdddddd9307103afde81a`
- 2,000,000 independent seed draws, 40,588 witnesses, 240 groups.
- Frozen baseline tree `e22aa23b910a6e72c6b6ebe70f673619aebc8807`; data tree `29b04d2b7715f3b015c598d2f387d9ecdaae6e53`.
- Full raw measurements: [full_engine.json](benchmarks/opt04/full_engine.json).

## 4. Recovered profile benchmark and bottlenecks

Seven warm trials after a warm-up, in-process request calculation/normalization and JSON response construction. Three additional fresh-process CLI trials for each state workload. Output payloads differ by profile; these are not apples-to-apples model speed comparisons.

| Workload | Compute & normalize median | JSON encode median | End-to-end median | Cold CLI median |
|---|---:|---:|---:|---:|
| 38 arithmetic/source operators | 1.299 ms | 0.316 ms | 1.605 ms | — |
| ICRE, 1,024 dates × 7 grahas with velocity | 395.290 ms | 62.451 ms | 457.741 ms | 1.274 s |
| R94, 1,024 dates × 5 grahas with numerical and traditional velocity | 25.634 ms | 9.724 ms | 35.315 ms | 0.604 s |

ICRE's scalar source kernel and repeated velocity evaluation dominate its request; R94 has a compact vectorized state path, making JSON response construction a more material component. Next optimization candidate: separate pure ICRE calculation from dataclass/response allocation and batch the tabular stages, gated by original profile parity. Do not substitute R94 arithmetic for ICRE merely because it is faster. Data: [recovered benchmark](benchmarks/opt04/recovered_benchmark.json).

## 5. Validation and reproducibility

- 38 exposed source operator fixtures and 6,144 state body records across 256 dates/profile, with and without velocity.
- 11,302 exact comparisons against the extracted source archives; nine rejected malformed requests.
- 28 R94 source eclipse/projection tests (source fixtures adapted only in imports and standalone disk reference).
- Full standard numerical, inverse, trajectory, batched, telemetry and witness checks: see [regression output](benchmarks/opt04/regression/validation.log).
- Profile regression hash: `99c7ed29d96e8a3696218415768af883925dd6c2f9ac8f47d1a3c901d404361f`.

```sh
bash run_checks.sh
python benchmarks/opt04_benchmark.py --repeat 3
python benchmarks/opt04/recovered_benchmark.py
python benchmarks/opt04/profile_comparison.py
# With the original recovered archive tree (optional):
python benchmarks/opt04/archive_compare.py /path/to/retrieved_ss_sources
python tests/recovered_profile_regression.py --recovered /path/to/retrieved_ss_sources
```

Only the isolated source modules and necessary profile are promoted; original archives, frozen baseline and data remain untouched. The native routines' source-contract validation does not certify all SS chapters or observational astronomical accuracy.
