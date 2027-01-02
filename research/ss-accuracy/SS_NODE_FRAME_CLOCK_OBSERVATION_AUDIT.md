# SS node, reference frame, clock and observed eclipse audit

## Result and scope

The node-branch, common-longitude-zero and Swiss time-scale checks below are reproducible and consistent for the four 2025–2026 lunar eclipses examined. They do **not** establish that the SS and Swiss ecliptic planes are physically identical, prove the historical SS-to-UT conversion, or resolve the eclipse discrepancies. No engine implementation bug was verified, so no baseline or SS constant was changed. Swiss is an external reference and is not used to initialize the SS engine.

## Textual basis and branch

SS II.6 and Burgess's discussion describe Rāhu as the ascending node and relate the north/south signs of latitude to the two halves of the orbit: [SS II translation and commentary](https://indike.org/pramana/in.astro.siddhanta.early.suryasiddhanta~en-burgess.2). [SS II.56–58](https://indike.org/pramana/in.astro.siddhanta.early.suryasiddhanta.2.56-58) distinguishes the longitude of a body from its node and says that the Moon's vikṣepa uses the radius as divisor. II.56's stated planetary node corrections do not list the Moon; this audit does not assume such a correction for it. These references support the definitions tested, not complete manuscript collation.

For each event the program independently brackets a zero in Swiss geocentric lunar latitude within ±2 days and checks its direction. The four crossings are descending, ascending, descending and ascending respectively; at the crossing the Swiss Moon is approximately 180°, 0°, 180°, 0° from the Swiss **true ascending node**, matching those branch labels. This confirms the Swiss side's convention and the executable sign test, not an independent physical authentication of the SS ecliptic.

| Lunar eclipse | SS pāta − Swiss mean node | SS pāta − Swiss true node | Swiss true − mean node | Nearby Swiss latitude crossing |
|---|---:|---:|---:|---|
|2025-03-14|+3.950°|+4.232°|−0.282°|Descending|
|2025-09-07|+3.951°|+3.891°|+0.060°|Ascending|
|2026-03-03|+3.952°|+3.883°|+0.069°|Descending|
|2026-08-28|+3.954°|+3.619°|+0.335°|Ascending|

Both columns compare to the ascending-node convention under an assumed common physical plane and same instant. The Swiss true node is a model-derived osculating quantity, not an independently measured position. It is not justified to substitute it for SS pāta as a source rule. Switching Swiss mean to true node does not eliminate the mismatch in these cases.

## Reference plane and time

Using the same Swiss ecliptic plane, each event was evaluated in tropical and Lahiri sidereal longitudes. Subtracting Moon minus node cancels their shared longitude-zero rotation to better than 10⁻⁸ degrees in the test; Swiss ecliptic latitude is unchanged to numerical precision. That does not establish alignment of the traditional SS ecliptic with Swiss's ecliptic of date. In particular it is not a test of physical plane tilt or proof that the SS reference origin is Lahiri.

The existing `R94_NOMINAL_JD` epoch is explicitly `588465.5 − (75°46′/360°)` days: the longitude term is **18,184 seconds (5 h 03 m 04 s)**. Thus applying that same meridian shift a second time to this declared mapping is a double count. The expression by itself is not a validated historical mapping from SS civil/apparent time to UT1 or UTC, and choosing it does not prove Kali 0. Do not automatically remove or apply further time shifts without a separately documented conversion.

For the four events Swiss's modeled ΔT = TT−UT is approximately 68.8–69.0 seconds; the harness checked that its UT calculation and its TT calculation at UT+ΔT agree for lunar longitude to displayed precision. ΔT is **not** UTC−UT1, nor a derivation of the SS clock. It cannot be subtracted again from `swe_calc_ut`. Earlier dates carry model and Earth-rotation uncertainty; comparisons near 3102 BCE are substantially less certain.

## Independent observations

[Robert H. Hays Jr.'s 2025-03-14 ALPO observing form, page 1](https://alpo-astronomy.org/content/Eclipse/Reports/2026-08-28/ALPO_Lunar_Eclipse_Report_Robert_H_Hays_Jr_2025-03-14.pdf) visibly records the following UT contact times. His report does not state the contact uncertainty, clock calibration or detailed methodology. Seconds in the table are transcription resolution, not a claimed accuracy. Source dates are **nominal UT-like** and are compared to the report only under the stated clock assumption.

| Contact | Hays reported UT | Source IV-window result, derivative motions | Source minus reported |
|---|---|---|---:|
|U1|05:09:15|04:31:49|−37.43 min|
|U2|06:26:05|No inner contact detected|—|
|U3|07:31:35|No inner contact detected|—|
|U4|08:47:50|07:11:25|−96.42 min|

The source IV window is ±15 ghaṭikās around source opposition, sampled in 5-minute steps. It finds minimum separation 36.64′ against a 22.70′ inner threshold. In the opt-in SS II.47–49 daily-motion mode, U1 is −37.36 minutes and U4 −96.48 minutes; no inner contacts are detected and the inner threshold is 22.68′. A sampled window can miss an off-grid tangency or a different extremum. These modes do not make this observed total eclipse total in the tested reconstruction, and no uncertainty has been claimed for the observer's visual contact times.

The [Orwell Astronomical Society report](https://www.oasi.org.uk/archive/observations/20260828_LE/20260828_LE.php) describes the 2026-08-28 partial eclipse and an image around 04:00 UT. At exactly 04:00 UT the unanchored SS planar screen gives total overlap (separation 18.76′, inner threshold 24.28′). This is only a conditional, approximate-time classification comparison, not a timing or contact measurement. The unanchored source model's discrepancy persists; it cannot be attributed solely to a 180° node branch, a shared zodiac zero or an unapplied Swiss TT conversion by these tests.

## Execution and tests

The diagnostic uses unchanged source modules, Swiss Ephemeris 2.10.03 and the file-backed data documented in `SS_KALI_MANDA_CENTURY_WINDOWS.md`. From the repository root:

```sh
PYTHONPATH=optimized python benchmarks/reconcile_node_clock.py \
  --library /path/libswisseph.so --ephe-dir /path/ephe \
  --events research/ss-accuracy/SS_LUNAR_ECLIPSES_1500_2026.csv \
  --output /tmp/node-frame-clock.json --log /tmp/node-frame-clock.log --debug
PYTHONPATH=optimized python -m unittest discover -s tests -p 'test_node_clock_reconcile.py'
```

The JSON contains the four event states, crossings, both contact-motion modes, ΔT and longitude-zero invariance checks; DEBUG logging records each comparison. New tests check longitude-zero cancellation, ascending/descending signs, the single declared epoch longitude term and event selection. The previously added parameter and observation tests remain applicable. There is no claim of complete physical frame reconciliation or independent astronomical certification.
