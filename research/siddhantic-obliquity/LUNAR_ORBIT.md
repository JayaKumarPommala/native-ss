# Lunar orbit audit

The received SS orbit cannot reproduce every Swiss lunar position and rate with its constants fixed. The calculations below distinguish exact agreement with the source rules, numerical accuracy within the model, and agreement with Swiss. No Swiss value enters the SS orbit.

## Findings

The two SS readings agree on the four mean motions, the starting phases and the maximum latitude. We checked the original 1,062 solstices from 1500 through 2030 CE and a second grid of 7,305 consecutive days from 2011 through 2030. The second grid includes every season and extends beyond one full node revolution. Both grids include overlapping years.

| Mean absolute discrepancy | Raṅganātha solstices | GRETIL solstices | Raṅganātha daily |
| --- | ---: | ---: | ---: |
| Mandocca relative to Sun | 4.05278° | 4.05278° | 6.21819° |
| Pāta relative to Sun | 2.98864° | 2.98864° | 4.28187° |
| True Moon relative to node | 2.86596° | 2.86598° | 4.11513° |
| Moon–Sun elongation | 1.09483° | 1.09507° | 1.15950° |
| Vikṣepa | 27.08625′ | 27.10681′ | 28.64321′ |
| Relative bhukti vs instantaneous speed | 17.08445′/day | 17.07968′/day | 17.06580′/day |
| Frozen bhukti vs next full day's motion | 18.63099′ | 18.64429′ | 18.91215′ |
| Recomputed positions vs next full day's motion | 17.16589′ | 17.16816′ | 17.07739′ |

## What can be resolved

A daily motion estimate and the change in longitude over the next day are different quantities. The workflow returns both. Re-evaluating the two positions after one day reduces the Raṅganātha solstice error in actual daily travel by 7.86%. The instantaneous speed comparison is reported separately.

For a tithi boundary, II.66 gives the remaining arc divided by relative daily motion. Retain that estimate, then repeatedly recompute both longitudes at the candidate instant and subtract the signed angular residual divided by the initial relative rate. Re-evaluate the node at the final instant as well. This numerical extension uses the time-specific position principle in I.67 and IV.7–8. IV.7–8 concerns conjunction and opposition. Applying the same idea to all 30 boundaries is our extension. This is a geocentric tithi boundary calculation, without eclipse or local visibility claims.

The initial Raṅganātha estimate left 98.942″ of mean absolute angular mismatch inside SS. Refinement left at most 0.000000358″. Against the same numbered Swiss boundary, mean absolute timing error increased from 126.35 to 128.06 minutes. Only 334 of 1,062 refined times moved closer to Swiss. Both results are exposed and no existing workflow changes its default.

The earlier chord-bisection construction provides a control for the table. Replacing only the interpolation in the two manda equations and the latitude calculation gives 1.09393° mean elongation error and 27.04264′ latitude error. Interpolation accounts for little of the discrepancy. This calculation is separate from both received tables.

## Why a phase change is insufficient

| Conservative test | Solstices outside | Daily samples outside |
| --- | ---: | ---: |
| Latitude magnitude exceeds 270′ | 340 | 2,341 |
| Required lunar equation exceeds 5.09934° with mean Moon and true Sun fixed | 364 | 2,567 |
| Actual one-day relative travel outside the table bound | 353 | 2,404 |
| At least one of these three tests | 818 | 5,634 |

Counts overlap. Passing all three tests does not establish an exact solution. A separate comparison found 349 solstices and 2,437 daily instants beyond the literal bhukti envelope. The one-day test avoids equating traditional bhukti with an instantaneous ephemeris derivative.

**Latitude.** I.68 gives 21600′ / 80 = 270′. II.57 has β = 270′ J(λM − Ω) / R. Since |J| ≤ R, no node phase can produce larger latitude. The largest sampled Swiss magnitude on the solstice grid is 317.974′. Reversing the node direction or changing the time of a node crossing cannot enlarge the range.

**Longitude.** The lunar manda epicycle never exceeds 32°. Even granting that full size at every anomaly, the table inverse of R × 32 / 360 is 5.099330357°. Compute the shortest signed arc from (mean Moon − SS true Sun) to Swiss elongation. If its magnitude exceeds this bound, changing mandocca alone cannot reproduce the angle at that epoch.

**Speed.** Let n, a and s be the mean daily motions of the Moon, lunar apsis and Sun in arcminutes. II.47–49 use the tabular difference divided by 225, at most one. Thus the relative bhukti lies inside (n − s) ± [(n − a) × 32 + s × 14] / 360. This gives 659.46539 to 803.42454 arcminutes per day.

**Full day.** On each table interval the manda base is J × [p − (p − q)|J|/R] / 360, where p and q are the even and odd epicycle sizes. Its slope with respect to J is bounded in magnitude by p/360. Inverting the sine multiplies the slope bound by the ratio of the largest forward table difference to the smallest inverse difference over the reachable interval. The factors are 225/224 for the Moon and 225/225 for the Sun. Multiply by each body's rate relative to its own apsis, including the slow solar apsis here, and add the two bounds about n − s. The continuous piecewise calculation remains bounded across knots. Relative travel over one native day must lie between 659.15432′ and 803.73562′. This also guarantees the tithi advances monotonically and wraparound is unambiguous.

## Source and arithmetic checks

- [SS I.29–37, 53–58, 67–70 with commentaries](https://vishvasa.github.io/jyotiSham/observation/history/hindu/sUrya-siddhAntaH/sarva-prastutiH/01/) gives the mean rotors, backward node, epoch and inclination. At Kali day zero the Moon and Sun have mean longitude 0°, the apsis is 90° and the node 180°. The apsis advances 488,203 turns and the node regresses 232,238 per mahāyuga. Mean anomalistic, draconic and synodic periods are 27.5545998994, 27.2122481361 and 29.5305879461 civil days.
- [SS II.29–49 with Raṅganātha and Parameśvara](https://vishvasa.github.io/jyotiSham/observation/history/hindu/sUrya-siddhAntaH/sarva-prastutiH/02/) sets the anomaly to apsis minus mean Moon and prescribes one manda calculation. The Moon has no śīghra stage. II.47 subtracts the apsis motion when forming the correction, then applies the correction to the full mean lunar rate. II.46 concerns the apparent time argument and is not added again to the nominal civil-day axis.
- Burgess on II.47–49, printed p. 90 in the [English edition](https://classicalastrologer.com/wp-content/uploads/2018/04/surya_siddhanta_english.pdf#page=143), gives a worked rate. At the printed day 1811945.42453, the code finds the tabular difference 174, anomalistic motion 783′54″, correction −53′31″ and lunar motion 737′04″ after rounding. This verifies arithmetic only. Burgess also discusses the missing evection in his chapter II notes. No extra inequality or fitted term has been supplied.
- [SS II.56–58 and II.64–66](https://gretil.sub.uni-goettingen.de/gretil/corpustei/transformations/html/sa_sUryasiddhAnta.htm) and Raṅganātha on II.57 keep the original lunar node and divide by trijyā. The Moon's true longitude enters the latitude argument. II.58 concerns declination, which is distinct from ecliptic latitude. Elongation uses Moon minus Sun modulo a full turn.
- [SS IV.7–8 and 14–15 with commentaries](https://vishvasa.github.io/jyotiSham/observation/history/hindu/sUrya-siddhAntaH/sarva-prastutiH/04/) gives the event-time position and retrograde node treatment.

## Reproduction and conventions

Use exact integers or quoted decimals and fractions for Kali days. The example is the printed SS arithmetic check. Only the external comparator requires pyswisseph 2.10.3.2.

    PYTHONPATH=optimized python -m ss_accuracy.lunar_orbit examples/ss_lunar_orbit.json
    PYTHONPATH=optimized python -m unittest discover -s tests -p 'test_ss_lunar_orbit.py'
    PYTHONPATH=optimized python benchmarks/ss-lunar-orbit/compare.py

The [external script](../../benchmarks/ss-lunar-orbit/compare.py) uses [Swiss Ephemeris 2.10.03](https://www.astro.com/swisseph/swephprg.htm), Moshier mode, geocentric ecliptic positions and speeds. [Swiss mean node and apogee documentation](https://www.astro.com/swisseph/swisseph.htm) describes model-derived mean points and projection of the apogee onto the ecliptic. Their longitudes relative to the Sun are diagnostics, not measurements of identical orbital elements. Subtracting each model's own Sun removes a common longitude zero point. No ayanāṃśa or phase fit is applied.

The [previous solstices](../../benchmarks/ss-solar-clock/solstices.csv) supply the UT instants. The daily grid starts at 00:00 UT on each Gregorian date. Both use the inherited R94 nominal JD mapping to Kali time. A native day is compared to one UT day under that convention. The mapping is not an independent historical clock calibration. Residuals are SS minus Swiss, with longitude differences wrapped to the shortest arc. Event timing compares the same nearby 12° boundary, even where it occurs just before the sample in Swiss. All 30 targets occur. The two grids are reported separately.

[Native code](../../optimized/ss_accuracy/lunar_orbit.py) · [Example](../../examples/ss_lunar_orbit.json) · [Results](../../benchmarks/ss-lunar-orbit/summary.json) · [Raṅganātha rows](../../benchmarks/ss-lunar-orbit/ranga.csv) · [GRETIL rows](../../benchmarks/ss-lunar-orbit/gretil.csv)
