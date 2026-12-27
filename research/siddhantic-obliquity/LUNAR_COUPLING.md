# Where the solar and lunar terms combine

**Both target periods appear in the Moon’s squared distance from the Sun–Earth line.** The distance is a geometric output. When we retain the signed coordinates and recover the orbit, the same computation adds no evection to lunar longitude and no periodic change to the limiting latitude. The reviewed rules do not determine nonzero physical angular amplitudes.

[Results](../../benchmarks/ss-lunar-coupling/summary.json) · [SS calculation](../../optimized/ss_accuracy/lunar_coupling.py) · [External comparison](../../benchmarks/ss-lunar-coupling/compare.py) · [Tests](../../tests/test_ss_lunar_coupling.py)

## Which quantities feed back?

| Passage | Dependency | What is updated |
| --- | --- | --- |
| [I.68–70](https://vishvasa.github.io/jyotiSham/observation/history/hindu/sUrya-siddhAntaH/sarva-prastutiH/01/) and [II.1–8, 34–43, 56–58](https://vishvasa.github.io/jyotiSham/observation/history/hindu/sUrya-siddhAntaH/sarva-prastutiH/02/) | The apogee gives a manda correction. Corrected longitude minus the node gives the argument of latitude. | Longitude affects latitude. The lunar divisor in II.57 is trijyā. The rule does not use a changing lunar distance as that divisor. |
| Raṅganātha on the epicycle components in II and [Parameśvara in Shukla’s edition](https://archive.org/details/suryasiddhanta-shukla), pp. 30–32, 36 and 58–60 | Bhujaphala and koṭiphala support a reconstructed hypotenuse K. The printed IV.2 uses R/K for apparent diameter. | The variation in K and the angular correction have a common argument. The distance and motion rules are alternatives. See the [variant notes and geometric alternatives](MANDA_KARNA.md). |
| [IV.1–13](https://vishvasa.github.io/jyotiSham/observation/history/hindu/sUrya-siddhAntaH/sarva-prastutiH/04/) and [VI.6–8](https://vishvasa.github.io/jyotiSham/observation/history/hindu/sUrya-siddhAntaH/sarva-prastutiH/06/) | The shadow is opposite the Sun. Disk sizes, lunar latitude and relative motion enter eclipse calculations. | Shadow position, contact times and the drawing change. A reversed sign on the diagram does not reverse the node. |
| [V.9–16](https://vishvasa.github.io/jyotiSham/observation/history/hindu/sUrya-siddhAntaH/sarva-prastutiH/05/) | Relative solar and lunar motion and observer geometry enter parallax. | Local apparent position and time change. A geocentric orbit must be compared before local parallax. |
| [XI.6–12 and Burgess’s explanation](https://vishvasa.github.io/jyotiSham/observation/history/hindu/sUrya-siddhAntaH/sarva-prastutiH/11/), Shukla p. 104 | The iteration changes the Moon, Sun and node together until the declinations agree. | This is genuine feedback in the search for the event time. The lunar node moves backward over the same time increment. |

The last case is particularly easy to misinterpret. If the trial lunar displacement is Δλ and the local rates are vₘ, vₛ and the positive magnitude vₙ of nodal regression, the update is

    Δt = Δλ/vₘ       ΔSun = vₛ Δt       Δnode = −vₙ Δt

The iteration moves all three bodies to another instant. It gives no extra displacement at the **same** instant. The event called pāta in XI and the lunar node śaśāṅkapāta in XI.11 play different roles.

## Deriving the two geometric coefficients

The following calculation extends the shadow axis of IV.6 to all elongations as a diagnostic. It is our geometric deduction. It is not a quoted SS rule for eclipse magnitude or a force law. No other astronomical system supplies a coefficient.

Let L, A and N be mean lunar longitude, apogee and ascending node. Let s be the Sun’s longitude. Define

    M = L − A − 180°          D = L − s             F = L − N
    δ = manda(A − L)          λ = L + δ             u = F + δ
    β = 270′ J(u)/R           ψ = λ − s             q = K/R
    E = 2D − M                E₊ = 2D + M           T = 2(s − N)

J is the signed tabular jyā and R = 3438. The principal reconstruction uses K² = (R + C)² + B² with signed koṭiphala C and bhujaphala B. For example, at either node β vanishes regardless of K. A point displaced in longitude from the node can still have nonzero latitude even when its manda correction vanishes.

Place the x axis along the Sun in the ecliptic. With W = q²/mean(q²), the squared perpendicular distance in units of the mean squared radius is

    (x, y, z) = q (cos β cos ψ, cos β sin ψ, sin β)
    P = (y² + z²)/mean(q²)
      = W [sin² ψ + sin² β cos² ψ]

This is distance from an infinite line. It treats the solar and anti-solar directions symmetrically. P alone cannot distinguish an eclipse of the Sun from one of the Moon. Nor can it preserve the signs of y and z.

Write Y(u) = sin² β, Y₀ = mean(Y), Y₂ = 2 mean(Y cos 2u). Let H₂ be the corresponding cosine coefficient of sin² ψ, equal to −1/2 for continuous coordinate projection. With tabular projection, use (J/R)² for each squared sine and the complement 1 − (J/R)² for the squared cosine. Average separately over M, u and ψ. Since E = 2ψ − 2δ − M and T = 2u − 2ψ, the signed cosine coefficients of P are

    C(E)  = H₂ (1 − Y₀) mean[W cos(2δ + M)]
    C(E₊) = H₂ (1 − Y₀) mean[W cos(2δ − M)]
    C(T)  = −H₂ Y₂ / 2

For C(E), averaging over u first leaves only the second harmonic in ψ paired with the anomaly. For C(T), averaging over M first removes W because its mean is one. Multiplying the two second harmonics then produces the difference angle 2u − 2ψ. The manda angle cancels from this difference. These terms owe their existence to the projection.

### Controlled comparisons

Signed coefficients below are **dimensionless**. The primary run uses the Raṅganātha recurrence for the SS orbit and continuous coordinate projection. Changing one input at a time is a diagnostic only.

| Calculation | C(E) | C(E₊) | C(T) |
| --- | ---: | ---: | ---: |
| Full reconstruction | +0.087354 | −0.000176 | −0.000769 |
| Hold radius fixed | +0.043767 | −0.043767 | −0.000769 |
| Omit the manda angle, retain distance | +0.043759 | +0.043759 | −0.000769 |
| Set latitude to zero | +0.087624 | −0.000176 | 0 |
| Alternative K preserving the printed sine | +0.087481 | +0.000289 | −0.000769 |
| SS tabular projection | +0.087316 | −0.000176 | −0.000769 |
| GRETIL sine witness, continuous projection | +0.087342 | −0.000176 | −0.000769 |

**The two effects reinforce at E and nearly cancel at E₊.** The sign of the small remainder changes for the alternative distance, so its sign is not a robust inference about the orbit. Removing latitude eliminates C(T) in the independent phase average. The controls are nonlinear and need not add exactly.

The separated sums use 960 equally spaced points per circle. Doubling the resolution changes the coefficients by less than 0.0000007. A direct three-angle sum on a 96 × 96 × 96 grid checks the factorization for continuous and tabular projection at that same resolution.

## What happens to the requested angular amplitudes?

Use all three signed components. The inverse gives λ = s + atan2(y,x) and β = atan2(z,√(x²+y²)). Distance cancels. With the lunar anomaly fixed, changing only solar phase leaves δ unchanged. Away from a node the recovered scale βR/J(u) stays at 270′. The [matched-anomaly calculation](../../optimized/ss_accuracy/manda_karna.py) tests 96 starts across three cycles with each sine witness. The explicit evection and latitude-scale modulation in these rules are **both 0°**. This is a statement about the model. There is no independent determination of the physical nonzero amplitudes from these inputs.

### Same dates, two different outputs

The [twenty-phase schedule](LUNAR_RESAMPLING.md) supplies 4,947 dates per window. Each model uses its own Sun and Moon in the same internal ecliptic frame. The external control uses [Swiss Ephemeris](https://www.astro.com/swisseph/swephprg.htm) 2.10.03, Moshier, true geocentric positions without nutation, proleptic Gregorian UT. Each series uses its own mean squared radius for normalization. No conversion between yojanas and AU is needed.

First measure P at the fixed **mean SS clocks** with a mean-subtracted Hann window. These are nonnegative magnitudes. They differ slightly from the signed independent-angle calculation because actual solar longitude varies relative to the mean and the windows are finite.

| UT years | SS P at E | Swiss P at E | SS P at T | Swiss P at T |
| --- | ---: | ---: | ---: | ---: |
| 1500–1519 | 0.087228 | 0.071784 | 0.000771 | 0.001792 |
| 1800–1819 | 0.087224 | 0.071782 | 0.000773 | 0.001792 |
| 2011–2030 | 0.087229 | 0.071787 | 0.000767 | 0.001789 |

In 2011–2030 the flat control, which removes latitude but retains the actual distance and longitude, leaves only 0.00000545 at T in SS. The corresponding Swiss control retains 0.00093006. Thus the difference also involves the projected in-plane motion. The magnitude alone does not identify a cause. In particular, the SS projection at E exceeds the Swiss value even though the SS longitude term at E is nearly absent.

Next reconstruct the angles and local pole using directions three hours either side of each instant. Repeat the prior expanded angular fits. These are semiamplitudes **in degrees**.

| UT years | SS evection | Swiss evection | SS pole variation | Swiss pole variation |
| --- | ---: | ---: | ---: | ---: |
| 1500–1519 | 0.00000304° | 1.274077° | 0.00003224° | 0.134950° |
| 1800–1819 | 0.00000436° | 1.274114° | 0.00002809° | 0.135007° |
| 2011–2030 | 0.00000366° | 1.275015° | 0.00003351° | 0.135158° |

The maximum recovered longitude error is below 10⁻¹²°. Small SS projections reflect sampling, tabulation and the distinction between a trajectory pole and a fixed latitude scale. Using the dimensionless coefficients above as corrections in degrees would introduce an unsupported scale. A physical determination still needs an independent motion rule or [timed measurements](LUNAR_PHASES.md).

## Reproduce

    export PYTHONPATH=optimized
    python -S benchmarks/ss-lunar-coupling/compare.py --ss-only
    python -S -m unittest discover -s tests -p 'test_ss_lunar_coupling.py'
    python benchmarks/ss-lunar-coupling/compare.py

Only the last step requires pyswisseph 2.10.3.2. The native calculation completes before Swiss is imported. Join each geometry file to its corresponding earlier sample file by exact jd_ut_fraction. The geometry files supply latitude, solar longitude and radius. The earlier files supply lunar longitude and local pole.

| Start | Geometry | Original directions |
| --- | --- | --- |
| 1500 | [CSV](../../benchmarks/ss-lunar-coupling/geometry-1500.csv) | [CSV](../../benchmarks/ss-lunar-phases/resampled-1500.csv) |
| 1800 | [CSV](../../benchmarks/ss-lunar-coupling/geometry-1800.csv) | [CSV](../../benchmarks/ss-lunar-phases/resampled-1800.csv) |
| 2011 | [CSV](../../benchmarks/ss-lunar-coupling/geometry-2011.csv) | [CSV](../../benchmarks/ss-lunar-phases/resampled-2011.csv) |
