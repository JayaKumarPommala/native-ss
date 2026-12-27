# Lunar distance from manda-karṇa and daily motion

**Changing the distance rule reverses the smaller rotation at the ordinary lunar anomaly. Neither reading creates a rotation at evection.** The difference matters even when the angular correction is exactly zero. At perigee, the triangle gives a disk of 35.122′ and daily motion gives 34.820′.

[Independent SS results](../../benchmarks/ss-karna-motion/native.json) · [Swiss comparison](../../benchmarks/ss-karna-motion/comparison.json) · [Native log](../../benchmarks/ss-karna-motion/native.jsonl) · [Comparison log](../../benchmarks/ss-karna-motion/comparison.jsonl)

## Which distance does each passage use?

| Passage | Operation and interpretation |
| --- | --- |
| [SS I.29–34](https://vishvasa.github.io/jyotiSham/observation/history/hindu/sUrya-siddhAntaH/sarva-prastutiH/01/) | Mean rates of the Moon, apsis and Sun. The main run retains 488,203 apsidal revolutions. The separate Shukla reading uses 488,211. |
| [SS II.34–39, Raṅganātha on II.39](https://vishvasa.github.io/jyotiSham/observation/history/hindu/sUrya-siddhAntaH/sarva-prastutiH/02/) | The corrected epicycle supplies the two perpendicular components. Raṅganātha explains projection to the radius and the approximation that allows the text to omit the hypotenuse ratio in the manda arc. |
| [SS II.43, 47–49 and Burgess’s worked example](https://vishvasa.github.io/jyotiSham/observation/history/hindu/sUrya-siddhAntaH/sarva-prastutiH/02/) | One manda operation for the Moon. Subtract the apsidal rate before applying the sine difference and epicycle fraction. Apply the resulting correction to the full mean lunar rate. |
| [SS IV.1–3, Kamalākara’s Sauravāsanā following IV.3](https://vishvasa.github.io/jyotiSham/observation/history/hindu/sUrya-siddhAntaH/sarva-prastutiH/04/) | The printed diameter rule uses true over mean motion. Kamalākara explicitly obtains the true distance in yojanas by multiplying the mean distance by mean motion and dividing by true motion. Thus normalized distance is the reciprocal of normalized speed. |
| [Parameśvara, ed. K. S. Shukla, 1957](https://archive.org/details/suryasiddhanta-shukla), Sanskrit pp. 9, 30–32 and 58–60 | IV.2 uses the reciprocal manda hypotenuse. The following gloss gives the motion construction as an alternative. Shukla reports IV.2 absent from four comparison witnesses. See the [checked print register](../../benchmarks/ss-manda-karna/readings.csv) and [apparatus](MANDA_KARNA.md). |

The triangle below is the existing reconstruction. Its square root is not stated in the IV.2 variant. The speed branch follows the ordinary IV reading with Kamalākara. Using both disk factors in succession would apply the distance scaling twice. Swiss supplies only the external test.

## Two derivations on the same anomaly

Let L, A and S denote mean longitudes of the Moon, lunar apogee and Sun. Let n and a be the rates of L and A. Set M = L − A − π, measured from perigee, and u = A − L. The tabular radius R is 3438. Use the signed interpolated jyā J and its complementary value Jc.

    j = J(u)/R                       ρ = 32/360 − |j|/1080
    B = ρ J(u)                       C = ρ Jc(u)
    k = K/R = hypot(1 + C/R, B/R)
    δ = J⁻¹(B)                       δp = J⁻¹(B/k)
    disk from K = 32′/k

The angular correction δ is the received arc. The projected δp is a separate check suggested by Raṅganātha’s explanation. The two angles can differ by 13.81′ on the primary grid. Their fundamental amplitudes differ by only 0.00483° because the difference largely changes shape within a cycle.

For the speed route, let ΔJ be the positive adjacent difference in the folded sine table. Use s = +1 from 90° inclusive to 270° exclusive in u and −1 elsewhere, following the engine’s boundary convention.

    v = true motion / n = 1 + s (1 − a/n) ρ ΔJ/225
    distance from motion = 1/v       disk from motion = 32′ v
    disk ratio = k v                 fractional disagreement = k v − 1

These relations use no new coefficient. On the interior of a tabular segment, differentiating the received arc gives a separate diagnostic. The epicycle changes with |j| and the inverse sine has its own tabular slope. If ΔJᵢ is the sine difference in the inverse lookup,

    v_local = 1 + s (1 − a/n) (32/360 − 2|j|/1080) ΔJ/ΔJᵢ

At knots either derivative may be one-sided. The independent phase grid uses midpoints. The local derivative is a sensitivity check and is never substituted into the engine.

## Why the gap is genuine

At the two apsides ρ = 4/45, ΔJ = 225 and δ = δp = 0. With s = +1 at perigee and −1 at apogee,

    k = 1 − sρ
    v = 1 + sρ (1 − a/n)
    k v − 1 = −sρ a/n − ρ² (1 − a/n)

The quadratic term survives even in the limiting case of a stationary apogee. No interpolation of the angular correction at these points can make the two distances identical.

| Apsis | K/R | True / mean speed | Disk via K | Disk via speed |
| --- | ---: | ---: | ---: | ---: |
| Perigee | 0.911111 | 1.088137 | 35.12195′ | 34.82040′ |
| Apogee | 1.088889 | 0.911863 | 29.38776′ | 29.17960′ |

Over 3,840 Raṅganātha midpoint samples the RMS disk difference is 0.15428′ and the largest sampled absolute difference is 0.30611′. The maximum fractional gap is 0.8725%. These numbers measure disagreement between the two constructions. They are not observational errors.

## Each rotation calculated independently

For each distance r and angle δ in radians form Z = log r + iδ. Use the same reference clocks throughout. The ordinary anomaly is M and the evection phase is E = 2D − M with D = L − S. For either θ = M or θ = E,

    C₊ = mean(Z exp(−iθ))            C₋ = mean(Z exp(+iθ))
    rθ = C₊ + conjugate(C₋)          lθ = (C₊ − conjugate(C₋))/i

The implementation computes both complex sums and checks them against separate sine and cosine projections of log distance and longitude. Rotation coefficients are dimensionless. The ordinary coefficients below are signed real parts on the independent phase grid. Imaginary parts vanish by symmetry.

| Ordinary anomaly M | C₊ | C₋ | Longitude amplitude | Log-distance amplitude |
| --- | ---: | ---: | ---: | ---: |
| Received arc, triangle | −0.000164684 | −0.088309358 | 5.050318° | 0.08847404 |
| Projected arc, triangle | −0.000206847 | −0.088267194 | 5.045486° | 0.08847404 |
| Received arc, motion | +0.000121993 | −0.088022682 | 5.050318° | 0.08790069 |
| Received arc, local derivative | +0.000288374 | −0.087856300 | 5.050318° | 0.08756793 |

The angular and distance terms nearly cancel in C₊. Changing the distance alone shifts both real coefficients by the same +0.000286676. That takes C₊ through zero. Both tabular witnesses and both apsidal counts give this sign change at 960 and 3,840 samples.

**At evection both coefficients are exactly zero on independent phases.** Hold M fixed. Every construction above keeps Z fixed as D changes. Each average then contains the factor mean(exp(±2iD)) = 0. The code evaluates the two factors independently with 96 elongations. A separate test evaluates the full product grid directly. The small finite-window longitude signal of about 0.000036° is leakage. This argument applies only to the specified functions of M. It does not exclude an independently attested term depending on the solar elongation.

## External check using Swiss positions and speeds

First use geocentric Swiss distance and longitude. Then retain precisely the same Swiss longitude, replacing only distance by the reciprocal of normalized Swiss longitude speed. This isolates the inverse-speed assumption from errors in the SS angle. Both calculations below are external diagnostics. The rotation columns are **means of magnitudes** over 52 decades, since the reference phase drifts.

| Clock and Swiss input | abs C₊ | abs C₋ | Longitude | Log-distance amplitude |
| --- | ---: | ---: | ---: | ---: |
| M, distance | 0.027669559 | 0.082089614 | 6.288737° | 0.05442006 |
| M, inverse speed | 0.000598258 | 0.109160915 | 6.288737° | 0.10856266 |
| E, distance | 0.006209808 | 0.016025853 | 1.274010° | 0.00981605 |
| E, inverse speed | 0.002090459 | 0.020145202 | 1.274010° | 0.01805474 |

Inverse speed overstates log-distance variation by 99.49% at M and 83.93% at E. It suppresses the positive rotation even with the external longitude. Changing a constant distance unit cannot repair this discrepancy because a multiplicative constant adds only a constant to log distance.

A direct check measures the harmonic amplitude of log(distance × normalized speed), called closure in the data. A perfect reciprocal law would give zero. Each series is centered before the Hann-weighted projections. The paired windows use exactly the same instants for both engines.

| UT window | Samples | Swiss gap at M | Swiss gap at E |
| --- | ---: | ---: | ---: |
| 1500–1519 | 4,947 | 0.05414004 | 0.00823880 |
| 1800–1819 | 4,947 | 0.05414326 | 0.00823931 |
| 2011–2030 | 4,947 | 0.05414384 | 0.00823882 |

The two source readings agree far more closely with each other than the inverse-speed approximation agrees with external distance. The tests isolate two obstacles. The distance approximation suppresses one rotation at M, and the equations reviewed here contain no independent D term to generate E. The nonzero Swiss pair remains unexplained by those rules. No bīja, fitted scale or new solar displacement has been introduced.

## Reproduction

Use the repository root. The native stage uses the standard library alone. Each stage checks the [32 frozen files](../../benchmarks/ss-mandocca/freeze.json) on entry and exit. The comparison records the native SHA-256. The offline tests check the original engine’s daily motion, independently difference the angular correction, exercise a failing speed check and verify the archived coefficients.

    export PYTHONPATH=optimized:benchmarks/ss-mandocca:benchmarks/ss-lunar-turns
    dir=benchmarks/ss-karna-motion
    python -S "$dir/karna_motion.py" > "$dir/native.json" 2> "$dir/native.jsonl"
    python "$dir/compare_motion.py" > "$dir/comparison.json" 2> "$dir/comparison.jsonl"
    PYTHONPATH=optimized python -S -m unittest discover -s tests -p 'test_ss_karna_motion.py'

Swiss Ephemeris 2.10.03 via pyswisseph, Moshier, geocentric true positions with speed, mean ecliptic of date, UT. The 189,926 daily samples cover 1500–2009 and 2021–2030. The 14,841 paired instants overlap the daily time span. The comparison checks the two complex evection projections against the prior archives. At every 96th sample a centered longitude difference at ±1/1024 day checks the reported speed. Maximum daily discrepancy was 0.000110° per day. Swiss results are computed reference values, not historical observations.
