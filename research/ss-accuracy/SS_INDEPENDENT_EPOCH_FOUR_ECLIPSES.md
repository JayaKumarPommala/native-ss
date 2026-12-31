# Independent measured epoch: four-eclipse attempt

**Status: BLOCKED — no independently measured four-eclipse validation.** A genuine 8 November 2022 observing report was available, but it does not supply enough information to initialize the requested geocentric SS state. The new measured-epoch gate refuses to convert its lunar crater timings into a fabricated whole-Moon contact or an unstated Sun–Moon position. No measured-state holdout was run. A separate NASA-model-reference control was rerun for all four events and is reported below as such.

The source [SS I.53–58](https://indike.org/pramana/in.astro.siddhanta.early.suryasiddhanta.1) supports mean calculations from a chosen epoch, [III.9–20](https://indike.org/pramana/in.astro.siddhanta.early.suryasiddhanta.3) discusses ayana and gnomon/shadow procedures, and [XIII.19–24](https://indike.org/pramana/in.astro.siddhanta.early.suryasiddhanta.13) describes instruments for determining time. [SS II.57 and Raṅganātha](https://indike.org/pramana/in.astro.siddhanta.early.suryasiddhanta!ranganatha.2.57) give the source lunar-latitude/node relationship. An observation-initialized software state is an engineering use of these source rules, not a claim that this exact API and inversion are prescribed verbatim by the text.

## Actual measured evidence and why it cannot initialize this run

The [2022 David Teske report](https://alpo-astronomy.org/content/Eclipse/Reports/2022-11-08/Crater_Timings_Teske.pdf) contains 24 observed lunar crater entries and seven exits into or out of the umbral shadow. Its [transcribed measured-only register](MEASURED_CRATER_2022_TESKE.json) preserves the observed values separately from printed predictions. These are genuine feature-crossing observations; the report gives UT labels but does not state UT1 versus UTC or quantified time uncertainties.

Crater crossings are not Moon-limb U1/U4 contacts. The report does not directly provide a same-frame geocentric Sun–Moon longitude difference, signed lunar latitude, independently established branch, compatible solar latitude and time/angle error bounds. Reducing crater observations would require independently established surface-feature projection, Moon orientation, shadow geometry and error model. No missing quantity was borrowed from NASA or guessed and labelled as measured. No observer location is injected into the source prediction.

## Measured-epoch API gate

`SS_MEASURED_EPOCH_V1 / predict_from_measured_epoch` accepts either a crater-timing evidence record or a caller-declared complete geocentric relative-state record. The latter must include the V2 guarded anchor, same-time and same-frame solar evidence, observation uncertainties and separately documented branch source; windows must follow the anchor. NASA ephemeris and synthetic states cannot be labelled as measured by passing their actual `input_kind`. The service can check declared fields and the necessary solar-zero condition, but **cannot authenticate a source's truth or independence from its label/URL**, and it **does not propagate input uncertainty**. A `COMPUTED` result is conditional, not certified measured accuracy.

The [runnable crater request](../../examples/ss_crater_evidence_blocked_request.json) returns `BLOCKED_INCOMPLETE_MEASURED_STATE`, with no initialized state and no events. There is no automatic NASA fallback. The earlier [independent measured evidence and branch report](SS_MEASURED_EVIDENCE_BRANCH_AUDIT.md) documents the retrieved timings and NASA reference branch. A measured relative state must be provided with documented provenance and reviewed before the four-event claim can be made.

## Separate NASA-reference control, not measured validation

To satisfy the comparison component without mislabelling its input, the existing guarded 2023 NASA-modeled anchor was rerun separately. The 2023 reference plane is Sun-aligned by construction, not a verified historical SS ecliptic; the 2023 branch comes from the NASA Saros reference, not the 2022 observations. NASA dates select the four windows. Source nominal time is assumed UT-like, and output minima are bounded. NASA-derived anchor and later NASA results are related computed products.

| Event | NASA type | SS reference-initialized bounded result | SS opposition − NASA |
|---|---|---|---:|
| 2024-09-18 | PARTIAL | PARTIAL_OR_CONTAINED_OVERLAP | +35.97 min |
| 2025-03-14 | TOTAL | TOTAL_UMBRAL_OVERLAP | -73.12 min |
| 2025-09-07 | TOTAL | TOTAL_UMBRAL_OVERLAP | -1.07 min |
| 2026-08-28 | PARTIAL | PARTIAL_OR_CONTAINED_OVERLAP | -58.89 min |

The four categories agree under this reference-only pilot; the time differences remain. These are not four independently measured holdouts. The gate counts **zero measured-anchor holdouts**, and does not certify the SS epoch, plane or observational uncertainty.

NASA eclipse sheets: [2024 Sep 18](https://eclipse.gsfc.nasa.gov/LEplot/LEplot2001/LE2024Sep18P.pdf), [2025 Mar 14](https://eclipse.gsfc.nasa.gov/LEplot/LEplot2001/LE2025Mar14T.pdf), [2025 Sep 07](https://eclipse.gsfc.nasa.gov/LEplot/LEplot2001/LE2025Sep07T.pdf), [2026 Aug 28](https://eclipse.gsfc.nasa.gov/LEplot/LEplot2001/LE2026Aug28P.pdf).

## Reproduce and input requirements

```sh
PYTHONPATH=optimized python benchmarks/ss-independent-epoch-four-eclipses.py \
  --measurement-log /tmp/ss-independent-measurement-new.jsonl \
  --reference-log /tmp/ss-independent-reference-new.jsonl
PYTHONPATH=optimized python -m unittest discover -s tests -p 'test_ss_independent_epoch_four.py'
```

The [JSON result](SS_INDEPENDENT_EPOCH_FOUR_ECLIPSES.json) retains the blocked measured path and separate NASA-model control. To complete the requested validation, supply or retrieve an earlier directly measured, reviewable geocentric relative-state observation with common-frame and time details, signed latitude and direction, independent branch evidence and uncertainty bounds. At present the code records but does not propagate such uncertainties. No SS constants, Kali baseline or bījas were changed; no event was fitted to NASA.
