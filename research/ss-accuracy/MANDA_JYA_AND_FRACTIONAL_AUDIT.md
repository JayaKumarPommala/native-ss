# Explicit jyā manda and Parameśvara fractional-count audit

## Implementation and source scope

The additive `manda_witness` option selects forward and inverse table-based jyā for the Sun and Moon, using the existing epicycle sizes and revolution counts. `None` retains the original continuous `sin/asin` computation, defaults, response shape and baseline. `latitude_witness` continues to select latitude only and does not implicitly select manda. Available tables are `UNVE_R94_DECLARED` and `V4_DECLARED`; selecting one is an explicit model choice, not authentication of its reading or rounding convention.

The option is supported by R94 `syzygies`, `eclipse_pipeline`, `parallax_rule`, the R94 corrected-luminary duration callback, `SS_ECLIPSE_INTERSECTIONS_V1`, and `SS_OBSERVED_INTERSECTIONS_V1`. The observation initialization inverse calls the same manda calculation used by the forward core. Speed, event roots and shadow size calculations use the selected core. Existing SS constants and the default baseline are not modified.

Example request through the source-accuracy API:

```json
{
  "mode": "source_accuracy",
  "profile": "SS_ECLIPSE_INTERSECTIONS_V1",
  "operation": "eclipse_intersections",
  "arguments": {
    "start": "2461101", "end": "2461105", "axis": "R94_NOMINAL_JD",
    "kind": "LUNAR", "witness": "RANGANATHA_RECURRENCE",
    "manda_witness": "UNVE_R94_DECLARED"
  }
}
```

SS II.31–33 and [II.38–39](https://vishvasa.github.io/jyotiSham/observation/history/hindu/sUrya-siddhAntaH/sarva-prastutiH/02/) motivate interpolation and inverse jyā. This software follows the selected declared table and is not a manuscript or historical-rounding certification.

## Parameśvara: avoid double-counting

The [I.56–57 commentary](https://vishvasa.github.io/jyotiSham/observation/history/hindu/sUrya-siddhAntaH/sarva-prastutiH/01/) describes a Sun–Moon yuga of one twenty-fourth of a mahāyuga, fractional revolution and day counts, and corrections when an abbreviated integer calculation omits fractions. The [Shukla 1957 OCR](https://archive.org/stream/suryasiddhanta-shukla/S%C5%ABryasiddh%C4%81nta%20(with%20Parame%C5%9Bvara)%20ED%20Shukla%20(1957)_djvu.txt) corroborates the passage but is imperfect; an independent manuscript and the printed page image were not collated.

The current R94 model already uses the **complete mahāyuga counts as exact fractions**, not the rounded short-yuga values. Reducing those same counts by 24 gives:

| Quantity | Exact short-yuga value |
| --- | ---: |
| Solar years | 180,000 |
| Sun revolutions | 180,000 |
| Moon revolutions | 2,406,389 |
| Civil days | 65,746,576 + 1/6 |
| Lunar node revolutions | −(9,676 + 7/12) |

Because the node is retrograde, its fractional phase is −210° ≡ **+150°, five signs**, at a short-yuga boundary. The shorter-cycle exact daily node rate is algebraically identical to the full-count rate. A shortcut that rounds the denominator down speeds the Moon up; after 1,000 source years, its mean lunar longitude exceeds the exact-denominator result by approximately **43.92 arcseconds**. The source discusses a correction to a rounded denominator; this identity does not authenticate its precise wording or every historical rounding operation.

**Correction to the previous research assessment:** the earlier five-sign calculation was incorrectly treated as evidence for an *additional* 1° per 1,200 years of node motion on top of the full-count engine. Five signs are the resulting retrograde phase after the short cycle, and exact 24-fold reduction already retains that fraction. The artificial extra node shift shown in earlier investigations was a sensitivity perturbation; it is not a validated Parameśvara correction and must not be applied to the baseline. The complete commentary treatment and any genuine differences between its procedure and the exact-count model still need edition and worked-example verification. No speculative commentary term was added to production.

## 2026 comparison

Reproduce `MANDA_JYA_COMPARISON_2026.json` with `PYTHONPATH=optimized python benchmarks/ss-manda-jya-2026.py --ephe-path /path/to/swiss/files`. Swiss is a computed external reference (true geocentric position, no nutation), not a measured observation. The source model uses a nominal day axis. NASA catalog times below are computed reference predictions, not measured contact times. The node perturbation variant in the JSON is deliberately labeled **non-source sensitivity only**; it is not an implementation of Parameśvara's correction.

| 2026 lunar event | Continuous SS opposition | Jyā manda SS opposition | Swiss opposition |
| --- | --- | --- | --- |
| March 3 | 11:18:03 | 11:18:15 | 11:38:33 |
| August 28 | 03:23:18 | 03:23:08 | 04:19:12 |

For the jyā manda model, March umbral partial contact roots are approximately 09:26 and 13:10 UT vs NASA's 09:50 and 13:17; August roots are 01:30 and 05:14 vs NASA's 02:34 and 05:52. The model also predicts an August total phase, while [NASA lists a partial eclipse](https://eclipse.gsfc.nasa.gov/OH/OH2026.html). The tabular reconstruction alone therefore **does not resolve** the contact discrepancies. Solar syzygies, both real eclipse dates, and both extra candidate new moons are included in the JSON. The necessary solar bound is not a full global eclipse certification.

Tests include source-table quadrants, baseline preservation, syzygy roots, observational forward/inverse consistency, public API selection, and exact short-cycle fraction identities. Data and results remain research-grade; no constants were tuned to Swiss.
