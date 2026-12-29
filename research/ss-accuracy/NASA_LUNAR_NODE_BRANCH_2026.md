# 2026 lunar node branch and contact-time audit

## Result and scope

NASA's 2026 March eclipse belongs to lunar Saros 133, and NASA's Saros guide states that odd-numbered **lunar** series occur at the Moon's descending node. Its published geocentric coordinates, mapped approximately to the SS plane, place the Moon south of the shadow axis at greatest eclipse. This selects the **south / descending** member of the four inverse candidates, conditional on the stated frame mapping. August's lunar Saros 138 is ascending. This is a NASA-assisted branch identification, not an independent authentication of an SS manuscript or an observation of the ancient epoch.

The March relative state is initialized from NASA's predicted geocentric positions at greatest eclipse. March is a calibration replay; August is a later holdout. No SS revolution counts, radii, disk rules, jyā table or apsidal constants are changed. State offsets are derived from the reference input, so this run does **not** validate an uninitialized Kali-to-2026 prediction. It uses no observing site and no external ephemeris software. NASA's contact times and coordinates are calculated predictions, not independent measured eclipse contacts.

## An identified timing-assumption error

The earlier inverse treated the midpoint of rounded March U1/U4 (11:33:30 UT) as full Moon. NASA gives 11:37:48.1 UT for ecliptic conjunction and 11:33:37.0 UT for greatest eclipse; they are distinct events. With NASA's second-resolution U1/U4, the midpoint is 11:33:35 UT, or 4 minutes 13.1 seconds before conjunction. The new input uses the Sun and Moon at the *same* instant, NASA's greatest eclipse, rather than equating these events. The SS-plane mapping gives source opposition 11:37:24, still 24 seconds before the NASA conjunction because of reference-plane/model differences. Thus the old assumption was a real diagnostic defect, not proof of an erroneous SS revolution constant.

## Reproducible results

Run `PYTHONPATH=optimized python benchmarks/ss-nasa-node-branch-2026.py --debug`; results are in `NASA_LUNAR_NODE_BRANCH_2026.json`. Both runs below use SS jyā-based manda, source lunar latitude and source disk/contact geometry. Times are nominal UT, rounded to the nearest second. NASA uses predicted UT; differences must not be treated as measured timing residuals or precision certifications.

| Event | Quantity | SS reference-initialized | NASA prediction | SS − NASA |
|---|---|---|---|---|
| March 3 | Opposition | 11:37:24 | 11:37:48.1 | −24.1 s |
| March 3 | U1 | 09:49:58 | 09:50:00 | −2 s |
| March 3 | U2 | 11:08:12 | 11:04:26 | +3 min 46 s |
| March 3 | U3 | 11:59:28 | 12:02:45 | −3 min 17 s |
| March 3 | U4 | 13:17:42 | 13:17:10 | +32 s |
| August 28 | Opposition | 03:42:17 | 04:18:26 | −36 min 09 s |
| August 28 | U1 | 01:58:26 | 02:33:48 | −35 min 22 s |
| August 28 | U4 | 05:17:17 | 05:51:55 | −34 min 38 s |

The source search finds August partial umbral contacts and no inner totality contacts within its sampled ±4-hour window; NASA also classifies August as partial. This corrects the earlier branch ambiguity for this reference-assisted experiment, but **does not resolve the remaining timing discrepancy**. Its proximity to the opposition residual shows that relative phase propagation contributes substantially; the unequal contact residuals and March totality duration also show that phase alone is not a complete contact explanation. Quantitative attribution to a specific rate, manda term, shadow radius or missing physical effect is not established here. The contact finder samples every five minutes and brackets sign-changing roots, so tangencies and events outside the window are not excluded by this result.

## Frame and branch assumptions

The printed NASA positions are geocentric equatorial coordinates at greatest eclipse. For this comparison the coordinates are rotated into a plane using the SS II.28 maximum-declination jyā 1397 on radius 3438. The Sun has a nonzero latitude in that plane, so `beta_moon + beta_sun` is used as a **local relative shadow-axis proxy**, not presented as the Moon's true absolute ecliptic latitude. It gives approximately −21.486′ in March and +27.773′ in August. The derived elongation is likewise a planar approximation. This coordinate mapping assumes compatible equatorial axes, ignores frame/epoch subtleties, and has not been independently certified. Altering the adopted orientation or replacing this planar mapping with full shadow geometry may change the numerical residuals; it is not a new SS physical obliquity law. The phase and node offsets are initial conditions from NASA's March model, not SS constants. March inner-contact mismatch remains a direct warning against claiming complete validation.

## Sources

1. [NASA, total lunar eclipse 2026 March 3](https://eclipse.gsfc.nasa.gov/LEplot/LEplot2001/LE2026Mar03T.pdf), geocentric coordinates, Saros, conjunction and contacts.
2. [NASA, partial lunar eclipse 2026 August 28](https://eclipse.gsfc.nasa.gov/LEplot/LEplot2001/LE2026Aug28P.pdf), independent later prediction used as holdout.
3. [NASA, Eclipses and the Saros](https://eclipse.gsfc.nasa.gov/SEsaros/SEsaros.html), lunar series parity and nodes. Its rule for **solar** series is opposite.
4. [Sūrya Siddhānta, chapter II](https://indike.org/pramana/in.astro.siddhanta.early.suryasiddhanta.2), II.28 and II.56–58; source tradition for declination and lunar latitude.
5. Existing project source IV.12–13 contact inversion, `NASA_LUNAR_INVERSE_2026.md`, and the selected Raṅganātha jyā witness. This report does not claim fresh manuscript collation.
