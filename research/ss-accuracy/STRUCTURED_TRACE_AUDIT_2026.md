# Structured logging and error trace: 2026 eclipse workflow

## Coverage and use

The optimized request router now emits correlated opt-in JSONL `route` records for routed request modes. The existing source-accuracy dispatcher logs request completion, failures and explicit source-limit markers; the V9 chapter executor logs validation, dependency and operation outcomes for registered steps across the 14 chapters. This is **boundary coverage**, not a claim that every internal instruction in every mode is individually instrumented.

Detailed logging is opt-in with `--trace-json NEW_FILE --trace-detail`. For the R94 eclipse path it records, at phase roots, the epoch axis, Sun and Moon mean positions, apsides, lunar node, manda corrections, true longitudes, selected witness and source phase residual. Eclipse intersection records include latitude, true daily motions, disk sizes and classification. The NASA diagnostic records source/reference stages, contact search windows and root residuals, and keeps the native and reference-initialized runs under distinct request identifiers. These figures are internal model diagnostics, not measurements or accuracy certification.

```sh
PYTHONPATH=optimized python optimized/solver_v4.py \
  --input examples/ss_eclipse_intersections_2026.json \
  --output /tmp/ss-result.json --log-file /tmp/ss-run.log \
  --trace-json /tmp/ss-trace.jsonl --trace-detail

PYTHONPATH=optimized python benchmarks/ss-structured-eclipse-trace-2026.py \
  --log /tmp/ss-2026-audit.jsonl
```

Use fresh paths: structured files are opened in exclusive-create mode. Without `--trace-detail`, only request/step-level diagnostics are recorded. Detailed logs can contain event times, angles and derived inputs; treat them as sensitive. One structured session may be active per process, and other thread contexts are not automatically included. Exceptions retain their original type; structured error records contain exception type and code location, not exception messages or full request payloads.

## Defects found and corrected

1. **NASA diagnostic date parsing:** `julian()` previously discarded fractional seconds and silently treated timezone-aware timestamps as if their local clock fields were UTC. It now normalizes explicit offsets to UTC and preserves Python datetime's microseconds exactly in its rational Julian day. Tests include fractional seconds, a negative offset and a cross-date positive offset. This helper uses Python's proleptic Gregorian `datetime` range (years 1–9999); it is not a historical UTC/TT reconstruction or BCE calendar converter. The existing 2026 NASA benchmark inputs use whole-second nominal UT; its archived output is unchanged, so this bug is **not** established as the cause of the 35-minute discrepancy.
2. **NASA contact bracketing:** the diagnostic previously accepted only sign-changing sample pairs, so a root exactly equal to a grid sample was skipped. It now reports exact sampled zeros as well as bracketed sign changes. Tests cover an exact crossing and exact sampled tangency. An off-grid tangency can still be missed; the trace explicitly records this limitation. The 2026 run had no exact-zero grid samples, and its archived NASA comparison output is unchanged.

Neither change modifies the `baseline/` tree, SS constants, source revolution counts, or the native source formulas.

## What the traced run actually shows

A local run of the 2026 diagnostic produced 44 structured records across two independently identified scenarios and no logged exceptions. The native source run has four event records; for August it finds two inner totality contacts, whereas NASA lists a partial lunar eclipse. The trace flags this as a model–reference disagreement, not a proven software bug. The separate NASA-March-reference-initialized run finds no inner August contacts and puts August opposition at 03:42:17 nominal UT with outer contacts 01:58:26 and 05:17:17; this is not an independent Kali-epoch prediction.

Root residuals in the logged 2026 contact searches were at most about 3×10⁻⁷ arcminute under the *implemented planar equations*. That checks numerical root consistency; it does **not** establish that the physical shadow model, event time, historical source reading or NASA comparison is accurate. The root search scans ±4 hours at five-minute increments and can miss off-grid tangencies. NASA's inputs are model predictions, not independently measured contacts.

The trace distinguishes three categories:

* **Corrected diagnostic bugs:** timezone/fraction loss and exact sampled contact roots, neither observed in the saved 2026 result.
* **Remaining model/reference differences:** native August false totality, the reference-initialized phase and contact discrepancies, source/NASA lunar-size and shadow definitions.
* **Understanding still required:** mapping source nominal time and reference planes, authentication of alternative source readings, and independent geocentric observation/holdout data. A logger cannot determine a unique physical cause merely from successful calculations.

## Validation

Run the focused checks:

```sh
PYTHONPATH=optimized python -m unittest discover -s tests -p 'test_nasa*.py'
PYTHONPATH=optimized python -m unittest discover -s tests -p 'test_ss_eclipse_structured_logging.py'
PYTHONPATH=optimized python -m unittest discover -s tests -p 'test_ss_diagnostics.py'
```

The archived `NASA_ECLIPSE_2026_COMPARISON.json` equals a fresh no-trace run after these changes. `ss_eclipse_intersections_2026.json` runs through the public optimized router with structured tracing; the response is unchanged when logging is on. Tests verify root fields, shared request IDs, limits, redaction of unrecognized mode strings, exclusive files, rejection of overlapping structured sessions, and isolation from unrelated thread contexts.

Sources: [NASA 2026 eclipse catalog](https://eclipse.gsfc.nasa.gov/OH/OH2026.html), [SS IV and Burgess commentary](https://vishvasa.github.io/jyotiSham/observation/history/hindu/sUrya-siddhAntaH/sarva-prastutiH/04/), and the earlier `NASA_INVERSE_MANDA_AUDIT_2026.md`. This work does not claim fresh manuscript collation.
