# Lunar evection and changing inclination

**What the sources determine.** The orbit sizes and a daily travel value in the commentary yield rates. Applying solar-axis symmetry to those rates gives candidate periods of 31.811873 and 173.312309 days. These are derived hypotheses. The passages examined do not give a unique coupling strength, sign, or epoch phase. The solver leaves the evection amplitude and the inclination law unset. It does not change a lunar longitude, node or inclination in the baseline.

## 1. Evidence and conventions

| Passage and commentary | Contribution | Limit |
| --- | --- | --- |
| [IV.1–9, 12–23](https://vishvasa.github.io/jyotiSham/observation/history/hindu/sUrya-siddhAntaH/sarva-prastutiH/04/) | Apparent diameters scale with motion. The terrestrial shadow lies opposite the Sun. Conjunction and opposition share an axis. Raṅganātha on IV.14–15 treats the node in the reverse direction. IV.22 gives the inverse contact triangle. | A diameter ratio requires the true motion as input. It cannot independently supply that motion. |
| [V.1–2, 8–15](https://vishvasa.github.io/jyotiSham/observation/history/hindu/sUrya-siddhAntaH/sarva-prastutiH/05/) | Site and time affect longitude and latitude parallax. V.10 gives a mean-motion rule and V.11 a rounded alternative. | Local eclipse geometry cannot be used directly as geocentric latitude. |
| [VI.4–12, 14–19](https://vishvasa.github.io/jyotiSham/observation/history/hindu/sUrya-siddhAntaH/sarva-prastutiH/06/) | Direction conventions and the three-point projected path. | A circle drawn through contact, middle and separation is a local eclipse diagram. Its radius is not an orbital radius. |
| [XII.73–88 and Burgess, printed pp. 294–296](https://vishvasa.github.io/jyotiSham/observation/history/hindu/sUrya-siddhAntaH/sarva-prastutiH/12/) | The common linear travel and the four printed circuits supply the uniform angular rates below. | Treat apsis and node as angular clocks. No gravitating body is placed on either auxiliary circle. |
| [XIII.4–6, 11–15](https://vishvasa.github.io/jyotiSham/observation/history/hindu/sUrya-siddhAntaH/sarva-prastutiH/13/) | The sphere distinguishes the ecliptic hoop, the planet's position, its node and departure in latitude. | Changing latitude occurs even in a fixed tilted plane. Two directions are needed to estimate the local plane. |

The [GRETIL Sanskrit text](https://gretil.sub.uni-goettingen.de/gretil/corpustei/transformations/html/sa_sUryasiddhAnta.htm) and [Burgess edition](https://classicalastrologer.com/wp-content/uploads/2018/04/surya_siddhanta_english.pdf#page=348) provide the textual cross-check. For historical comparison only, [D. W. Duke on Muñjāla's Laghumānasa](https://people.sc.fsu.edu/~dduke/munjala2.pdf) discusses the second lunar anomaly. No coefficient, epoch or correction from that tradition enters the calculation.

## 2. Two conditional periods

Use the printed precision of the common travel u = 11,858.71693 yojanas/day from Burgess on XII.81–89. The orbit of the Moon is 324,000 yojanas, so the XII.83 proportion simplifies to 360u/C degrees per day. C is the circuit length. Apply the retrograde sign to the node.

| Clock | C in yojanas | Degrees/day |
| --- | ---: | ---: |
| Mean Moon L | 324,000 | 13.1763521444 |
| Mean Sun S | 4,331,500 | 0.9856026999 |
| Lunar apogee A | 38,328,484 | 0.1113829103 |
| Ascending node Ω | 80,572,864 | −0.0529848125 |

Define mean elongation D = L − S and anomaly from perigee M = L − A − 180°. The solar axis in IV.6–8 is unchanged under D → D + 180°. The simplest periodic dependence with this symmetry has angle 2D. Combining it once with the anomaly admits **both** 2D − M and 2D + M. This symmetry does not select a branch or prove that either acts on longitude.

- Evection candidate E = 2D − M. Its period is 360 / (2 rate(D) − rate(M)) = **31.811873 days**.
- Opposite combination 2D + M gives **9.613724 days**. We test this control at the same time.
- The solar axis and the line of nodes repeat at 2(S − Ω). The first possible modulation of tilt has period 180 / (rate(S) − rate(Ω)) = **173.312309 days**. Additional harmonics and a constant tilt are equally compatible with the symmetry.

At an exact alignment of the mean longitudes, sin(2D − M) = −sin M. Thus alignment-only readings confound an anomalistic term with an evection term. Actual eclipse times use true longitudes, so this identity for the mean phases is not exact at every actual eclipse. Measurements away from alignment provide a separate test. The source rates fix neither a unique multiplier of sin E nor a mean and amplitude for an inclination curve.

## 3. Four timed directions to test evection

This finite difference is our deduction. Set h to half the anomalistic period and k to one quarter of the synodic period. For observed elongation Y, compute

    B(t) = Y(t+h+k) − Y(t+h−k) − Y(t−h+k) + Y(t−h−k)
    G(w) = −4 sin(w h) sin(w k)
    X(t) = B(t) / G(rate(E))

The input order in days is +21.159947, +6.394653, −6.394653 and −21.159947. The program uses the exact rational offsets and removes the expected half-turn before wrapping each pair. Linear motion cancels. A function of M alone repeats across 2h and cancels. A function of 2D alone repeats across 2k and cancels. A sine of rate w is multiplied by G(w). Normalization gives unit response to the evection candidate. Other mixed terms can survive, including the opposite combination. X is a diagnostic of a time series, not a uniquely isolated correction at one date. It requires observations on both sides of the requested instant.

## 4. Inclination from two observed arcs

For each body take two geocentric directions in one Cartesian frame. The plane through those rays and Earth has a pole proportional to their cross product. For solar and lunar unit poles p and q, the acute mutual inclination is atan2(|p × q|, |p · q|). A common rotation or separate positive distance rescalings leave the result unchanged. Coincident or opposite directions do not fix a plane. Repeated pairs measure its change. This is our reduction of the sphere geometry, without a prescribed maximum latitude.

The optional IV.22 lunar contact calculation uses x = ±√((r − g)² − y²), with half-sum r, linear obscuration g and signed latitude y in arcminutes. The two signs distinguish approach and departure. Three points in a common, deflection-corrected diagram determine the VI.14–16 circle by perpendicular bisectors. The optional V.10–12 calculation returns two signed parallax estimates from the zenith sine divided by radius. Neither calculation is silently substituted into the geocentric rays.

## 5. Independent Swiss comparison

[Swiss Ephemeris programming reference](https://www.astro.com/swisseph/swephprg.htm). The external script uses version 2.10.03, Moshier, geometric positions, no nutation and UT. The daily grid covers 7,305 midnights in 2011–2030. The earlier 1,062 solstices from 1500–2030 provide a second geometry check. Offset and recurrence samples extend beyond the grid endpoints. Swiss supplies synthetic measurements and comparison values only.

For each fixed rate the reported amplitude is twice the magnitude of the mean-removed complex projection divided by the number of samples. Times are one day apart. No frequency search, estimate of the best epoch, or feedback into SS is performed. Adjacent controls use one Fourier interval on either side of the specified rate.

| Amplitude measured in Swiss data | 2011–2020 | 2021–2030 | Combined |
| --- | ---: | ---: | ---: |
| Four-reading response at 31.811873 days | 1.27635° | 1.27228° | 1.27431° |
| Opposite combination at 9.613724 days | 0.05447° | 0.05280° | 0.05363° |
| Mutual tilt at 173.312309 days | 0.13533° | 0.13504° | 0.13519° |

The adjacent amplitudes for evection were 0.00057° and 0.00103°. A separate calculation using the centered one-day change instead of the four samples gave 1.31517° after removing the finite-difference gain. That less selective estimate varies from 1.37166° to 1.26063° across the two decades. These finite windows include other lunar terms. The printed decimal places describe reproducibility rather than certified physical accuracy.

For the mutual plane comparison, each pair spans ±1/60 UT day in fixed J2000 axes. Compare the reconstructed tilt with the angle between the two instantaneous position × velocity poles. The second reference uses only the lunar state and the ecliptic of date. Both channels come from the same ephemeris and cannot independently authenticate an ancient observation.

| Quantity | Daily | Solstices |
| --- | ---: | ---: |
| Mean absolute error against the two velocity poles | 0.00259″ | 0.00258″ |
| Mean absolute difference from ecliptic-of-date inclination | 3.273″ | 3.271″ |
| Swiss ecliptic inclination range | 4.98476°–5.30393° | 4.98706°–5.30352° |

As a recurrence check, the mean absolute difference in X after 31.811873 days was 0.07772°. Carrying each reconstructed mutual tilt forward unchanged by 173.312309 days gave a mean absolute difference of 0.96407′ from the later ecliptic inclination. Neither cycle repeats perfectly. These are observation-dependent tests. The earlier SS lunar discrepancies remain open.

## Reproduction

Run from the repository root. The [example](../../examples/ss_lunar_axes.json) uses synthetic inputs. Omit the optional fields for periods alone. Supply common-frame initial mean angles and elapsed days for phase propagation. Supply geocentric ray pairs for observed inclination, or four elongations in the returned time order for the mixed response. Only the last command requires pyswisseph 2.10.3.2.

    PYTHONPATH=optimized python -m ss_accuracy.lunar_axes examples/ss_lunar_axes.json
    PYTHONPATH=optimized python -m unittest discover -s tests -p 'test_ss_lunar_axes.py'
    PYTHONPATH=optimized python benchmarks/ss-lunar-axes/compare.py

[Implementation](../../optimized/ss_accuracy/lunar_axes.py) · [External comparison](../../benchmarks/ss-lunar-axes/compare.py) · [Summary](../../benchmarks/ss-lunar-axes/summary.json) · [Daily records](../../benchmarks/ss-lunar-axes/daily.csv) · [Solstice records](../../benchmarks/ss-lunar-axes/solstices.csv)
