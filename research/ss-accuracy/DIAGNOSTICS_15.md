# SS-ACCURACY-15 diagnostics

[Recorded JSON Lines](DIAGNOSTICS_15.jsonl) · [Whish evidence](WHISH_VERSES_15.csv) · [Midnight analysis](ACCURACY15_REPORT.md)

Run from the repository root with project dependencies installed. Choose a new log path for each run.

```sh
python research/ss-accuracy/diagnose.py /tmp/ss-check.jsonl
```

The command exercises the V9 wire API using the existing chapter fixtures, replays the Whish ledger and checks the 1860 boundary. A failed check logs its stage and returns a nonzero exit after the remaining audits. Evidence gaps and dependency warnings are reported separately. Numeric checks decode numerator/denominator objects as exact fractions.

## Where the run stops short

- All 170 chapter-operation links across 125 groups matched their selected expected fields. No step returned a top-level limit. A fixture pass tests specific inputs and fields only.
- 26 links contain explicit nested source markers. For instance, IV.12–13 has a valid external half-duration while the internal radicand is −8 and returns NO_SEED. The motion taxonomy has a known retrograde direction but an UNKNOWN numerical subclass. Chapter XIII leaves device parameters unspecified. See step.done markers for each affected path. Optional nulls are excluded from this count.
- Five fields across chapters IV–VI have the eclipse classification PARTIAL. In ss_v9.py the dependency guard matches strings beginning with PARTIAL, so referencing the classification itself would reject it. The logged warnings exercise the predicate on actual results. No fixture failed because of it. Two candidate fields also carry PARTIAL_CANDIDATE. Computation and dependency behavior were left unchanged.
- The Whish bottleneck occurs in accuracy15.ledger(). It joins six catalogue excerpts to 500 records and assigns OPEN to every direct authentication field. The image code indexes and crops leaves but never transcribes or aligns their Grantha text. Therefore 494 entries have no alignment, and none has direct verification through this path. The chapter audit inherits observation and certification fields from the previous ledger. No independent observational comparison runs here.
- The 1860 checks retain day 1,811,981 for Washington and 1,811,982 for the literal 14-tithi calculation. The mismatch between the printed inputs and selected midnight remains documented.

## Trace a source request

With optimized on PYTHONPATH and an existing source request dictionary named req, enable logging just around the run.

```python
from ss_accuracy.api import run_accuracy_request
from ss_accuracy.diagnostics import json_log

with json_log('/tmp/ss-request.jsonl'):
    result = run_accuracy_request(req)
```

The native_ss.accuracy logger records request IDs, stage, step index, validated identifiers, elapsed nanoseconds and nested status paths. Error events include exception type and source location. Exceptions propagate unchanged. The logger omits raw arguments and exception messages. Use non-sensitive step IDs. The file handler is process-wide for the duration of the context. Step timings include diagnostic work and are unsuitable for performance claims.

The regression suite passed 147 unit tests, baseline parity, telemetry and witness checks. The comparison script requires Git object 70be435a8c6a3d2dae7c80c7237fefe6e49dd400 in the checkout.
