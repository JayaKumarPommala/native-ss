# Source lunar workflow: II.47–49 and IV.14–15 readings

## Status

The remaining 2026 phase and shadow discrepancies are **open**. The opt-in source lunar workflow now connects two previously benchmark-only readings: the II.47–49 tabular luminary daily-motion method and the IV.14–15 fixed-daily-motion lunar/node latitude propagation. The two can be selected separately. Existing defaults remain centered-derivative motion and recomputed positions, with the same returned structure. SS constants, phase/epoch initialization, baseline files and observer-free scope remain unchanged. No Swiss Ephemeris or NASA reference state is used in the native source runs.

NASA's 2026 sheets give model predictions, not measured contacts. Source times are on the nominal R94 axis and treated as UT-like only for this comparison; the mapping has not been independently certified.

## What was connected

The source's `luminary_motion.luminary_traditional_motion` reuses the selected jyā witness, luminary manda anomaly and epicycle and the same II.47–49 tabular difference arithmetic already tested in `planet_trace`. Lunar mean anomaly motion subtracts lunar mandocca daily motion, as in the [SS II.47 passage and Raṅganātha commentary](https://indike.org/pramana/in.astro.siddhanta.early.suryasiddhanta!ranganatha.2.47). The active opt-in workflow applies the resulting Sun and Moon daily motions to both IV.1–5 apparent disks/shadow and the relative speed and lunar propagation. The node's existing retrograde rate advances in the opposite direction at signed contact offsets, and the explicitly selected latitude jyā witness is retained. Raṅganātha's [IV.15 reading](https://indike.org/pramana/in.astro.siddhanta.early.suryasiddhanta!ranganatha.4.15) describes the opposite node correction and separate iterations.

These choices do **not** modify the phase root; the R94 source still computes the mean phases and Sun/Moon manda longitudes through its existing phase routine. The source routines are alternative computational readings and have not been authenticated against every manuscript or commentary. The witness is mandatory for the II.47–49 option.

Example Python call (no observer):

```python
from ss_accuracy import r94_workflows as r
result = r.eclipse_pipeline(
    '2461101', '2461105', r.AXIS, kind='lunar',
    latitude_witness='UNVE_R94_DECLARED',
    manda_witness='UNVE_R94_DECLARED',
    lunar_motion_mode='SS_II_47_49',
    lunar_latitude_mode='SS_IV_FIXED_MOTION',
)
```

The source event records `source_readings` when a nondefault reading is chosen. `ss.eclipse.lunar` DEBUG logging records syzygy, modes, source rates, latitude, disks and classification. The benchmark `--debug` output includes these events and contact labels; don't enable detailed logs where event time or positions are sensitive.

## Native Kali 2026 comparison

Source contacts are nominal UT-like labels. NASA's [March](https://eclipse.gsfc.nasa.gov/LEplot/LEplot2001/LE2026Mar03T.pdf) and [August](https://eclipse.gsfc.nasa.gov/LEplot/LEplot2001/LE2026Aug28P.pdf) values are its predicted UT contacts.

| Date | Selected source opposition vs NASA ecliptic conjunction | Source U1 | Source U2–U3 | Source U4 | NASA |
|---|---:|---|---|---|---|
| March 3 | −19m 33s | 09:26:19 | 10:29:09–12:07:31 | 13:10:21 | Total; 09:50:00, 11:04:26–12:02:45, 13:17:10 |
| August 28 | −55m 17s | 01:30:27 | 02:33:36–04:11:25 | 05:14:35 | Partial; U1 02:33:48, U4 05:51:55 |

Opposition times are the same as the default source workflow. The new contact labels differ from the default by at most one second on these samples; the August source still predicts totality at its own opposition. Its selected source inner-containment threshold `(umbra diameter − lunar diameter)/2` is 24.279820′ versus 24.279676′ in the default source reading. This is a source-at-source-opposition comparison; it should not be confused with NASA's axis and radii at NASA's different greatest-eclipse instant. Both calculations use the same mean-phase and manda root, so this result cannot establish the physical origin of the phase discrepancy.

The earlier NASA-March-reference-initialized experiment remains a separate diagnostic: it showed an August opposition lead of 36.15 minutes and a short March totality. It is not a Kali 0 prediction and is not silently blended into the native results above. `SS_IV_FIXED_MOTION_2026.md` records that experiment.

## Limitations and outstanding items

* The implementation still screens IV.10–11 overlap at source opposition and records non-overlap there separately. That is not a proof of no contact throughout the whole event window. The fixed-point algorithm may return `NO_SEED`; off-grid tangencies and arbitrary-time global existence remain unproven.
* Shadow and disk disagreement is sensitive to source sūcī/taper, geometry, and NASA's Danjon umbra convention. It is not evidence that a specific source constant should be adjusted, nor proof that changing a contact method would remove the disagreement.
* Source frame and time-reference mapping, the alternating Sun–Moon phase differences, complete source/commentary collation, and independent observations remain open. The repository having a rule binding is not authentication of every reading. No unverified term or non-SS physical correction was added.
* Chapter V solar parallax and observer-dependent IV diagram orientation are not lunar geocentric shadow corrections and were not inserted into this observer-free path.

## Reproduce

```sh
PYTHONPATH=optimized python benchmarks/ss-lunar-workflow-readings-2026.py --debug \
  > /tmp/ss-lunar-workflow-readings.json 2> /tmp/ss-lunar-workflow-readings.log
PYTHONPATH=optimized python -m unittest discover -s tests -p 'test_lunar_source_readings.py'
```

Machine-readable snapshot: `SS_LUNAR_WORKFLOW_READINGS_2026.json`. The API call accepts the same keyword arguments through `r94_workflows.eclipse_pipeline`; the source event and source streams retain their existing status and limitations.
