# What can Parameśvara’s manda-karṇa tell us about the Moon?

**The printed rule lets us recover a relative distance from a lunar disk.** It does not supply a second longitude inequality or a changing latitude limit. Changing the lunar distance construction moves the disk and can change the manda correction. All the constructions tested here still give the same value each time the lunar anomaly repeats. There is no independent solar phase in any of them.

## Checking the print against the OCR

I checked the five previously provisional passages P1–P5 against the page images of [K. S. Shukla’s 1957 edition with Parameśvara’s commentary](https://archive.org/details/suryasiddhanta-shukla). The [reading register](../../benchmarks/ss-manda-karna/readings.csv) records 17 checks, including adjacent rules, counts and variant notes. Its PDF page numbers count from 1 in the 117-page scan. The Sanskrit pagination restarts after the introduction. The scan’s SHA-256 is `ef658a7116e7cc928226d94aef305c1f8c9dc3852f3a2039eaad597824f37956`.

The [searchable OCR](https://archive.org/stream/suryasiddhanta-shukla/S%C5%ABryasiddh%C4%81nta%20%28with%20Parame%C5%9Bvara%29%20ED%20Shukla%20%281957%29_djvu.txt) mixes the two facing pages. Read PDF 70 on the left for IV.2 and IV.3a, then on the right for IV.5–6. For example, line 7245 corrupts the repeated dual and gives शशाङःकवत्. Here is IV.2 from printed p. 58 with normalized spacing.

> स्वव्यासौ त्रिज्ययाऽभ्यस्तौ स्वमन्दश्रवणोद्धृतौ ।
> स्पष्टौ स्वकौ स्वकौ भूमेस्तथा सूची शशाङ्कवत् ॥२॥

Multiply each diameter by the radius and divide by its own manda hypotenuse to find its corrected diameter. Apply the Moon’s factor to Earth for the sūcī. The gloss identifies स्वमन्दश्रवणः with स्वमन्दस्फुटसिद्धकर्णः. This is a distance scaling. The gloss on IV.3a introduces a motion ratio with **एवं वा**, an alternative. Multiplying both corrections would count the scaling twice.

| Check | Printed evidence and consequence |
| --- | --- |
| P1, I.62–63, p. 20 | Eclipse emergence or immersion can determine terrestrial longitude by comparing observed and computed time. This passage gives no dated measurement. |
| P2, II.56, p. 36 | In the lunar case divide by trijyā. The corresponding engine rule is II.57. The Moon’s latitude divisor does not change to manda-karṇa. |
| P3, IV.2, p. 58 n. 4 | Shukla reports this verse absent in रा., म., र. and य. The facing page’s shadow construction is separate. |
| P4, IV.7–8, p. 60 n. 9 | The gloss gives lunar diameter in arcminutes as daily motion in arcminutes times **10/247**. The Sun uses **11/20**. Both verses are absent in र., म. and य. The रा. commentary calls the pair **एतौ प्रक्षिप्तौ**, “these two are interpolated.” |
| P5, VI.8 and gloss, pp. 73–74 | Reverse the latitude sign when drawing the lunar eclipse. This supplies orientation, without a measured latitude. |

Shukla’s introduction p. 1 identifies Adyar XXI N 8 as the base transcript and the comparisons with Rāmakṛṣṇa Ārādhya (रा.), Mallikārjuna Sūri (म.), Raṅganātha (र.) and Yallaya (य.). This verifies the printed readings and reports the editor’s collation. It cannot establish the original wording of each manuscript or Parameśvara’s authorship of a disputed verse. The [earlier observation register](../../benchmarks/ss-lunar-reverse/evidence.csv) retains all five as ineligible for estimating historical amplitudes.

## Where the hypotenuse enters

Shukla II.34–35, 38–39 and 42–43, pp. 30–32, give the lunar epicycle and single manda operation. [Raṅganātha’s explanation of II.38–39](https://vishvasa.github.io/jyotiSham/observation/history/hindu/sUrya-siddhAntaH/sarva-prastutiH/02/) describes the two perpendicular components, a projection from the hypotenuse onto the radius, and the approximation of taking the manda hypotenuse close to the radius. See also Burgess’s figure 3 and [the IV.1–5 disk and shadow commentary](https://vishvasa.github.io/jyotiSham/observation/history/hindu/sUrya-siddhAntaH/sarva-prastutiH/04/). Verse numbers here follow Shukla unless stated otherwise.

Let L, S, A and N denote mean lunar longitude, solar longitude, lunar apogee and ascending node. Set u = A − L. J and Jc are the signed tabular jyā and koṭijyā of u, with R = 3438. The arithmetic below reconstructs the triangle. IV.2 itself prescribes the ratio, without spelling out this square root.

    p = 32° − 20′ |J| / R
    B = p J / 360°                 C = p Jc / 360°
    K² = (R + C)² + B²
    d = 32′ R / K                  sūcī = 1600 R / K yojanas

At apogee K/R = 49/45 and at perigee K/R = 41/45. Thus the disk goes from 1440/49 to 1440/41 arcminutes. A measured disk fixes K/R = 32′/d. The sūcī gives the identical ratio, since its numerical value in yojanas equals 50 times the disk in arcminutes. The two quantities alone cannot determine the Moon’s direction or the direction of its orbital pole. Even the sign of u is lost because K(u) = K(−u).

The received correction is the inverse jyā of B. In the triangle, projecting B onto R instead gives inverse jyā of RB/K. We evaluate this second angle separately. It never replaces the received longitude. For a sensitivity check, keeping the printed sine B/R and resolving the radius along the sight line gives the alternative distance K′ = √(R² − B²) + C. That choice changes the distance while retaining the printed arc. Neither sensitivity calculation is an extra Sanskrit verse.

## Independent test of both phase dependencies

Shukla I.33, p. 9 nn. 3–4, and the introduction p. 51 distinguish two count pairs. The comparison holds the existing creation phase convention, 1,577,917,828 civil days, 57,753,336 lunar and 4,320,000 solar revolutions fixed. Only the two named counts differ between these isolated runs. A negative node count indicates westward motion. No corrections from introduction p. 68, modern amplitude, phase fit or bīja enter the calculation.

| Profile | Apogee | Node | Anomalistic days | Evection days | Solar-node half-cycle days |
| --- | ---: | ---: | ---: | ---: | ---: |
| Repository | 488203 | −232238 | 27.554600 | 31.811872 | 173.312317 |
| Shukla count variant | 488211 | −232234 | 27.554604 | 31.811867 | 173.312469 |

For each rate multiply the count by 360° and divide by the civil days. The periods use the rates of L − A, L − 2S + A and 2(S − N) respectively. The profiles share the existing sine interpolation to isolate the effect of the two counts.

- **Evection.** Let D = L − S and M = L − A − 180°. Test the phase 2D − M. The longitude correction, both distance constructions and the projected correction depend only on u. Hold u fixed and change the solar phase. Their variation is exactly zero.
- **Inclination variation.** Shukla I.67–69, p. 22, gives 21600′/80 = 270′. Divide the latitude by J(true Moon − N)/R away from the nodes. The recovered scale stays at 270′, or 4.5°, as 2(S − N) varies. The scale is distinct from the instantaneous pole of a moving trajectory.

The [diagnostic](../../optimized/ss_accuracy/manda_karna.py) takes 96 starting anomalies and three successive anomalistic cycles per start. For each triple it solves y = c + a cos θ + b sin θ. The maximum √(a² + b²) is zero for every channel above. Tests check nonzero synthetic signals and both sine witnesses. These zeros describe **explicit terms in the equations**. The physical amplitudes from independent historical observations remain unknown and the JSON records null.

### Why eclipses can hide the distinction

Consider a diagnostic with signed coefficients a sin M + e sin(2D − M). At exact mean conjunction and opposition this becomes (a − e) sin M. At exact mean quadratures it becomes (a + e) sin M. If independent observations supplied those signed coefficients s and q, then a = (q + s)/2 and e = (q − s)/2. Syzygies alone in this idealization cannot separate them. A real eclipse constrains true elongation and need not occur at exact mean syzygy. The identity is a sampling test, without a historical claim about the construction of the manda table.

A second independent series would need signed latitudes or sky directions over a range of solar-node phases, including positions away from the nodes. Drawing instructions and calculated contacts cannot substitute for those measurements. See the [direction inversion and earlier 49.02% shortfall](LUNAR_REVERSE.md).

## External comparison

The [benchmark](../../benchmarks/ss-manda-karna/compare.py) generates the SS predictions first, then scores them against [Swiss Ephemeris](https://www.astro.com/swisseph/swephprg.htm) 2.10.03 with the Moshier backend. Sampling is daily at 00 UT, proleptic Gregorian, on the existing R94 nominal JD mapping. These are synthetic comparison data. The table uses the Shukla count variant, with no search for a better phase or frequency.

| UT years | Days | Disk mean absolute error K | Disk error K′ | Swiss evection | Swiss inclination variation |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1500–1519 | 7304 | 1.01256′ | 1.13111′ | 1.274018° | 0.135082° |
| 1800–1819 | 7304 | 1.01952′ | 1.13584′ | 1.274069° | 0.135099° |
| 2011–2030 | 7305 | 1.02554′ | 1.13981′ | 1.273999° | 0.135067° |

The external longitude semiamplitude is the Hann-windowed daily speed component multiplied by period/(2π). The inclination component uses the angle of the position–velocity cross product to the ecliptic pole. Positions and speeds are true geocentric, mean ecliptic of date. Apparent diameters come from pheno_ut. On the SS side, the longitude correction is projected directly and the trajectory pole is estimated from centered chords. These finite series can include neighboring harmonics, interpolation effects and derivative error.

**What changed in 2011–2030?** Projecting by R/K changes the angle by up to 0.230240° on the daily grid. The anomalistic semiamplitude moves from 5.050318° to 5.045487° against a Swiss speed equivalent of 6.288788°. At the evection period the finite projections are only 0.00003649° and 0.00003643° respectively. The SS trajectory pole projects to 0.00000180° at the inclination period. These small projections do not demonstrate independent solar terms.

The K disk spans 29.38782′–35.12193′ against 29.37463′–33.50265′ from Swiss. At the anomalistic period the disk component is too large (2.83957′ versus 1.69375′). At the evection period it is nearly absent (0.000020′ versus 0.311542′). With repository counts the K disk error is 1.01481′. None of these comparisons justifies replacing a constant. The earlier estimate near 0.64949° came from **feeding Swiss disk measurements into an inverse motion rule**. It is a different experiment from predicting the disk using SS alone.

## Replay

    export PYTHONPATH=optimized
    python -m ss_accuracy.manda_karna examples/ss_manda_karna.json
    python -m unittest discover -s tests -p 'test_ss_manda_karna.py'
    python benchmarks/ss-manda-karna/compare.py

Only the last command requires pyswisseph 2.10.3.2. The [summary](../../benchmarks/ss-manda-karna/summary.json) contains both profiles across all 21,913 days. Join the [daily predictions](../../benchmarks/ss-manda-karna/daily.csv) to the [existing Swiss archive](../../benchmarks/ss-lunar-amplitudes/daily.csv) on jd_ut for an offline 2011–2030 replay. Longitudes in the SS archive use the native origin. The comparison uses periodic components, latitude and apparent diameter, with no direct subtraction of absolute longitudes in different frames.
