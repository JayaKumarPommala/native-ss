# Can shifting the lunar mandocca generate both rotations?

**A shift that depends only on the Sun–apogee angle cannot reproduce the Swiss pair while retaining the SS manda and distance rules.** Such a shift multiplies the magnitudes of both ordinary rotations by the same number between zero and one. Matching the Swiss means would instead require factors of 37.71 and 0.1815.

[Before the experiment](https://github.com/JayaKumarPommala/native-ss/tree/e457895a85c7fe84b3a07ab0ba0360029877ff64) · [32 verified inputs](../../benchmarks/ss-mandocca/freeze.json) · [Native calculations](../../benchmarks/ss-mandocca/native.json) · [Comparison](../../benchmarks/ss-mandocca/comparison.json) · [795 modeled apogees](../../benchmarks/ss-mandocca/apogees.csv)

## Source boundary

- [SS I.29–34 and commentary](https://vishvasa.github.io/jyotiSham/observation/history/hindu/sUrya-siddhAntaH/sarva-prastutiH/01/) gives 488,203 revolutions for the Moon’s forward-moving apogee. We keep the separate 488,211 reading in [Parameśvara, ed. K. S. Shukla, 1957](https://archive.org/details/suryasiddhanta-shukla), Sanskrit p. 9, as a sensitivity check. See the [checked reading register](../../benchmarks/ss-manda-karna/readings.csv). Neither count has been altered.
- [SS II.1–8, 34–49 with Raṅganātha, Parameśvara, Kamalākara and Burgess](https://vishvasa.github.io/jyotiSham/observation/history/hindu/sUrya-siddhAntaH/sarva-prastutiH/02/) describes the moving apsis and computes the lunar equation once from the mean place. II.47 subtracts the apsidal motion to find the rate of the anomaly. II.46 concerns solar time. These passages do not give a separate Sun-dependent equation of the lunar apogee.
- [SS IV.1–8](https://vishvasa.github.io/jyotiSham/observation/history/hindu/sUrya-siddhAntaH/sarva-prastutiH/04/) and [Parameśvara’s IV.2 variant](MANDA_KARNA.md) supply the shadow direction and the disk-to-distance relation used in the reconstruction. Shukla, pp. 30–32 and 58–60, records variant support. The signed triangle K² = (R + C)² + B² remains the same reconstruction used in the [frozen calculation](LUNAR_TURNS.md).

The unmodified model has uniform mean apsidal motion. Its relative angle to the mean Sun changes at Ṡ − Ȧ, and its displacement from that mean motion is zero. The general proof and the two variable-shift trials below are our analysis. No solar displacement formula is attributed to a commentator.

## Two rotations from one shift

Let L, S and A denote the mean longitudes of the Moon, Sun and lunar apogee. M is measured from perigee. Define the solar angle x and the evection angle E using the **unshifted** mean clocks.

    M = L − A − π          x = S − A
    E = 2(L − S) − M = M − 2x    modulo 2π

Let F(M) = log(K/R) + i δ, where δ is the received manda arc in radians. For A shifted by f(x), evaluate F(M − f(x)) from scratch. This moves both bhujaphala and koṭiphala and recalculates the tabular epicycle circumference. The reference clock E does not move with the test input.

Write c₊ and c₋ for the coefficients of F at +M and −M. Average uniformly and independently over M and x. For fixed x substitute u = M − f(x) in the positive coefficient integral. The resulting integrand is F(u) exp(−iu) exp(i[2x − f(x)]). The negative coefficient uses the opposite signs. Thus

    G = mean over x of exp(i[2x − f(x)])
    C₊(E) = c₊ G              C₋(E) = c₋ conjugate(G)
    |G| ≤ 1

The last inequality follows because each exponential has length one. It holds for any periodic real shift of x, including large, asymmetric or nonsinusoidal choices. When G is nonzero the ratio of magnitudes is invariant. A constant shift gives G = 0. This result concerns the independent-angle harmonic. Finite date windows can contain contributions from other frequencies.

| Magnitude | Positive | Negative |
| --- | ---: | ---: |
| Ordinary SS at M, Raṅganātha recurrence | 0.000164684 | 0.088309388 |
| Received SS at E, balanced phases | 0 | 0 |
| Experimental shift at E, either sign | 0.000004934 | 0.002645568 |
| Swiss at E, average of 52 decades | 0.006209808 | 0.016025853 |
| Required multiplier of ordinary SS | 37.7074 | 0.181474 |

The positive-to-negative ratio is 0.001865 for the SS recurrence and 0.387487 for the Swiss means. A change of phase cannot bridge this difference. The two rotations describe the joint angular and log-distance signal.

### Numerical bound

The [implementation](../../benchmarks/ss-mandocca/displacement.py) samples 3,840 anomaly angles for each sine table. To bound the quadrature error let j′ be the largest normalized table slope per radian, ρ the epicycle circumference divided by 360°, and Δρ its span. The derivative magnitude of either normalized triangle component is at most (max ρ + Δρ) j′. K/R is at least 1 − max ρ. These inequalities bound the log-distance derivative. The inverse-jyā slope is bounded over just the segments reached by bhujaphala.

For each product F(M) exp(±iM) a Lipschitz bound is max |F′| + max |F| using these piecewise slope bounds. The average distance to the nearest grid point is π/(2n). Multiplying the two bounds gives a quadrature allowance of 0.000128589 at n = 3,840. Including that allowance, the positive component for either table stays below **0.000294**. The smallest measured Swiss decade gives 0.006208. This allowance covers numerical integration of the chosen SS geometry only.

## A variable angle using SS rates

Keep just the direction of the earlier [reflected apsidal vector](LUNAR_REFLECTION.md). Discard its changing length. With σ = +1 along the solar line and −1 across it,

    h = Ȧ/(2Ṡ − Ȧ)
    f(x) = arg(1 − σ h exp(2ix))

These trials use SS rates and no fitted amplitudes. They give h = 0.05988900, a maximum absolute angular displacement of 3.433442° and |G| = 0.029958. The first angular component of evection is 0.151297°. Reversing σ reverses the signed response. The periodicity of the shift is 205.897889 days and the evection period is 31.811872 days. The two periods measure different things.

### Compare actual distance maxima in each calculation

The SS distance is maximal when the shifted apogee and mean Moon coincide. We solve L − A − f = 0 modulo a turn. For Swiss we bracket local maxima of the geocentric lunar distance on a daily grid with endpoint padding, refine each bracket and verify the distance decreases on both sides. At each maximum we subtract Swiss mean apogee longitude from lunar longitude and wrap to the shortest arc. This makes the comparison specific to the instant of maximum distance. [Swiss documentation, sections 2.2.1–2.2.4](https://www.astro.com/swisseph/swisseph.htm).

Each series uses its own maxima. The event counts agree, with 265 in each interval for each series. The fit uses an intercept and sine and cosine at the fixed SS phase 2x. Amplitudes below are the magnitude of that fitted harmonic. They are distinct from the maximum displacement and from the two rotations above.

| UT years | Received SS | Along trial | Swiss | Swiss residual RMS |
| --- | ---: | ---: | ---: | ---: |
| 1500–1519 | 0° | 3.4314° | 4.5297° | 0.7991° |
| 1800–1819 | 0° | 3.4305° | 4.5253° | 0.7960° |
| 2011–2030 | 0° | 3.4318° | 4.5301° | 0.8035° |

The Swiss fitted sine component is negative in all windows, as in the along trial. The across trial has the opposite sign. None of the fitted Swiss coefficients entered SS. The Swiss apogee and SS mandocca are different constructions. Both series are modeled. Independent historical sightings are still unavailable.

### Validation and diagnostics

The native run completes before [Swiss scoring](../../benchmarks/ss-mandocca/score.py). Fresh Swiss Ephemeris 2.10.03 Moshier calculations used geometric geocentric coordinates of date, without nutation, in proleptic Gregorian UT. Lunar longitudes and distances agreed with all 14,841 paired archive inputs. The 52-decade comparison separately reads the [frozen daily-series coefficients](../../benchmarks/ss-lunar-inverse/decades.csv) for 189,926 dates.

[Native log](../../benchmarks/ss-mandocca/native.jsonl) · [Comparison log](../../benchmarks/ss-mandocca/comparison.jsonl) · [Logger](../../benchmarks/ss-mandocca/diagnostics.py) · [Tests](../../tests/test_ss_mandocca.py)

Each run verifies the manifest and input hashes before and after computation. Failures include the stage and an error code. A dated SS failure includes the trial window, row and JD. Guards cover reversed phases, invalid ranges, archive drift, Swiss flags, missing events, invalid brackets and singular harmonic fits. Tests inject bad inputs and check the logged codes. The recorded warning ANGLE_ONLY_TEST reports an insufficient model. Neither execution logged an error.

Run from the repository root. Only the scoring command requires pyswisseph. The last command replays the archive offline.

    export PYTHONPATH=optimized:benchmarks/ss-lunar-inverse
    base=benchmarks/ss-mandocca
    python -S "$base/diagnostics.py"
    python -S "$base/displacement.py" > "$base/native.json" 2> "$base/native.jsonl"
    python "$base/score.py" > "$base/comparison.json" 2> "$base/comparison.jsonl"
    python -S -m unittest discover -s tests -p 'test_ss_mandocca.py'

The exclusion applies to shifting the argument of a fixed manda function by a function of the relative solar angle alone. It leaves open a separate change in the radial or transverse response or a rule that also depends on the lunar anomaly. The reviewed sources have not supplied that additional relation.
