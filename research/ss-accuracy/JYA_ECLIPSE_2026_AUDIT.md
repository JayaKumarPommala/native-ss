# Lunar jyā in the eclipse workflow

## Source and implementation

[Sūrya Siddhānta I.68](https://vishvasa.github.io/jyotiSham/observation/history/hindu/sUrya-siddhAntaH/sarva-prastutiH/01/) supplies the 270-arcminute lunar maximum and [II.57](https://vishvasa.github.io/jyotiSham/observation/history/hindu/sUrya-siddhAntaH/sarva-prastutiH/02/) applies jyā with trijyā for the Moon. [IV.10–15](https://vishvasa.github.io/jyotiSham/observation/history/hindu/sUrya-siddhAntaH/sarva-prastutiH/04/) addresses overlap and contacts. [V.9–13](https://vishvasa.github.io/jyotiSham/observation/history/hindu/sUrya-siddhAntaH/sarva-prastutiH/05/) addresses apparent conjunction and signed latitude parallax.

The recovered continuous eclipse workflow used a continuous sine for lunar latitude even when a jyā witness was selected. Solar apparent conjunction, solar contact iterations, lunar contact calculations and source projection now use one witness-aware latitude function. Existing calls with no witness retain the continuous result and response shape. The `SS_RECEIVED_JYA` core profile defaults to `V4_DECLARED`; a core may explicitly choose `V4_DECLARED` or `UNVE_R94_DECLARED` through `latitude_witness`. The R94 `eclipse_pipeline` and `parallax_rule` operators accept the same optional keyword. This choice changes lunar latitude only; R94's luminary longitudes and observer geometry remain continuous reconstructions.

## Four conjunctions and Swiss comparison

The following uses R94 continuous longitude phases with `UNVE_R94_DECLARED` latitude jyā, at the previously screened SS conjunction instants. Swiss Ephemeris 2.10.3.2 uses geocentric true-position ecliptic-of-date values, no nutation, and Swiss ephemeris files. Angles relative to the Sun cancel a common longitude zero rotation; SS and Swiss mean nodes remain distinct models.

| UT in 2026 | SS latitude | Swiss latitude | SS minus Swiss mean node relative to Sun |
| --- | ---: | ---: | ---: |
| Feb 17 12:00:17 | −69.536′ | −55.733′ | +4.097° |
| Mar 19 01:27:35 | +75.817′ | +105.477′ | +4.051° |
| Aug 12 17:53:28 | +69.089′ | +52.855′ | +4.554° |
| Sep 11 03:04:08 | −70.142′ | −99.697′ | +4.600° |

The mean-node comparison is not the earlier instantaneous true-node comparison. The continuous R94 longitude model is not the independently tabulated longitude model. Those distinctions account for differences between diagnostic tables.

At 54° N, 125° E for the March candidate and 48° S, 110° E for the September candidate, the recovered local source procedure still returns partial overlap with either explicit witness. The estimated overlap is 5.02′ and 9.00′ respectively. Both cases retain `actual_visibility_status: UNKNOWN`. They do not certify a globally visible eclipse or a complete horizon search. [NASA's 2026 eclipse catalogue](https://eclipse.gsfc.nasa.gov/OH/OH2026.html) lists solar eclipses on February 17 and August 12, with none on March 19 or September 11.

The small jyā correction does not resolve the lunar latitude or node–Sun discrepancy. The evidence does not isolate a remaining coding defect from a difference in source model, mean-element definition or reference frame. It does not justify changing the epoch, revolution counts, maximum latitude or adding an empirical correction.

## Reproduction

Run `PYTHONPATH=optimized python -m unittest discover -s tests -p 'test_eclipse_jya_witness.py'`. To compare with Swiss, install `pyswisseph` and supply the Swiss solar and lunar ephemeris files for 2026, then run `PYTHONPATH=optimized python benchmarks/ss-jya-eclipse-2026.py --ephe-path /path/to/ephemeris`. The script rejects a silent switch to another backend.
