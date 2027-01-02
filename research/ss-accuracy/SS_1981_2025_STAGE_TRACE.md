# 1981 and 2025 lunar eclipses: phase, latitude and shadow stage trace

Status: the discrepancies are **not resolved**. This is a source-model comparison, not an independently calibrated physical prediction. The source remains initialized at its existing nominal Kali epoch; no SS constant, default baseline, or planetary phase was altered. Swiss positions and published eclipse radii are external reference-model outputs, never substituted into the production SS workflow.

## Independent evidence and source basis

* The Royal Astronomical Society of Canada's December 1981 newsletter reproduces [Peter Preston's photograph of the 16–17 July 1981 partial eclipse](https://www.rasc.ca/sites/default/files/publications/nn-1981-12.pdf#page=1). It independently supports occurrence and partial appearance; the caption supplies no exact exposure time, so it is not an independent contact-timing measurement.
* [Hays's original 2025 observing report](https://alpo-astronomy.org/content/Eclipse/Reports/2026-08-28/ALPO_Lunar_Eclipse_Report_Robert_H_Hays_Jr_2025-03-14.pdf) records the four umbral contacts and totality. It does not give contact, visual-edge or clock uncertainty.
* The SS source used here includes IV.1–5 for corrected lunar and shadow diameters, [IV.10–12](https://indike.org/pramana/in.astro.siddhanta.early.suryasiddhanta.4.12) for latitude and the contact chord, and [IV.14–15](https://indike.org/pramana/in.astro.siddhanta.early.suryasiddhanta.4.14) for motion toward contacts, in the received text and Burgess's explanatory translation. These checks do not authenticate every SS commentary or uniquely fix a physical reference frame.

## Model stages

The Swiss reference uses file-backed Swiss Ephemeris 2.10.03 with the prior declared ecliptic/clock flags and Lahiri sidereal settings; the SS `R94_NOMINAL_JD` is compared numerically with UT under an explicit, unverified clock hypothesis. No star identifications are compared. Positive latitude is north; all angles in this table are arcminutes except phase-time differences. **Each model's own opposition occurs at a different instant**; the cross-model latitude differences there are a diagnostic comparison, not simultaneous measurements.

| Stage | 17 July 1981 | 14 March 2025 |
|---|---:|---:|
| SS opposition minus Swiss opposition | −46.10 min | −69.60 min |
| SS lunar latitude at SS opposition | +55.21′ | +36.77′ |
| Swiss lunar latitude at Swiss opposition | +39.55′ | +19.13′ |
| Difference between those own-opposition latitudes | +15.65′ | +17.64′ |
| SS umbral radius, near reference maximum | 39.69′ | 37.69′ |
| Published reference umbral radius | 40.84′ | 39.42′ |
| SS minus published radius | −1.16′ | −1.73′ |

Published radii are not independently measured radii: [1981 EclipseWise](https://www.eclipsewise.com/lunar/LEprime/1901-2000/LE1981Jul17Pprime.html) uses DE405 and the Danjon shadow rule, while [2025 EclipseWise](https://eclipsewise.com/lunar/LEprime/2001-2100/LE2025Mar14Tprime.html) uses DE430 and the Herald/Sinnott rule. The SS radii are evaluated at Swiss's reference maximum, within a few seconds of those published maxima. Different terrestrial atmosphere, limb, solar distance, and projection conventions prevent assigning the entire difference to an SS coding error. The published 1981 partial U1–U4 interval is 163 min 14.6 s; it is a calculated reference, not the timestamp of the RASC photo.

At Swiss's calculated maximum, source versus Swiss-referenced **planar separation**, evaluated with the same source threshold, can be decomposed by the two-order component diagnostic in `SS_ECLIPSE_COMPONENT_ISOLATION.md`. For 1981 the phase and latitude diagnostic terms are approximately +6.95′ and +12.90′; for 2025 they are +17.65′ and +11.86′. They share interaction by averaging substitution orders, are not independent measured parameter errors, and depend on the common-plane/clock hypothesis. Source shadow thresholds are not replaced in this decomposition. The 2025 observed contact-time breakdown and its uncertainties are documented in that earlier report.

## Source-window and fixed-latitude sensitivity

The opt-in bounded source window evaluates the original SS source geometry, with no reference input. Both source daily-motion choices were tested with a one-minute sampling grid:

| Event and source motion | Source outer duration | Source inner/total contacts |
|---|---:|---|
|1981 derivative | 4.97 min | None sampled |
|1981 II.47–49 option | 2.47 min | None sampled |
|2025 derivative | 159.59 min | None sampled |
|2025 II.47–49 option | 159.46 min | None sampled |

The 1981 derivative minimum is only 0.0134′ inside the source outer boundary; it is a shallow, model-dependent numerical overlap, not an accuracy certificate. The actual 1981 partial appearance is supported by the independent photograph, but its exposure time is unknown. The 2025 visual observer recorded totality; neither source motion option reproduces it. Sampled windows can miss tangencies or additional minima and are not global absence proofs.

As a **counterfactual sensitivity only**, keep the SS source rate and SS source radii at its opposition and apply the existing IV.12 *fixed-latitude chord* to the Swiss model latitude at the Swiss opposition. This uses reference outputs from another instant; it is not a historical observation, fitted initialization, source prediction, correction or promotion into the engine. For 1981 the source's own fixed-latitude chord has no outer solution, whereas the reference-latitude value gives about 157.13 minutes. For 2025 it gives about 207.67 minutes outer and 51.73 minutes inner, whereas the unmodified source fixed-latitude result has about 159.59 minutes outer and no inner solution. These controlled examples indicate strong latitude sensitivity under a simplified geometry; they do not prove latitude is the sole root cause or justify modifying the node, amplitude or epoch. The moving-latitude search and observed physical eclipse are different calculations.

## Verified boundary fix

The new opt-in `SS_LUNAR_OFF_SYZYGY_V1` classifier formerly used `separation <= outer` to label `OVERLAP_AT_OPPOSITION`, conflating exact external tangency with interior overlap. It now returns `TANGENT_AT_OPPOSITION` for exact equality and `OVERLAP_AT_OPPOSITION` only for strictly smaller separation, matching the explicit contact distinction in the existing source magnitude logic. A targeted synthetic boundary test verifies this; it does not change either 1981 or 2025 result, legacy routing, constants or baseline. No source-model accuracy error has yet been proven and fixed for these two eclipses.

## Reproduction and scope

The companion JSON contains both event states, both source window modes, published comparison radii, and conditional sensitivities. The benchmark obtains input events by date and rejects duplicates. The trace was reproduced identically with all input rows reversed. Run with Swiss Ephemeris 2.10.03 and checksummed ephemeris data documented in `SS_KALI_MANDA_CENTURY_WINDOWS.md`:

```sh
PYTHONPATH=optimized python benchmarks/eclipse_1981_2025_trace.py \
 --library /path/libswisseph.so --ephe-dir /path/ephe \
 --events research/ss-accuracy/SS_LUNAR_ECLIPSES_1500_2026.csv \
 --output /tmp/two-event.json --log /tmp/two-event.log --debug
PYTHONPATH=optimized python -m unittest discover -s tests -p 'test_eclipse_1981_2025_trace.py'
PYTHONPATH=optimized python -m unittest discover -s tests -p 'test_lunar_off_syzygy.py'
```

The next meaningful evidence would be independent time-stamped eclipse images or contacts with clock and visual-edge uncertainty, plus an externally justified common ecliptic plane. A reference-latitude substitution is a sensitivity test, not such a validation.
