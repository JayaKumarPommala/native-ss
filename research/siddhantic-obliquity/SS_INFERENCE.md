# What the eight motions and orbital inclinations can determine

This calculation uses only the Sūrya Siddhānta and its commentaries. The questions about reference circles, apparent motion and turning effects motivated three independent tests. No other tradition supplies a numerical input, rule or observation. No bīja, modern astronomical constant or external ephemeris enters the calculation. The previously committed comparison remains separate.

## 1. Can motion and inclination measure the magnitude of attraction?

[SS II.1–13 with Raṅganātha, Parameśvara and Kamalākara](https://vishvasa.github.io/jyotiSham/observation/history/hindu/sUrya-siddhAntaH/sarva-prastutiH/02/) describes east–west displacement toward the uccas and north–south displacement associated with the node. Parameśvara on II.10 relates changing apparent size to karṇa. [SS XII.32 and 53 with Raṅganātha](https://vishvasa.github.io/jyotiSham/observation/history/hindu/sUrya-siddhAntaH/sarva-prastutiH/12/) addresses the globe's position and local verticals. These passages do not equate a planetary correction with a calibrated terrestrial pull.

Kamalākara on II.13 distinguishes eight cases. The speed trend below is the trend of the absolute value of signed daily motion v.

| Motion | Speed growing | Speed shrinking |
| --- | --- | --- |
| Retrograde | Ativakrā | Vakrā |
| Direct below mean | Mandā | Mandatarā |
| Direct above mean | Śīghratarā | Śīghrā |

Vikalā requires zero motion at a reversal. Samā requires exact equality to mean motion. Neither is assigned by a tolerance. The implementation requires the same class at one-day and half-day spacing. This sampling rule is an implementation choice. All eight cases have algebraic tests, including exact reversals and exact mean motion. Six occur on the daily grid.

### Eliminate the shared distance

[SS I.68–70 and Kamalākara](https://vishvasa.github.io/jyotiSham/observation/history/hindu/sUrya-siddhAntaH/sarva-prastutiH/01/) gives B in arcminutes. The Moon has 270′. Mars, Mercury, Jupiter, Venus and Saturn have 90′, 120′, 60′, 120′ and 120′ respectively. Each B is a latitude scale. Actual angular displacement depends on phase.

Use [II.47–51 and II.56–58](https://vishvasa.github.io/jyotiSham/observation/history/hindu/sUrya-siddhAntaH/sarva-prastutiH/02/). Let u be the śīghrocca rate, m the manda-corrected rate, H the fourth karṇa and R* the motion radius. The literal reading uses R = 3438. The alternative discussed by Raṅganātha uses the complementary jyā of the final śīghra correction. For the latitude argument A subtract the mean node from the manda-corrected longitude for Mars, Jupiter and Saturn. For Mercury and Venus subtract it from śīghrocca plus the third signed manda correction.

    v = u − (u − m) R* / H
    β = B J(A) / H
    H = R* (u − m) / (u − v)
    v = u − (u − m) R* β / [B J(A)]

At a node J(A) vanishes, so latitude cannot identify H or v. The implementation explicitly withholds this inverse there. At a reversal the conditional distance is R* (u − m) / u. At mean motion v₀ it is R* (u − m) / (u − v₀). These are phase-dependent geometric conditions.

[SS VII.13–14, Raṅganātha’s commentary](https://vishvasa.github.io/jyotiSham/observation/history/hindu/sUrya-siddhAntaH/sarva-prastutiH/07/) supplies a third route through the apparent disk. Use the reading that averages trijyā and fourth karṇa. If d is the corrected diameter divided by the reference diameter, then

    d = 2R / (R + H)
    H = R (2/d − 1)

The three routes agree exactly on the engine states after the common 60-digit square-root step. For fixed phases the three observables share one unknown H. Their agreement tests arithmetic consistency. No term contains a calibrated force. Rescaling a hypothetical attraction by any positive factor leaves every one of these equations and every class unchanged. This prevents an absolute gravitational magnitude from being inferred from this information.

### What happens on the native clock?

The committed example scans Kali civil days 0 through 364, five planets each, with a sampling margin of 1½ days. A second construction evaluates the signed difference of true longitudes at t + ½ day and t − ½ day, wrapped across 360°. It applies the same class test to those rates. This is an independent arithmetic comparison within the SS model. Neither series is an observation.

| Reading | Classes recovered via latitude | Same as longitude differences | Different | Either unresolved | II.53–54 direction disagreements |
| --- | --- | --- | --- | --- | --- |
| Trijyā | 1725 | 861 | 402 | 562 | 59 |
| Final cosine | 1681 | 917 | 322 | 586 | 38 |

Each row covers 1825 planet-days. The three comparison columns sum to 1825. The last column separately compares the sign of bhukti with the commutation interval. The final cosine improves some comparisons but increases the number of unresolved labels. Neither reading has been promoted. These rules evaluate different quantities and the comparison cannot certify a physical acceleration.

Both readings give 13 daily sign-change brackets. For example, on days 46–47 Mercury’s trijyā motion switches sign while its latitude changes by −10.9864′. A zero of longitudinal motion alone cannot establish that the whole planet stopped or that a force vanished. Discrete sign changes do not prove exact zeros between samples.

### Change of reference circle using SS values alone

Kamalākara on II.7–8 describes intersections of inclined circles. The Mercury and Venus latitude arguments use śīghrocca. As a conditional geometric test, express the same transverse arc on a circle whose radius is c/360 of the reference radius. Here c takes the [II.36–38](https://vishvasa.github.io/jyotiSham/observation/history/hindu/sUrya-siddhAntaH/sarva-prastutiH/02/) śīghra circumference endpoints. Equating arc lengths gives i = 360 B / c.

| Body | Native B | c endpoints | Equivalent arc on the smaller circle |
| --- | --- | --- | --- |
| Mercury | 120′ | 132°, 133° | 5.41353°–5.45455° |
| Venus | 120′ | 260°, 262° | 2.74809°–2.76923° |

The transfer of an equal transverse arc is our hypothesis. These are angular equivalents, with no assertion that SS identifies either endpoint as a measured physical orbital inclination. They never enter the native states. The experiment shows why the same 120′ need not imply identical orbital geometry.

## 2. Can the Sun and Moon determine a net torque?

Consider a deliberately restricted model. Suppose pulls are applied at Earth’s two poles along rays to each luminary. If p is a pole direction and s and m are the solar and lunar directions from the centre, the two possible moment axes are parallel to p × s and p × m. Subtracting a multiple of p from a ray to move its origin to a pole leaves its cross product with p unchanged. The opposite pole reverses the sign. All lengths and strengths can therefore be absorbed into two unknown signed weights.

Use [SS II.28, 56–58](https://vishvasa.github.io/jyotiSham/observation/history/hindu/sUrya-siddhAntaH/sarva-prastutiH/02/) and [III.9–12](https://vishvasa.github.io/jyotiSham/observation/history/hindu/sUrya-siddhAntaH/sarva-prastutiH/03/) for the angular inputs. In an ecliptic frame with x from the corrected equinox, set S(a) = J(a)/R, C(a) = J(90° + a)/R, x = λ + ayana, and b = latitude in degrees.

    p = (0, S(ε), C(ε))
    ray = (C(b) C(x), C(b) S(x), S(b))
    (p × s) × (p × m) = [p · (s × m)] p

This determinant is our direction test. It uses the SS tabular rays without treating their interpolated lengths as exactly one. It makes no change to the native declination calculation. At Kali days 0, 90, 180, 270 and 364 the determinant is nonzero. In this two-pole experiment two nonzero moments cannot cancel at those five epochs. Both may still be zero individually. Neither the weights nor the distribution of pulls over the rest of Earth follows from the rays. The physical torque and its sign remain unknown.

## 3. Recover obliquity without assuming its value

[SS III.42–44 and Raṅganātha](https://vishvasa.github.io/jyotiSham/observation/history/hindu/sUrya-siddhAntaH/sarva-prastutiH/03/) gives the first three Laṅkā rising times as 1670, 1795 and 1935 prāṇas. Their sum is 5400. This permits two boundary estimates from a single undated table. Hold out II.28’s numerical amplitude and retain its proportional construction. Let A denote the inverse jyā, j the unknown maximum jyā and C(z) the day radius from [II.60 and Kamalākara](https://vishvasa.github.io/jyotiSham/observation/history/hindu/sUrya-siddhAntaH/sarva-prastutiH/02/).

    C(z) = J(90° − A(z))
    X = J(λ)                    Y = J(cumulative prāṇas / 60)
    X C(j) − Y C(j X/R) = 0     ε = A(j)

The solver checks the entire range 0 ≤ j ≤ R. Each term is piecewise linear in j. Split at every table entry Jᵢ and every rescaled entry R Jᵢ / X in range. Rational interpolation gives all roots without fitting an epoch or modifying a constant. The code separately evaluates the stated amplitude 1397 only after the inverse.

| Witness | 30° boundary, 1670 prāṇas | 60° boundary, 3465 prāṇas | Forward times using II.28 |
| --- | --- | --- | --- |
| Number words | 24.026648° | 24.080121° | 1670.298, 1795.878, 1933.824 |
| Raṅganātha recurrence | 23.963777° | 24.060534° | 1669.605, 1796.180, 1934.214 |

**Rounding test.** Can any continuous j reproduce all three reported durations within half a prāṇa? For the recurrence table the first duration requires j ≤ 1397.52931 and the third requires j ≥ 1398.20335. For the number-word table the outer intervals intersect. Within that intersection the middle duration is at least 1795.59439, greater than 1795.5. To prove the bound, split at all radius knots and into eight subintervals. Each cumulative time is a monotone inverse arc of a ratio of linear functions within each piece. Subtract endpoint bounds on each piece. No assumption of monotonicity of the middle duration is needed.

The stated 24° is consistent with both tables if the durations were rounded to the nearest five prāṇas. That is a possible explanation, without evidence here of the historical rounding practice. The table provides no observation dates. The spread among the four estimates cannot measure a secular trend. [SS XII.68](https://vishvasa.github.io/jyotiSham/observation/history/hindu/sUrya-siddhAntaH/sarva-prastutiH/12/) provides a fixed geometric limit. An independently varying physical tilt would require dated independent angles or a law for relative pole motion.

## Reproduction

[Request](../../examples/ss_inference.json) · [Output](SS_INFERENCE.json) · [Code](../../optimized/ss_accuracy/ss_inference.py) · [Tests](../../tests/test_ss_inference.py)

    PYTHONPATH=optimized python -m ss_accuracy.ss_inference examples/ss_inference.json
    PYTHONPATH=optimized python -m unittest discover -s tests -p 'test_ss_inference.py'

The input selects the first radius reading to report. The other reading always runs as a comparison. The two Laṅkā inversions always use both named witnesses. Pole dates are independent whole Kali days. The solver rejects parameter overrides. Source links refer to digitized text and commentary, without claiming manuscript collation or observational certification.
