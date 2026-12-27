# What radial and transverse motion explain about lunar distance

**Allowing for radial motion and latitude does not recover lunar evection.** The combined projection term in the Swiss replay has amplitude 0.000347 at evection. The variation in total geocentric speed has amplitude 0.008585, about 25 times larger. The SS reconstruction has radial motion, but the longitude and distance rules examined here have no independent solar elongation term.

[Native calculations](../../benchmarks/ss-lunar-velocity/native.json) · [Swiss replay](../../benchmarks/ss-lunar-velocity/comparison.json) · [SS log](../../benchmarks/ss-lunar-velocity/native.jsonl) · [Swiss log](../../benchmarks/ss-lunar-velocity/comparison.jsonl)

## Source evidence

- [SS XII.81–85 with Raṅganātha](https://vishvasa.github.io/jyotiSham/observation/history/hindu/sUrya-siddhAntaH/sarva-prastutiH/12/) obtains daily travel and the conversion from orbital circumference to angular motion. For the Moon, 324,000 yojanas per circuit divided by 21,600 arcminutes gives 15 yojanas per arcminute on the mean circle. This fixes a mean scale. Applying a constant speed to the instantaneous three-dimensional path is an additional hypothesis.
- [SS II.34–39, 43, 47–49, 56–57 and commentaries](https://vishvasa.github.io/jyotiSham/observation/history/hindu/sUrya-siddhAntaH/sarva-prastutiH/02/) supplies the manda components, a single lunar correction, the tabular rate rule and lunar latitude relative to the node. The local derivatives below follow the piecewise interpolated positions. The traditional daily rate is kept separate in the [earlier motion comparison](KARNA_MOTION.md).
- [SS IV.1–3, Burgess’s note following IV.3 and Kamalākara’s Sauravāsanā](https://vishvasa.github.io/jyotiSham/observation/history/hindu/sUrya-siddhAntaH/sarva-prastutiH/04/) connects apparent size with angular motion. Kamalākara gives an inverse-speed distance relation. Burgess points out that the tangent to an eccentric circle is perpendicular to the radius from its own center. It can have a component along the line from Earth. That distinction motivates this test.
- [Parameśvara, ed. K. S. Shukla, 1957](https://archive.org/details/suryasiddhanta-shukla), Sanskrit pp. 30–32, 36 and 58–60, gives the alternative disk scaling by the manda hypotenuse. See the [printed variants](../../benchmarks/ss-manda-karna/readings.csv) and [triangle reconstruction](MANDA_KARNA.md). The two disk corrections are alternatives.

The derivatives, orthogonal components and harmonic analysis are our mathematical tests of these readings. The sources above do not specify this vector analysis or an additional lunar speed law. No Swiss value enters the SS calculations.

## Reconstruct the motion

Let L, S, A and N be the mean longitudes of Moon, Sun, lunar apogee and ascending node. Use the frozen rates, n = L̇, and M = L − A − π. All angles in the calculation are in radians. With u = π − M, R = 3438, j = J(u)/R and c = J(u + π/2)/R,

    ρ = 32/360 − |j|/1080
    b = ρj                       x = 1 + ρc
    r = K/R = hypot(x,b)         δ = J⁻¹(R b)
    λ = L + δ                    β = βmax J(λ − N)/R

The model uses the existing 270′ lunar latitude limit. Differentiating inside each linear jyā interval gives

    ṙ/r = (x ẋ + b ḃ)/(x² + b²)
    λ̇ = n + R ḃ × local slope of J⁻¹
    β̇ = βmax J′(λ − N) (λ̇ − Ṅ)/R

The derivative includes the change in ρ. Both the forward and inverse table slopes matter. The tests independently difference three-dimensional Cartesian positions calculated by the frozen engine.

## Separate motion toward Earth from motion across the sky

Positive radial velocity points away from Earth. The two transverse components are east and north. In a consistent distance unit per day,

    radial = ṙ                east = r λ̇ cos β        north = r β̇
    transverse = hypot(east,north)
    path speed V = hypot(transverse,radial)

Define q = transverse/r and p = V/r. The following identity is exact for positive longitude speed, with distance expressed in any fixed reference unit.

    log r = log(n/λ̇) + log(λ̇/q) + log(q/p) + log(V/n)
               inverse      latitude     radial      path speed

Changing the reference unit adds a constant that is removed before projection. The radial term equals one half of log(1 − (ṙ/V)²). This explains why a noticeable radial velocity can give only a small change in an angular-speed estimate. Its leading effect is quadratic. The first three terms retain the velocity direction and assume constant path speed up to normalization. This is a diagnostic because the direction uses ṙ/r. It cannot reconstruct unknown distance from longitude alone.

## Independent derivation of the two rotations

Use Z = log r + iδ. Its time derivative W = ṙ/r + i(λ̇ − n) uses the fractional radial rate and the longitudinal part of transverse motion. Northward motion enters the speed decomposition, not the definition of a longitude residual. For phase θ advancing at ω,

    C₊ = mean(W exp(−iθ)) / ( iω)
    C₋ = mean(W exp(+iθ)) / (−iω)

This follows by integrating each periodic component by parts. Each sum is computed independently. A second calculation integrates Z directly. A two-point Gauss rule subdivides 100 smooth intervals, including the inverse-jyā joins, at three resolutions. The largest disagreement between the two methods at 3,200 points is below 2.2 × 10⁻¹⁴ for both tabular witnesses.

For the ordinary anomaly θ = M, the Raṅganātha calculation gives signed C₊ = −0.000164684 and C₋ = −0.088309368. At evection θ = E = 2D − M with D = L − S. At fixed M both ṙ/r and λ̇ − n remain fixed as D varies. Each integral contains the vanishing average of exp(±2iD). Neither the node nor the latitude changes that result. The calculation checks 96 independent elongations. The exact zeros refer to uniform phases.

| Clock and source | Positive magnitude | Negative magnitude | Longitude semiamplitude |
| --- | ---: | ---: | ---: |
| M, SS velocity | 0.000164684 | 0.088309368 | 5.050318° |
| M, Swiss velocity | 0.027669512 | 0.082089475 | 6.288727° |
| M, Swiss position | 0.027669559 | 0.082089614 | 6.288737° |
| E, SS velocity | 0 | 0 | 0° |
| E, Swiss velocity | 0.006209797 | 0.016025826 | 1.274007° |
| E, Swiss position | 0.006209808 | 0.016025853 | 1.274010° |

Rotation magnitudes are dimensionless. Longitude semiamplitude is the magnitude of C₊ − conjugate(C₋) converted to degrees. The Swiss values are arithmetic means of magnitudes across 52 decades. The input clocks remain those of SS.

## External speed test

The comparison uses the same Swiss positions and velocities throughout. All entries below are harmonic amplitudes in natural-log units. Combine complex coefficients before taking magnitudes. The individual magnitudes need not add.

| Swiss diagnostic | Ordinary anomaly | Evection |
| --- | ---: | ---: |
| Actual log distance | 0.05442006 | 0.00981605 |
| Latitude term | 0.00000956 | 0.00002541 |
| Radial term | 0.00010137 | 0.00037203 |
| Combined projection | 0.00009222 | 0.00034662 |
| Log distance assuming constant path speed | 0.10865484 | 0.01840137 |
| Path speed term omitted by that assumption | 0.05423479 | 0.00858532 |

Even the smallest decade's path-speed term exceeds the largest decade's combined projection term at both clocks. The roughly 25-fold ratio at E measures harmonic magnitudes. It is not a fitted multiplier or a causal explanation of variable speed.

| Paired years | SS peak absolute radial fraction | Swiss peak absolute radial fraction | Swiss projection at E | Swiss speed at E |
| --- | ---: | ---: | ---: | ---: |
| 1500–1519 | 8.710% | 7.168% | 0.00034660 | 0.00858541 |
| 1800–1819 | 8.706% | 7.169% | 0.00034659 | 0.00858591 |
| 2011–2030 | 8.712% | 7.150% | 0.00034663 | 0.00858545 |

Fractions are sampled maxima of |ṙ|/V, not fractions of the discrepancy. These windows use 4,947 paired instants each. The SS reconstruction already has a larger peak radial fraction in all three windows. Increasing radial motion alone has no support from this comparison.

## Reproduction and limits

From the repository root run the native stage first. Both stages verify the [32 frozen inputs](../../benchmarks/ss-mandocca/freeze.json) before and after execution. The external stage records the SHA-256 of the native results.

    export PYTHONPATH=optimized:benchmarks/ss-mandocca:benchmarks/ss-lunar-turns
    dir=benchmarks/ss-lunar-velocity
    python -S "$dir/velocity.py" > "$dir/native.json" 2> "$dir/native.jsonl"
    python "$dir/swiss_velocity.py" > "$dir/comparison.json" 2> "$dir/comparison.jsonl"
    PYTHONPATH=optimized python -S -m unittest discover -s tests -p 'test_ss_lunar_velocity.py'

Swiss Ephemeris 2.10.03 via pyswisseph, Moshier, geocentric true positions and speeds, mean ecliptic of date, UT. The 189,926 daily samples cover 1500–2009 and 2021–2030. The 14,841 paired dates overlap this time span. The replay checks prior complex coefficients and compares all three reported rates with centered differences every 96th sample.

For finite windows, w is a Hann weight vanishing at both ends. Replace W under the sum by wW + w′(Z − weighted mean Z) and normalize by the sum of w. This removes the window derivative term in integration by parts. The finite-window velocity check therefore also uses positions. Discrete quadrature and slope jumps can still cause leakage. The largest paired SS discrepancy at E between rate and position coefficients is 5.54 × 10⁻⁶ or less. The corresponding maximum Swiss daily discrepancy is below 2.4 × 10⁻⁷. The independent phase integral determines the SS zero. The nonzero Swiss rotations remain unexplained by the reviewed equations. No measured amplitude, bīja or extra physical constant was introduced.
