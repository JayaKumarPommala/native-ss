# SS IV latitude witness and lunar contact trace, 2026

## Result

The existing SS IV.12–15 duration iteration and the existing sampled, time-varying source-plane contact search agree to the nearest reported second in the four tested combinations of **native Kali source / March-reference-initialized source** and **March / August 2026 lunar eclipse**. The IV iteration uses source disk sizes and relative speed at opposition, with a callback that recomputes the source-corrected lunar and node positions at each candidate contact. This is an existing source-based callback interpretation, not a claim that this is the only literal reading of the daily-motion propagation in IV.14–15.

The native source still predicts August totality, contrary to NASA's partial prediction. The reference-initialized source produces no August totality seed or sampled inner contacts but its outer contacts remain early. These discrepancies are **not resolved**, and selecting the source jyā witness instead of continuous latitude changes these sampled contact labels by at most one second. The new option closes an interface/trace gap; it is not a demonstration that the remaining astronomical discrepancy was fixed.

No `baseline/` file, SS constant, source revolution count or observer location was changed. NASA inputs are published model **predictions**, not measurements. The March-reference-initialized source is not an independent Kali 0 validation. The source axis is a nominal UT-like comparison coordinate; frame, time-scale and geometric assumptions remain.

## 1. The latitude-witness interface gap

`r94_workflows.latitude_callback` previously allowed `manda_witness` for the `R94_CORRECTED_LUMINARIES` provider but had **no input for selecting the lunar latitude jyā witness**. Its latitude callback therefore used continuous sine even if a caller had separately selected jyā-based manda. Manda witness and latitude witness are distinct choices; a manda selection did not imply a latitude selection.

The duration provider now accepts an optional `latitude_witness` for both `R94_CORRECTED_LUMINARIES` and `LINEAR_DAILY_MOTION`, using the existing supported source jyā tables. Unknown witnesses are rejected. Omitting the new field preserves the old continuous latitude behavior, including when `manda_witness` is supplied. No table or source constant was changed. The structured logger records `eclipse.latitude_provider` with both choices and `eclipse.duration.result` with each branch's status and iteration count; it does not log arbitrary request payloads.

Example provider specification:

```json
{
  "model": "R94_CORRECTED_LUMINARIES",
  "axis": "R94_NOMINAL_JD",
  "mid": "2461103",
  "manda_witness": "UNVE_R94_DECLARED",
  "latitude_witness": "UNVE_R94_DECLARED"
}
```

This is an explicitly selected source interpretation, not observational certification.

## 2. Observed trace outcomes

The IV iteration recomputes the source-corrected longitude and latitude at each candidate, while holding the opposition disk sizes and relative speed fixed for the half-duration calculation. The comparison search recomputes source positions and sizes within its sampled ±4-hour window. Both use the same source core and selected jyā latitude. These are **model comparison outputs**, not observed contacts.

| Scenario / event | SS IV U1 | SS IV U2–U3 | SS IV U4 | NASA prediction |
|---|---:|---:|---:|---|
| Native March 3 | 09:26:18 | 10:29:08–12:07:32 | 13:10:21 | Total; U1 09:50:00, U2 11:04:26, U3 12:02:45, U4 13:17:10 |
| Native August 28 | 01:30:27 | 02:33:37–04:11:25 | 05:14:34 | Partial; U1 02:33:48, U4 05:51:55, no totality |
| March-initialized March 3 | 09:49:58 | 11:08:12–11:59:28 | 13:17:42 | Same March NASA prediction above |
| March-initialized August 28 | 01:58:26 | No inner seed | 05:17:17 | Same August NASA prediction above |

Times are nominal UT-like labels for SS and UT for NASA, rounded to whole seconds. For these rows, the sampled-search contacts agree with the IV-iteration labels to the nearest second. A regression test permits up to two seconds. **`NO_SEED` is not a proof of no global contact**, and the sampled search can miss off-grid tangencies. These checks do not establish that the model or NASA predictions are physically correct.

The reference-initialized March source totality remains 51m 16s versus NASA's predicted 58m 19s. Its August U1/U4 remain 35m 22s and 34m 38s early. Thus the witness-selection gap and a numerical choice between these two contact methods do not explain the remaining differences in these samples.

The separate native 2026 source trace also evaluates the two solar dates only as **necessary geocentric envelope bounds**. `NOT_EXCLUDED` is not an annular/total prediction or a global visibility result. The solar discrepancy is not certified as resolved.

## 3. Sources, logs and reproduction

* [Sūrya Siddhānta IV.12–15 and Burgess translation](https://indike.org/pramana/in.astro.siddhanta.early.suryasiddhanta.4) describes half-duration and repeated latitude refinements. [SS II.31–33 and II.56–58](https://indike.org/pramana/in.astro.siddhanta.early.suryasiddhanta.2) provides the jyā/interpolation and lunar latitude context. These are electronic witnesses; no fresh manuscript collation is claimed.
* [NASA March 2026 total lunar eclipse](https://eclipse.gsfc.nasa.gov/LEplot/LEplot2001/LE2026Mar03T.pdf), [NASA August 2026 partial lunar eclipse](https://eclipse.gsfc.nasa.gov/LEplot/LEplot2001/LE2026Aug28P.pdf), predictions by Fred Espenak, NASA's GSFC. NASA data are external reference predictions.
* Results: `SS_IV_CONTACT_TRACE_2026.json`; the source structured trace logs `eclipse.iv_iteration`, phase roots and sampled-contact search limitations. The previous 2026 trace and exact numerical bug fixes remain in `STRUCTURED_TRACE_AUDIT_2026.md`.

```sh
PYTHONPATH=optimized python benchmarks/ss-iv-contact-trace-2026.py \
  --log /tmp/ss-iv-contact-trace-2026.jsonl > /tmp/ss-iv-contact-results-2026.json
PYTHONPATH=optimized python -m unittest discover -s tests -p 'test_ss_iv_contact_trace_2026.py'
```

The log file must not already exist. Detailed logs contain derived event times and angles and should be handled accordingly. Open questions remain the source/modern time and frame mapping, source versus NASA disk/shadow conventions, true Sun–Moon phase propagation, and independently measured geocentric observations. The trace does not establish a unique permissible fixed-constant correction.
