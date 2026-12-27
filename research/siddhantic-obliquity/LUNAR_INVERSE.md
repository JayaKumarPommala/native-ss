# Recovering lunar evection from range and pole variation from directions

**The two oscillations can be reconstructed from Swiss data. The same calculation on SS positions gives almost zero.** This separates a limitation in the input series from the geometry of the earlier projection. All inverse coefficients stay in the benchmark. There is no change to an SS constant, epoch or production calculation.

[Code](../../benchmarks/ss-lunar-inverse/invert.py) · [Summary](../../benchmarks/ss-lunar-inverse/summary.json) · [All 52 test decades](../../benchmarks/ss-lunar-inverse/decades.csv) · [Tests](../../tests/test_ss_lunar_inverse.py)

## Results on different dates

We set the range conversion once from 2,474 Swiss positions on the SS schedule in 2011–2020. The inclination calculation uses no fitted pole coefficient. Each held-out decade supplies its own measured range and directions. We compared the estimates against Swiss longitude and the Cartesian position–velocity pole at 00 UT each day. There are 51 decades from 1500 through 2009 and one from 2021 through 2030. The single year 2010 falls outside the complete blocks. The test uses 189,926 samples. Each decade has equal weight in the table.

| Semiamplitude | Mean reconstruction | Mean Swiss reference | Mean absolute amplitude error | Worst amplitude error | Worst error including phase |
| --- | ---: | ---: | ---: | ---: | ---: |
| Evection | 1.274031° | 1.274010° | 0.000037° | 0.000106° | 0.000353° |
| Local pole variation | 0.135282° | 0.135068° | 0.000214° | 0.000411° | 0.000414° |

The last column measures the magnitude of the difference between two complex coefficients. Evection peaks in error including phase in 1570–1579 and the pole estimate in 1670–1679. Errors apply only to these two harmonics. The inputs and references come from the same ephemeris. This experiment does not predict a daily position from SS or certify a historical observation.

## What is missing in SS?

We evaluated the same inverse on 14,841 paired dates in six ten-year blocks from 1500–1519, 1800–1819 and 2011–2030. The following means include the calibration block. They serve as controls only. [SS records](../../benchmarks/ss-lunar-inverse/native.csv) · [Matching Swiss records](../../benchmarks/ss-lunar-inverse/matched.csv)

| Input or result | SS | Swiss |
| --- | ---: | ---: |
| Log distance at the evection phase | 0.000003793 | 0.009816812 |
| Latitude tangent at u − T | 0.000000090 | 0.002572280 |
| Evection inferred from range | 0.000492° | 1.274131° |
| Pole variation inferred from directions | 0.000005° | 0.135260° |

The previous [solar-axis calculation](LUNAR_COUPLING.md) combined radius with a changing direction. Squaring and projecting produced both periods even with an almost absent range oscillation at the evection phase. Testing range and signed latitude directly locates the missing coefficients before that projection. Short windows leak some power from neighboring frequencies. These small SS values are not explicit terms in the equations.

## 1. Longitude from distance

Use the unchanged SS mean Moon L, mean Sun S, lunar apogee A and node N. With M = L − A − 180°, D = L − S and T = 2(S − N), the evection angle is E = 2D − M. For each series x use the complex coefficient

    C(x,θ) = 2 Σ w (x − weighted mean x) exp(−i θ) / Σ w
    wⱼ = 1 − cos(2π j / (n − 1))

The sign convention is x ≈ Re[C exp(iθ)]. Angular series use radians internally. A change of distance units adds a constant to log r, which disappears on centering. Subtracting mean lunar longitude and centering the wrapped residual removes a constant frame offset. All clocks come from the same [SS phase function](../../optimized/ss_accuracy/lunar_phases.py). There is no frequency search.

    G = C(wrap(λ − L), E) / C(log r, E)       in 2011–2020 only
    G = −0.000324822 + 2.265274581 i
    Ĉ(evection) = G C(log r, E)                on separate dates

[Calibration record](../../benchmarks/ss-lunar-inverse/calibration.csv). The measured factor has magnitude 2.265275 and phase +90.0082°. It is an empirical relationship in Swiss data. The SS text and the distance projection have not supplied this gain. No longitude values from the test interval are used in the range estimate. A control using a linearized inverse-square speed rule would give G = 2i L̇ / Ė = 2.328691i. Its mean error including phase is 0.035688°. See the earlier [disk and speed analysis](LUNAR_REVERSE.md) for why a distance-only rule can fail.

## 2. Pole variation from directions

Let u = λ − N use the measured lunar longitude and SS node. In each interval solve for the three complex numbers a, b and c by simultaneously fitting six sine and cosine columns to measured latitude β.

    tan β ≈ Im[a exp(iu) + b exp(i(u − T)) + c exp(i(u + T))]

A common change of longitude origin rotates a and b together. Their relative phase survives. Over the test decades mean |b| is 0.00257270 and mean |c| is 0.00000950. The smaller component is included in the fit to separate it. The approximation below uses the dominant difference term alone.

For a direction proportional to (cos λ, sin λ, z) with z = tan β, the normal given by its cross product with the derivative in λ satisfies

    tan² I = z² + (dz/dλ)²

Here I is the local pole tilt. Take λ̇ ≈ L̇, let k = 1 − Ṅ/L̇ and h = Ṫ/L̇, and rotate the phase so the first sine is real. Differentiating the two retained sines multiplies their cosines by k and k − h. To first order in the small difference term, the slow cross term in tan² I has factor 1 + k(k − h). Expanding the square root around |a|, approximating the unperturbed direction as a circle, and dropping products of the small rate ratios gives

    [1 + k(k − h)] / 2 ≈ 1 − Ṅ/L̇ − Ṫ/(2L̇) = 1 − Ṡ/L̇
    Ĉ(I,T) ≈ (1 − Ṡ/L̇) conjugate(b) a / [|a| (1 + |a|²)]

The denominator includes the derivative of arctan. The SS rate factor is 0.925199126. This first-order approximation omits the small upper component, the variation in longitude speed and higher-order terms. It uses measured directions and does not require the velocity pole to obtain the coefficient. The pole is used only for scoring. This derivation is our analysis, separate from the source rules.

## Evidence and reproduction

- [SS II.34–43 and II.56–57 with commentaries](https://vishvasa.github.io/jyotiSham/observation/history/hindu/sUrya-siddhAntaH/sarva-prastutiH/02/) and [SS IV.1–5](https://vishvasa.github.io/jyotiSham/observation/history/hindu/sUrya-siddhAntaH/sarva-prastutiH/04/). See [the printed readings](MANDA_KARNA.md) for Parameśvara, variant readings and the reconstruction of K/R.
- [Swiss Ephemeris programming reference](https://www.astro.com/swisseph/swephprg.htm). The replay used Swiss 2.10.03 Moshier via pyswisseph 2.10.3.2, true geocentric ecliptic coordinates of date without nutation. The test reference uses the acute inclination of the normal from Cartesian position crossed with velocity. The paired archives use the earlier three-direction pole. Dates are proleptic Gregorian UT.
- [Paired geometry and direction files](LUNAR_COUPLING.md#reproduce). The decimal CSV coefficients use radians for angular signals. The real and imaginary parts of a, b and c are saved as main, lower and upper. Offline tests replay the paired inputs and score every held-out coefficient. The full command regenerates all daily samples from Swiss.

    export PYTHONPATH=optimized
    python -S -m unittest discover -s tests -p 'test_ss_lunar_inverse.py'
    python benchmarks/ss-lunar-inverse/invert.py

An independent SS determination would require evidence fixing the range coefficient and the signed latitude component at u − T. The benchmark leaves historical amplitudes unset.
