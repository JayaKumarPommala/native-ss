# Independent eclipse observation source search

**Result: no complete independent measured initialization located.** The four-eclipse independent validation remains blocked. This record preserves the reasons so that the same source candidates are not repeatedly presented as complete measured states.

## Source candidates

1. [Teske, 2022 November 8 crater timings](https://alpo-astronomy.org/content/Eclipse/Reports/2022-11-08/Crater_Timings_Teske.pdf): actual timed shadow crossings of lunar features, with observing equipment and UT labels. The report does not specify clock uncertainty or UTC versus UT1; feature crossings are not whole-Moon contacts. Its measurements do not directly provide a contemporaneous Sun–Moon longitude difference, signed geocentric lunar latitude, or an independent node branch. A defensible reduction needs the lunar-feature projection, lunar orientation, shadow model and uncertainty budget. The existing [measured-only transcription](MEASURED_CRATER_2022_TESKE.json) must not be confused with the report's printed predictions.
2. [2014 Colombia eclipse study](https://astronomia.unam.mx/journals/rmxaa/article/view/10.22201.ia.01851101p.2021.57.01.03) reports an observing campaign with CCD images and Moon-altitude measurements. Its published data do not establish the complete simultaneous geocentric Sun–Moon state, node branch and uncertainty required by this initializer. Its stated P1 04:53:37 UT and U2 07:06:47 UT coincide exactly with the [NASA 2014 prediction](https://eclipse.gsfc.nasa.gov/OH/OHfigures/OH2014-Fig01.pdf); this coincidence does not by itself prove copying, but independence of those event times is not established. The measurements are useful evidence of the event, not a certified independent geocentric anchor.
3. [Prairie View Solar Observatory, May 2022 photographs](https://www.pvamu.edu/pvso/cosmic-corner/total-lunar-eclipse-1/): independent eclipse imagery, but the stated 02:27:53 UT first contact exactly matches the [NASA May 2022 predicted contact](https://eclipse.gsfc.nasa.gov/LEplot/LEplot2001/LE2022May16T.pdf). The provenance of that timestamp as an independent measurement is not demonstrated; the source does not provide the required full state or uncertainty.

An image sequence or a single contact cannot by itself determine every required quantity: geocentric signed latitude and longitude phase require a defined celestial plane and common epoch, and the branch requires a resolved direction or independent evidence. An eclipse maximum or a crater crossing cannot be substituted for the longitude-opposition instant without a documented reduction. Observer-dependent measurements would require documented reduction to a common geocentric frame; no observer location is used in the prediction.

## Re-run of the existing gate and comparison

`PYTHONPATH=optimized python benchmarks/ss-independent-epoch-four-eclipses.py --measurement-log /tmp/ss-measured-search.jsonl --reference-log /tmp/ss-reference-search.jsonl` returned `BLOCKED_INCOMPLETE_MEASURED_STATE`, zero measured-anchor holdouts, and the separate 2023 NASA-model-initialized four-event control. The latter uses an assumed Sun-aligned plane and 0.05 arcminute engineering bound, not an authenticated SS frame or measured uncertainty. NASA selected the four event windows, so this is not a blind survey. Nominal source-clock values are assumed UT-like and uncertainty propagation is not implemented.

| NASA event | NASA class | SS conditional reference-initialized class | SS opposition minus NASA |
| --- | --- | --- | ---: |
| 2024-09-18 | Partial | Partial or contained overlap | +35.97 min |
| 2025-03-14 | Total | Total umbral overlap | −73.12 min |
| 2025-09-07 | Total | Total umbral overlap | −1.07 min |
| 2026-08-28 | Partial | Partial or contained overlap | −58.89 min |

These are opposition differences, not contact residuals. The four type matches are conditional and are not independent measured validation. Three measured-epoch gate tests passed on the re-run. SS constants and the Kali baseline were not modified.

## Required evidence for completion

Retrieve a dated, reviewable pre-2024 measured or observation-derived same-frame Sun–Moon angular state with signed lunar latitude, independent branch or a documented signed crossing, clock and angular uncertainties, reduction provenance, and compatible solar latitude. Alternatively obtain primary timed images/measurements and calibration metadata sufficient for an independently reviewed reduction, including a documented treatment of shadow shape and lunar-feature projection where necessary. The present workflow records supplied uncertainties but does **not** propagate them into eclipse predictions; that must be implemented and validated before claiming uncertainty-aware accuracy.
