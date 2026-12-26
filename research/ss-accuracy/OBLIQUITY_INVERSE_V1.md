# SS-OBLIQUITY-INVERSE-01 — reconstruct the seasonal amplitude and native clock

## Purpose and source boundary

This research implements new inverse arithmetic derived solely from the received Sūrya Siddhānta (SS) and the geometric explanations of Raṅganātha, Parameśvara and Kamalākara. The original source table, 1397, radius 3438, the planetary corrections and 600 ayana cycles per mahāyuga remain unchanged. The operation reconstructs an observational estimate, not a correction to those constants. No outside astronomy, other siddhāntas, external coefficients or ephemeris comparison enter any calculation or fixture in this profile.

The review of instruments, shadows, commentary and observational methods points to a common geometry: identify the signed displacement of the celestial object from the equator, then relate that displacement to its position on the ecliptic. The key is to keep maximum declination (amplitude), ayana (longitude displacement), and vikṣepa (planetary latitude) separate.

This is **our algebraic inverse of the named source rules**, not an assertion that the text contains the complete new algorithm verbatim.

## 1. Source operators consolidated

| SS loci | Concept | Use in the inverse |
|---|---|---|
| II.17–22, 29–33 | Jyā, koṭijyā, table differences and arc interpolation | Piecewise linear, signed native jyā and inverse |
| II.28 | Paramāpakrama-jyā | Separate unknown amplitude from solar longitude |
| III.1–8, 13–18 | Śaṅku, chāyā, karṇa, akṣāṃśa, krānti | Reduce independently measured noon shadows |
| III.9–12 | Ayana and equinox/solstice observation | Phase clock and direction; not tilt |
| II.56–58 | Vikṣepa and declination | Undo native signed latitude addition for Moon / five planets |
| II.60–63 | Dyu-jyā, kṣiti-jyā, cara, daytime/nighttime | Independent inverse from daylight |
| XII.60–68; XIII.10–12 | Polar limit / circumference geometry | Independent source checks of 24° |
| XIV.7–10 | Seasonal turning points | Maximum/minimum and zero of solar declination |
| I.11–12, I.27–28 | Native duration and angle units | Prāṇa, nāḍī, bhāga, kalā, vikalā |

Raṅganātha on II.28 explains the largest separation at the two seasonal quadrants and the proportional jyā rule. His III.11 explanation contrasts the observed turn/east-west line with the computed solar longitude. Parameśvara and Kamalākara explain the sign relationships and day-circle ratios. SS III.18–19 reverses declination to longitude using the known maximum; our inverse deliberately does not assume that maximum when solving for the amplitude.

## 2. Inverse maximum declination at an independently known longitude

Let R = 3438 (trijyā), J(x) be the signed native jyā lookup, K(x) = J(90°−x), and A(j) the signed principal inverse lookup. Let P be the maximum-declination jyā to be inferred, not initialized to 1397. II.28 gives:

    J(δ) = P × J(λ + a) / R
    P = R × J(δ) / J(λ + a)   [when denominator ≠ 0]
    ε = A(P)

Here λ is independently obtained nirayaṇa longitude and a is the declared ayana correction. At a solstitial quadrant J(λ+a) = ±R, so P = |J(δ)|. At an equinox the denominator is zero: that observation can identify the phase, not the amplitude. Near the zero, longitude or declination uncertainty is strongly amplified. The implemented interval solve avoids division by a near-zero seasonal jyā.

For two observed opposing extrema at one site, reuse SS III.8, III.13–18:

    k² = g² + shadow²
    z = A(R × shadow/k)
    δ = φ − z
    ε = (z_south − z_north)/2
    φ = (z_south + z_north)/2

Northward shadow and north latitude are positive. The existing ss_obliquity_history mode supports the paired extrema without an independently known latitude or longitude, and the new workflow supports ordinary non-solstitial noon shadows with known latitude. An equinox shadow may separately determine latitude. One unknown-latitude noon reading cannot determine both latitude and tilt. Observations must be signed, same unit, local apparent noon, level/vertical instrument and center of Sun; measurement/error bounds must cover the actual observation conditions.

## 3. Independent inversion from day length

Neither an observed declination nor a noon shadow is required when the observed daylight and equinoctial shadow are known. Let D be the daylight duration in the source computational 21,600-prāṇa day, and q = s_equinoctial/g (signed shadow ratio). II.60–63 uses:

    day-radius = K(δ)
    kṣiti-jyā = q × J(δ)
    cara-jyā = R × q × J(δ)/K(δ)
    cara-angle c = A(cara-jyā)
    D = 10800 + 120 c       [c in bhāga, 60 prāṇa per bhāga]

Reverse the sequence:

    c = (D − 10800)/120
    r = J(c)/(R q)
    J(δ) − r K(δ) = 0
    solve the linear equation in the appropriate native jyā segment

J and K are both linear within each of the 24 quarter-circle table intervals. The ratio is monotone through the principal declination arc; a uniquely bracketed segment is interpolated using exact ratios. No continuous trigonometric function or iterative physical model is required. Both signs of site latitude are supported. Reject q=0 or its uncertainty interval crossing zero: the equator has no such daylight sensitivity. Reject 0/21600-prāṇa or uncertain polar-limit day durations rather than treating continuous daylight as an ordinary event. This is an inverse of the ideal native horizon procedure, not a reduction of uncorrected apparent sunrise/sunset data.

## 4. Independent native graha check

For Moon and the five other grahas, SS II.58 gives signed addition of vikṣepa to ecliptic krānti. If independently determined declination and vikṣepa are supplied, reverse that addition:

    δ_ecliptic = δ_graha − β
    J(δ_ecliptic) = P J(λ + a)/R

The Sun has β=0. This uses the **source additive rule**, not a replacement spherical formula. It is a conditional cross-check: independent measurement errors and any model discrepancy must be represented by supplied bounds. A declination previously calculated from 1397, or coordinates whose reference uses the assumed tilt, would be circular evidence. The inverse's input provenance must cover that independence; it cannot authenticate it by itself.

## 5. New joint inverse: rotate the native seasonal clock

An unknown reference phase is permitted; the amplitude is not fixed. Use the native elapsed civil day offsets d_i relative to a declared common campaign, the unmodified III.9–10 period C = CIVIL/600 civil days = 7200 SS solar years, and a declared sign σ.

    θ_i = (θ + 360 d_i/C) mod 360
    b_i = 90 − |(θ_i+90) mod 360 − 180|
    a_i = σ × (3/10) × b_i
    observed J(δ_i) = (P/R) × J(λ_i + a_i)

Find all θ in [0,360] on the native clock and all P in [0,R] consistent with the observation intervals. This retains the exact relative ayana drift across the campaign, including turnarounds; no constant-ayana-over-a-year assumption. P is assumed common during the explicitly declared campaign, not across epochs.

1. Partition θ at each sample's ayana turning points, jyā-table boundaries (225 kalā), and longitude-uncertainty envelope switches.
2. In each resulting cell [l,h], the relevant lower/upper jyā values of corrected longitude are affine: J = m θ + b. At a possible interior extrema the envelope includes ±R.
3. Put U=Pθ. The declination equality becomes R J(δ)=bP+mU, linear in the two unknown lengths. The phase domain becomes lP ≤ U ≤ hP.
4. Intersect the initial triangle of possible (P,U) with each observation's two linear bounds. A longitude error interval is handled by the min/max native jyā envelope; each observation error is allowed independently.
5. Empty cells are rejected; points, line segments and regions are retained. Compute each region's maximum and minimum P and θ=U/P. An admissible P=0 yields a phase degeneracy, never an identified epoch.
6. Map P back through the unmodified inverse jyā table to ε. Map θ to elapsed native day modulo C. Do not choose among recurring cycles or disjoint cells. Absolute date/time still needs independently dated or graha phase constraints.

The rational cell construction, clipping and interpolation are computational extensions of source proportion, signs and table differences; they are not claimed as an SS verbatim historical procedure. Only the shadow square-root enclosure uses a 40-decimal bound (integer square-root). All linear interval calculations use exact fractions. The error intervals are conditional model constraints, not confidence intervals or certified instrument-error bounds.

## 6. Native epochs and a possible future measurement series

Each dated, independent campaign can return its own P/ε interval. Two independently dated campaigns can establish a finite change, e.g. Δε interval = [ε₂_low−ε₁_high, ε₂_high−ε₁_low], and the per-native-century change divides this by the positive interval in SS solar years and multiplies by 100. The pre-existing ss_obliquity_history mode already performs campaign differences and retains all 11,945 native boundary epochs. A third independent campaign can test a proposed interpolation; no continuation of such a rate to other epochs is justified by SS alone. No raw, authenticated dated campaign has been admitted from the 15-locus SS evidence register. The text's fixed native P=1397 and time-varying ayana do not imply time-varying obliquity.

## 7. Implementation and reproducibility

- [Standalone module](../../optimized/ss_accuracy/obliquity_inverse.py)
- [Input JSON](../../examples/ss_obliquity_inverse.json)
- [Test suite](../../tests/test_ss_obliquity_inverse.py)
- [Previous historical shadow audit](OBLIQUITY_HISTORY_V1.md)

```sh
PYTHONPATH=optimized python -m ss_accuracy.obliquity_inverse examples/ss_obliquity_inverse.json
PYTHONPATH=optimized python -m unittest discover -s tests -p 'test_ss_obliquity_inverse.py'
```

The bundled synthetic six-reading input combines direct declination, a noon shadow, day length, and native graha declination/latitude. It recovers the prescribed 1397 jyā, 24° and 123° native phase argument exactly in one feasible region after evaluating 185 cells. The test suite exercises 84 exact amplitude/phase reconstructions over both witnesses, signs and turning points; 40 daylight round-trips; 10 longitude-uncertainty cases; two mixed campaigns; interior affine-envelope, fixed-epoch, ambiguity, contradictory-data and degenerate-input checks. All are source-arithmetic fixtures, **not historical measurements or observational accuracy certification**. Use independently determined longitude, declination, vikṣepa and timings; input labels do not establish their provenance. The indicated precision is rational model precision, not accuracy of physical measurements.

There is no automatic replacement of the SS obliquity constant or automatic injection of a reconstructed tilt into the birth solver. The mode logs rejected cells and preserves intervals, including an unresolved physical-time-law field.

## SS-only references

- [II.17–33, II.56–63 with Raṅganātha, Parameśvara and Kamalākara](https://vishvasa.github.io/jyotiSham/observation/history/hindu/sUrya-siddhAntaH/sarva-prastutiH/02/)
- [III.1–20 with Raṅganātha, Parameśvara and Kamalākara](https://vishvasa.github.io/jyotiSham/observation/history/hindu/sUrya-siddhAntaH/sarva-prastutiH/03/)
- [XII.60–68 with Raṅganātha](https://vishvasa.github.io/jyotiSham/observation/history/hindu/sUrya-siddhAntaH/sarva-prastutiH/12/)
- [XIII.10–12 with commentaries](https://vishvasa.github.io/jyotiSham/observation/history/hindu/sUrya-siddhAntaH/sarva-prastutiH/13/)
- [XIV.7–10](https://vishvasa.github.io/jyotiSham/observation/history/hindu/sUrya-siddhAntaH/sarva-prastutiH/14/)

The textual jyā witnesses remain separately identified. This study relies on the already reviewed received text and commentary transcriptions, not fresh collation of the underlying manuscripts.
