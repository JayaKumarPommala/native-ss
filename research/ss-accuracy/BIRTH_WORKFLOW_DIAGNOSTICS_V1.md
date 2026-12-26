# SS-BIRTH-DIAGNOSTICS-01 — failure tracing and numerical guards

The existing SS birth workflow and sector-clock solver remain unchanged in
their physical model, witness tables, epoch, tolerances, pruning equations
and default strategy. Diagnostics are opt-in; numerical nonfinite guards
and genuine fault logging remain active for all requests.

## Enable and run

Add the optional boolean to the existing solver object:

```json
{
  "strategy": "SECTOR_CLOCK",
  "trace_diagnostics": true
}
```

The flag also works with `INTERVAL_SCREEN`. No constraint is relaxed.
Run the synthetic example (or a caller-supplied request containing the flag):

```bash
python optimized/solver_v4.py --input request.json --output result.json \
  --log-level DEBUG --log-file birth_workflow.log
```

The existing CLI default log file remains `solver_v4.log`. Use a separate
path for each run; the file is overwritten when the CLI starts. Python
callers may configure the `ss.birth_workflow` logger and its children with
the standard logging library. Diagnostic details contain native-day and
observation-angle data; keep logs with the private request as appropriate.

## Diagnostic events

| Event | Level | Meaning |
|---|---|---|
| REQUEST_VALIDATION_FAILED | WARNING | Invalid request or unsupported convention; original exception propagates. |
| PHASE_GATE | INFO (opt-in) | Exact rational necessary-band intersection, original tolerances, model correction envelope, family counts. |
| PHASE_INTERSECTION_EMPTY | INFO | A necessary gate eliminated the remaining phase families. Not a software fault. |
| PHASE_GATE_BUDGET_FALLBACK | WARNING | Phase work limit reached; all prior families retained for the true solver. |
| TRUE_GATE | INFO (opt-in) | First-exclusion counts and minimum certified excess above tolerance, by original or derived constraint. |
| INTERVAL_REJECTION | DEBUG (opt-in) | Chunk-level bound-based rejection and excess, not a claim about a sampled-only match. |
| REJECTED_SAMPLE_REPLAY | INFO (opt-in) | Independent arithmetic replay at a representative rejected midpoint, even when no match exists. |
| SOURCE_STAGE | DEBUG (opt-in) | Vector and rational-source values for mean, mandocca, node, śīghrocca, half/full corrections and corrected stages. |
| SOURCE_REPLAY | DEBUG (opt-in) | Difference in degrees at named comparisons. |
| SEARCH_BUDGET_EXHAUSTED | WARNING | Coverage incomplete; no false no-match status. |
| NUMERIC_NONFINITE | ERROR | NaN/Inf from a computation, with stage, constraint/body and native day; raises instead of silently pruning. |
| SOURCE_REPLAY_MISMATCH | ERROR | Vector/source disagreement beyond the existing numeric guard, with body and field. |
| CONFIRMED_REPLAY_REJECTION | ERROR | An original constraint failed on a supposedly confirmed component. |
| REJECTION_ACCOUNTING_MISMATCH | ERROR | First-exclusion counts disagree with total rejected intervals. |
| BIRTH_WORKFLOW_INTERNAL_FAILURE | ERROR | Internal exception and traceback; exception propagates. |

`NO_MATCH_WITHIN_MODEL` is a legitimate completed-search outcome, not a
numerical failure.

## JSON trace

When enabled, `diagnostics.true_gate_trace` adds:

- For each actual or derived constraint, counts entering, first excluded and
  passing its necessary check; these are evaluated intervals across waves,
  not unique calendar dates.
- At most one example per gate: rejected interval endpoints, midpoint,
  predicted value, conservative lower bound on absolute residual, required
  width, motion excursion and certified excess above the width.
- The sum of first exclusions must equal the total rejected intervals.
- Up to eight distinct rejected midpoint source replays with maximum
  arithmetic discrepancy in arcseconds. At DEBUG the individual stage
  values are recorded. No unbounded per-candidate astronomical trace is
  retained.

Derived relationships are necessary consequences of the supplied
observations; the first rejecting relationship identifies a solver
pruning point, not necessarily the cause of external observational
inconsistency. Replayed stages use both the frozen vector implementation
and the existing rational source implementation of the same SS witness.
They do not certify real-sky astronomical accuracy.

The optional trace adds computational work. Its purpose is correctness
diagnosis rather than improved performance. No external ephemeris or
constant fitting is introduced.

## Fault injection and regression

```bash
PYTHONPATH=optimized python -m unittest discover -s tests -p 'test_ss_birth_diagnostics.py' -v
PYTHONPATH=optimized python -m unittest discover -s tests -p 'test_ss_birth*.py'
PYTHONPATH=optimized python -m unittest discover -s tests -p 'test_ss_phase_clock.py'
PYTHONPATH=optimized python -m unittest discover -s tests -p 'test_ss_sky_geometry.py'
```

Tests cover normal no-match reporting, interval rejection accounting,
trace-on/off equivalence of results, both witnesses and ayana signs,
injected nonfinite kernel values, injected Jupiter manda-stage corruption,
validation failure, and budget exhaustion. The injected corruption is
test-only; no SS constants or algorithms are adjusted. A numeric exception
cannot masquerade as a completed no-match search. Source references are
unchanged; see [the inverse workflow](BIRTH_WORKFLOW_V1.md) and
[sector clock](SECTOR_CLOCK_WORKFLOW_V1.md).
