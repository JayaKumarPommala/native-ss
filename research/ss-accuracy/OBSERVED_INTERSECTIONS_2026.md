# Relative-state initialization for SS eclipse intersections

The workflow `SS_OBSERVED_INTERSECTIONS_V1` uses an explicitly attributed geocentric Moon-minus-Sun longitude, lunar latitude and ascending/descending latitude branch to initialize the existing source-model state. It requires no observer location. The anchor's longitude and latitude must refer to the same ecliptic and time convention as the requested model; the workflow cannot verify that an external record meets this condition.

The existing R94 Sun remains the reference. The observed relative longitude supplies the lunar true longitude in that same source-model frame. The existing R94 manda rule is inverted for mean lunar longitude. The selected SS jyā table is inverted using the supplied signed latitude and orbital branch to recover the node. The differences from the original mean Moon and node are explicit **state offsets**, not changes to the SS apsis, revolution counts, inclination or disk constants. All later evolution uses the existing rates.

The source basis for the components is [SS I.68 and II.57](https://vishvasa.github.io/jyotiSham/observation/history/hindu/sUrya-siddhAntaH/sarva-prastutiH/02/), the [Chapter IV eclipse constructions](https://vishvasa.github.io/jyotiSham/observation/history/hindu/sUrya-siddhAntaH/sarva-prastutiH/04/) and the [Chapter XIII instrument discussion](https://vishvasa.github.io/jyotiSham/observation/history/hindu/sUrya-siddhAntaH/sarva-prastutiH/13/). Solving the existing equations backward and resetting the runtime state is an engineering reconstruction. These passages do not establish that this exact algorithm was historically prescribed. It must not be described as a newly authenticated SS verse.

The `lunar_eclipse_anchor` operation additionally inverts IV.12–13 to derive signed lunar latitude from a supplied first umbral contact, middle time, lunar and shadow diameters and relative angular rate. Hemisphere and ascending/descending branch must be independently supplied. Negative radicands and latitudes outside 270′ are rejected. This is a constant-radius, constant-rate planar inversion and does not make predicted contacts into measurements.

`input_kind` distinguishes `MEASURED`, `EPHEMERIS_REFERENCE` and `SYNTHETIC`. A nonempty source is required. The reference cases below are **Swiss-computed states**, not dated historical measurements. Their source is external to SS and used only to test the approach, not to establish SS textual authority. No fitted constants are introduced.

## Reference experiment and holdouts

Swiss Ephemeris 2.10.03, Swiss files, geocentric true position and no nutation were used as reference. Each anchor was selected before its solar-candidate window, with no input from that later candidate. Disk dimensions, lunar 270′ maximum and source rates remained unchanged.

| Input state used to initialize | Derived Moon phase / node offsets | Later March solar candidate | Later September solar candidate |
| --- | ---: | --- | --- |
| Jan 5 | +1.291° / −0.449° | Not excluded at conjunction; clearance −4.19′ | Not excluded at conjunction; clearance −9.60′ |
| Mar 3 lunar-eclipse reference | −0.173° / −4.685° | Excluded at conjunction; clearance +15.21′ | Not tested with this anchor |
| Aug 28 lunar-eclipse reference | −0.473° / −5.140° | Not tested with this anchor | Excluded at conjunction; clearance +12.03′ |

The source maximum-latitude parallax bound and disk sizes were recomputed for each minute within three hours either side of the two short-horizon solar candidates. The minimum sampled clearances were +7.80′ and +4.45′. A positive sampled bound is encouraging, but the intervals and source approximation do not certify all times, a full three-dimensional shadow/Earth intersection, or visibility. These are therefore **conditional short-horizon screen results**, not two globally resolved solar eclipses.

An additional reverse test uses NASA's published predicted umbral contact and greatest-eclipse times, SS-calculated disk dimensions and relative daily motion, and Swiss-computed relative elongation and branch. The IV.12–13 inversion derives −22.399′ for March 3 and +26.328′ for August 28. Propagated to the subsequent solar candidates, the SS source-bound clearances at conjunction are +16.09′ and +10.71′. Minute samples in a three-hour window remain above the source bound by +8.67′ and +3.10′. NASA's contact times are model predictions, not measurements, and the Swiss branch and elongation are model inputs. Thus this is an inverse consistency experiment, not independent observational validation.

The March anchor produces total Moon–umbra overlap at its nearby modeled opposition. The August anchor produces partial/contained overlap. Those lunar eclipses supplied the reference state, so their classifications are **not independent validation**. The January anchor is an earlier shared anchor: when propagated, it leaves both solar candidates unexcluded and classifies the August lunar opposition as total. Thus this method does not establish a durable year-long accuracy fix.

The January 1 Swiss reference latitude was +302.95′. The source rule permits at most 270′, so it cannot be inverted by this model; the operation reports `INCOMPATIBLE_OBSERVATION` rather than clipping it or changing the constant. The orbital branch and input uncertainty also affect the inverse near the maximum.

## Reproduction

The JSON examples `examples/ss_reference_intersections_march_2026.json`, `examples/ss_reference_intersections_september_2026.json` and `examples/ss_lunar_contact_inverse_march_2026.json` are explicitly marked as ephemeris-reference data. Replace them with independently documented, frame-compatible measurements to perform an observational test. Preserve provenance and distinguish calibration from holdout events.

Run `PYTHONPATH=optimized python -m unittest discover -s tests -p 'test_observed_intersections.py'`. For the external comparison, run `PYTHONPATH=optimized python benchmarks/ss-observed-intersections-2026.py --ephe-path /path/to/swiss-files`. The benchmark rejects a Swiss fallback backend. Baseline paths and SS constants are unchanged.
