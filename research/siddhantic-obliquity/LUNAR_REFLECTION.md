# Can the SS epicycle explain the two lunar signals?

**The proposed solar projection fails a joint test of size and timing.** Its longitude-to-range ratio is 1. Swiss gives 2.26524 at the evection period. The mismatch also appears at the ordinary manda period, where there is no need to assume a solar correction. The test leaves the baseline and all astronomical constants unchanged.

[SS inputs and trials](../../benchmarks/ss-lunar-reflection/ss.json) · [Ordinary manda](../../benchmarks/ss-lunar-reflection/carrier.json) · [Paired comparison](../../benchmarks/ss-lunar-reflection/comparison.json) · [52 decades](../../benchmarks/ss-lunar-reflection/turns.csv)

## 1. What the sources supply

- [SS II.6–8, 34–43, 47–48 and 56–57, with commentaries](https://vishvasa.github.io/jyotiSham/observation/history/hindu/sUrya-siddhAntaH/sarva-prastutiH/02/). The lunar manda correction follows the apogee. The node supplies the argument of latitude and the lunar divisor is trijyā. The special treatment of the conjunction for Mercury and Venus does not apply to the Moon. See the discussion of the lunar inequality in Burgess’s notes following the planetary corrections.
- [SS IV.1–8 and commentaries](https://vishvasa.github.io/jyotiSham/observation/history/hindu/sUrya-siddhAntaH/sarva-prastutiH/04/). The solar and shadow directions are opposite. The text uses motion to compute apparent diameters and event times.
- [Parameśvara, ed. K. S. Shukla, 1957](https://archive.org/details/suryasiddhanta-shukla), Sanskrit pp. 9, 30–32, 36, 58–60. See [the checked readings and variants](MANDA_KARNA.md) and [page register](../../benchmarks/ss-manda-karna/readings.csv). The distance ratio and motion ratio are alternatives. The previously reconstructed triangle uses signed bhujaphala B and koṭiphala C.

The uniform rates, epicycle, node, latitude limit and shadow axis come from this material. **Projecting the rate vectors onto that axis is a new hypothesis.** No reviewed passage specifies that projection, its sign or an extra lunar epicycle. The received model remains the control. Swiss is used only in scoring.

## 2. First check the ordinary manda term

For an angle θ, C₍θ₎ denotes the coefficient in the convention x = Re[C₍θ₎ exp(iθ)]. Define the gain as the magnitude of the longitude coefficient in **radians** divided by that of **log distance**. A constant distance unit cancels. L, S, A and N are the mean Moon, Sun, lunar apogee and ascending node. The ordinary anomaly is M = L − A − 180°.

| 2011–2030, same 4,947 instants | Longitude at M | Log distance at M | Gain | Relative phase |
| --- | ---: | ---: | ---: | ---: |
| Received arc with reconstructed K/R | 5.050318° | 0.088474 | 0.996277 | 90.000° |
| Swiss | 6.288786° | 0.054420 | 2.016916 | 90.003° |

The native angular oscillation is too small while the reconstructed distance oscillation is too large. A common multiplier cannot correct both. Across the three windows the Swiss gain lies between 2.01685 and 2.01692. Using the ordinary manda ratio as the evection multiplier would also miss the Swiss value.

An independent 960-point average over M uses the Raṅganātha recurrence. The printed arc with K gives 0.996277, the projected arc using RB/K gives 0.995324, and the printed arc with K′ = √(R² − B²) + C gives 0.993371. All three with the GRETIL sine witness also lie between 0.993 and 0.997. The last construction is a sensitivity check. The source does not give a choice of three interchangeable equations.

## 3. Test a solar projection with no fitted scale

For X equal to A or N write v = i Ẋ exp(iX). Twice the component of v along the solar line preserves the original term and adds a reflected term. Twice the perpendicular component reverses the added term. Using σ = +1 along the line, −1 across it and 0 for the control, the proposed velocity and its periodic integral are

    vσ = v + σ exp(2iS) conjugate(v)
    Zσ = exp(iX) − σ hₓ exp(i(2S − X))
    hₓ = Ẋ / (2Ṡ − Ẋ)

The factor two follows from the projection identity and preserves the original coefficient. The periodic solution has no added constant. With SS rates, hₐ = 0.05988900 and hₙ = −0.02617581. This construction projects the rotating unit vector, leaving the existing epicycle size law untouched. It uses the mean solar direction.

### Apogee and range

Let ρ be the SS variable lunar epicycle circumference divided by 360°, z₀ = 1 + C/R + i B/R, D = L − S and E = 2D − M. In the moving lunar frame the extra term is

    Δz = σ hₐ ρ exp(−iE)
    Δlog r + i Δλ = log(1 + Δz/z₀)

We add only the change in direction to the received longitude. For fixed M, |Δz/z₀| < 1. Expanding the logarithm gives only negative turns in E. Its first coefficient averaged over anomaly is σ hₐ mean(ρ/z₀), real by symmetry. Its magnitude is 0.00528845, giving 0.303006° in longitude. **The equal magnitudes of the radial and angular coefficients force gain 1 even if the extra circle is resized.** The conclusion applies to this construction.

For a separate linearized disk check, if apparent diameter varies inversely with range and proportionally to speed, then Δλ̇ ≈ −L̇ Δlog r. Integration at the evection frequency gives gain L̇/Ė = 1.164346. Substituting the relative rate (L̇ − Ṡ)/Ė gives 1.077252. This last substitution tests a conjecture about relative motion. Neither estimate supplies the required gain.

### Node and latitude

Write u = λ − N and T = 2(S − N). The leading sine coefficient b₁ of the tangent of tabular SS latitude is 0.07864018. Projecting only that component of the node vector yields

    tan βtrial = tan βSS(u) − σ hₙ b₁ sin(u − T)

The lower component has magnitude 0.00205847. The new term creates no u + T companion in the independent-angle expansion. The [first-order pole formula](LUNAR_INVERSE.md) gives 0.108449°. The full trajectory below uses actual signed directions at the central dates and three hours on either side. This checks how the approximate result changes with actual motion.

The Swiss mean lower component over 52 decades is 0.00257270. Two factors explain the difference in this representation. The fitted Swiss main tangent is 0.09003987 versus 0.07864018 for SS. The lower component as a fraction of the main component is 0.02857290 versus 0.02617581. The input differences remain visible separately. No replacement value is fed into the engine.

## 4. Size and timing must both work

All four directions and both single-effect controls were computed before the comparison. At 2011–2030, projecting both along the Sun line produces an evection phase error of −173.61°. Projecting both perpendicular to it gives a pole phase error of +171.42°. The following mixed choice has the smaller phase errors. This choice was identified after comparison and has no independent textual authority.

| Years | Apogee across, node along | Swiss evection | Evection phase error | Trial pole | Swiss pole | Pole phase error |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 1500–1519 | 0.303004° | 1.274077° | +2.11° | 0.108140° | 0.134950° | −3.42° |
| 1800–1819 | 0.303010° | 1.274114° | +4.58° | 0.108145° | 0.135007° | −6.49° |
| 2011–2030 | 0.303021° | 1.275015° | +6.41° | 0.108184° | 0.135158° | −8.53° |

Semiamplitudes use the existing joint fits. Phase errors are the differences of individual Hann-weighted harmonic phases, in degrees of cycle. They are distinct from a positional error on a particular day. Phase is withheld for coefficients below 0.00001 radian. The unmodified SS trials reproduce both archived angular amplitudes to within 10⁻¹⁰ degree. The apogee-only trial leaves pole variation below 0.0001°. The node-only trial leaves evection below 0.00001°.

## 5. Why a single reflected circle fails

Let r and l be the complex coefficients of log distance and longitude residual in radians at E. The two rotations of their joint signal in the log-distance and longitude plane are

    C₊ = (r + i l)/2         C₋ = conjugate(r − i l)/2
    Δlog r + i Δλ = C₊ exp(iE) + C₋ exp(−iE)

For the reflected epicycle C₊ vanishes analytically at the first harmonic. Across the [52 archived decades](../../benchmarks/ss-lunar-inverse/decades.csv) the mean Swiss magnitudes are 0.006210 and 0.016026. Both are present in every decade. The corresponding mean gain is 2.265236 and the mean phase is 90.0011°. The earlier 2011–2020 calibration gave 2.265275. No calibration enters the prediction.

The two rotations describe the observed signal algebraically. They do not establish two actual epicycles or their physical cause. An independent explanation must supply unequal radial and transverse responses and the signed nodal variation. The SS rules and tested extension have not established both amplitudes.

## Reproduce

Use the repository root. The first two scripts use SS inputs only. The score script uses [the paired geometry](LUNAR_COUPLING.md) and [the earlier Swiss Moshier comparison](LUNAR_INVERSE.md) covering 189,926 daily samples. It does not download data. The 52 decades test the rotation decomposition. Only the three paired windows run the full trial trajectories.

    export PYTHONPATH=optimized:benchmarks/ss-lunar-inverse
    base=benchmarks/ss-lunar-reflection
    python -S "$base/predict.py" > "$base/ss.json"
    python -S "$base/carrier.py" > "$base/carrier.json"
    python -S "$base/compare.py"
    python -S -m unittest discover -s tests -p 'test_ss_lunar_reflection.py'

[Prediction](../../benchmarks/ss-lunar-reflection/predict.py) · [Manda control](../../benchmarks/ss-lunar-reflection/carrier.py) · [Scoring](../../benchmarks/ss-lunar-reflection/compare.py) · [Tests](../../tests/test_ss_lunar_reflection.py)
