# Solar motion and the solstice clock

The SS clock measures a ratio. How should it be converted to an angle when the Sun moves during the measurement? We keep the received rule and test two geometric deductions alongside it. The deductions use only SS geometry and commentary. Swiss Ephemeris is confined to the external experiment.

## 1. Source audit

| Source | What it supplies | How it is used |
| --- | --- | --- |
| [SS I.11–12 and XIII.23](https://gretil.sub.uni-goettingen.de/gretil/corpustei/transformations/html/sa_sUryasiddhAnta.htm) | 21,600 prāṇas per sidereal turn and a sinking bowl | A common count scale cancels within a pair. Absolute flow and gravity remain unknown. |
| [II.15–33 and Burgess, printed p. 61](https://vishvasa.github.io/jyotiSham/observation/history/hindu/sUrya-siddhAntaH/sarva-prastutiH/02/) | Jyā, versed sine, linear interpolation and the half-chord construction | Burgess attributes the half-arc construction to the commentary used by Davis, Asiatick Researches II, p. 247. This is indirect evidence. He distinguishes it from the base text and Raṅganātha. |
| [II.28, 47–58 and 64–68](https://gretil.sub.uni-goettingen.de/gretil/corpustei/transformations/html/sa_sUryasiddhAnta.htm) | Declination, anomaly-dependent motions, latitude and Moon–Sun separation | Advance the solar longitude over one day. Track lunar motion and latitude separately. |
| [II.59–63, Raṅganātha and Kamalākara](https://vishvasa.github.io/jyotiSham/observation/history/hindu/sUrya-siddhAntaH/sarva-prastutiH/02/) | Own day, āhorātra quarter, day radius, equinox shadow and cara | Preserve the source reading as a separate result. The two additional inversions are our deductions. |
| [III.8, 11–17, 34–45](https://vishvasa.github.io/jyotiSham/observation/history/hindu/sUrya-siddhAntaH/sarva-prastutiH/03/) | Turning points, gnomon triangle, hour angle and Laṅkā ascensions | Use the signed equinox shadow on a 12-aṅgula staff, or derive it from latitude. |
| [XIII.14–15](https://gretil.sub.uni-goettingen.de/gretil/corpustei/transformations/html/sa_sUryasiddhAnta.htm) | The equator, local horizon and diurnal circle on the sphere | Interpret the horizon offset as an arc on the relative turn. |

## 2. What changes

Let D and N be day and following night counts at one common clock rate. Let A = (D − N)/(D + N), q = signed equinox shadow / 12, J = jyā, K = complementary jyā and R = 3438. Positive q means north latitude.

**Literal calculation.** II.59 uses P = 21600 + v U / 1800 prāṇas. The Sun's signed daily motion v is in arcminutes and U = 1935 is the Laṅkā rising time on either side of either solstice. II.60–63 give D = P/2 + 2c and N = P/2 − 2c in prāṇas. Hence c = PA/4 prāṇas, converted to PA/240 degrees under the one-minute-per-prāṇa convention. The native inverse reproduces its own forward rule exactly for the tested rational cases. Neither the previous period band nor the original tables were changed.

**Relative turn.** During a uniform relative revolution the two arcs above and below the horizon are 180° + 2C and 180° − 2C. Taking their normalized difference gives C = 90° A. Equivalently the factor converting elapsed prāṇas into relative angle is 360° / P. The solar advance is already in the measured interval. We solve J(C)/R = q J(δ)/K(δ). The turning-point tilt is the magnitude of δ. If the shadow interval includes zero, there is no stable latitude leverage.

**Shadow and jyā.** The III.16–17 triangle gives q = J(φ) / √(R² − J(φ)²). At 24° the original table gives 5.336517164 aṅgulas on the staff. Repeated chord bisection gives 5.342744224. The geometric path bisects a quadrant by normalizing the sum of the two endpoint radius vectors. This is the right-triangle half-chord construction extended to successive subarcs. It uses square roots and ratios with 50 decimal working digits and 56 bisections, without imported trigonometric constants. A measured shadow bypasses the latitude calculation. The original linear interpolation and inverse are still available. Subdivision precision does not imply observation precision.

## 3. The Sun moves between crossings

The simple reduction freezes declination. A second inversion requires the observed time of the turning point relative to the first sunrise and the measured sunrise interval in days. Use t₁, t₂, t₃ for the offsets of sunrise, sunset and next sunrise from the turning point. With a constant SS daily rate v over this short span, the distance from the solstice in degrees is |v tᵢ|/60.

Inverting the proportional relation in II.28 for an unknown signed peak E gives J(δᵢ) = J(E) K(v tᵢ/60)/R. The predictive constant 1397 is unchanged in the original model. Here the measured quantity is the unknown maximum itself. Apply the horizon triangle to each δᵢ to obtain signed offsets C₁, C₂, C₃. The daylight arc is 180° + C₁ + C₂, and the following night covers 180° − C₂ − C₃. Consequently

    A = (C₁ + 2C₂ + C₃) / (360° + C₁ − C₃)

Start at C = 90° A and add one quarter of the residual after cross multiplication to the trial peak offset. Stop when the angular residual falls below 10⁻¹² degrees or report nonconvergence after twelve steps. This is our numerical inversion. It assumes uniform relative hour-angle progression, a constant local solar rate, a common clock scale and an ordinary horizon. The optional moving result is a central estimate. The count and shadow bounds only describe the simpler relative-turn estimate.

## 4. Relative orbital motion

Earth is the observer. The [native phase and correction trace](../../optimized/ss_accuracy/planet_rules.py) distinguishes manda, śīghra and the node. It uses the TRIJYA branch for the five planets. A single rule based on proximity to the Sun cannot give these geocentric rates. At native days 90 and 270 the Raṅganātha solar manda anomalies are 348.43° and 171.02°, with geocentric solar rates 56.9084′ and 61.3968′ per day.

Compute Moon–Sun elongation modulo one revolution and subtract their signed bhuktis for the relative rate. A shared longitude origin cancels. Lunar latitude uses the lunar node. II.58 keeps solar declination separate. No lunar force term has been inserted into solar day length.

## 5. External comparison

[Swiss Ephemeris 2.10.03](https://www.astro.com/swisseph/swephprg.htm) supplies the 90° and 270° solar crossings, sunrise, sunset and next sunrise, and the true obliquity at each crossing. We use Moshier mode with BIT_HINDU_RISING at 24° N, longitude 0°, elevation zero, on the UT calendar date of the crossing. This selects the geocentric solar centre without refraction or ecliptic latitude. The event sequence may begin after the solstice. The Swiss tilt and rates are used only for scoring. For the moving calculation Swiss also supplies the turning-point time and the sunrise interval as synthetic observations. The nominal R94 Julian-day axis maps the event to the native rate sampler, without an epoch fit or a claim of exact historical synchronization.

Mean absolute tilt error in arcseconds over 1,062 solstices from 1500 through 2030 CE follows. Each row describes a distinct calculation.

| Calculation | GRETIL | Raṅganātha |
| --- | ---: | ---: |
| Previous period-band midpoint | 418.437 | 384.371 |
| II.59 with epoch-specific solar motion | 418.447 | 384.381 |
| Relative turn with original table and shadow | 199.047 | 164.287 |
| Relative turn with geometric shadow and tabular inverse | 111.447 | 76.410 |
| Geometric shadow and chord inversion | 3.516 | 3.516 |
| Moving Sun with additional event timing | 0.04388 | 0.04388 |

The final two columns coincide where the two methods use identical geometry and, for these dates, identical SS solar rates. The moving estimate has +0.03134″ mean signed error, 0.05378″ RMS and 0.15264″ maximum absolute error. The two June and December 2026 signed errors are +0.05817″ and +0.07833″. These idealized results apply to this site and experiment. They cannot certify the precision of a physical clock, a time-dependent predictive obliquity law, gravity or torque. No historical observations were authenticated here.

The separate Raṅganātha comparison has mean absolute errors of 1.09483° in Moon–Sun elongation, 17.08445′ per day in relative motion, 27.08625′ in lunar latitude and 0.30735′ per day in solar motion. Traditional daily motion and Swiss instantaneous speed are different rate definitions. These discrepancies remain open.

## 6. Reproduction

Run from the repository root. Only the last command needs pyswisseph 2.10.3.2.

    PYTHONPATH=optimized python -m ss_accuracy.solar_clock examples/ss_solar_clock.json
    PYTHONPATH=optimized python -m unittest discover -s tests -p 'test_ss_solar_clock.py'
    PYTHONPATH=optimized python benchmarks/ss-solar-clock/compare.py

The [example](../../examples/ss_solar_clock.json) uses synthetic counts and an arbitrary native day for demonstration. Supply exact decimal strings or fractions. Use either latitude_deg or equinox_shadow_angula. Both turn_after_rise_days and rise_span_days must be provided together for the moving result. Omit both to get the two simpler estimates. The caller identifies the solstice. The workflow does not search for it.

[All events](../../benchmarks/ss-solar-clock/solstices.csv) · [Error summary](../../benchmarks/ss-solar-clock/summary.json) · [Comparison script](../../benchmarks/ss-solar-clock/compare.py) · [Native implementation](../../optimized/ss_accuracy/solar_clock.py)
