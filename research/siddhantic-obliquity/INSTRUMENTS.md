# Laṅkā rising times, noon shadows and the Chapter XIII instruments

The Sūrya Siddhānta supplies a way to connect a moving globe, a clock and a gnomon. Their shared geometry lets us calculate what an observer would need to measure. None of the reviewed passages gives a calibrated force, an external turning moment or a dated series of solstice shadows. The published example therefore contains zero historical campaigns. All displayed settings are predictions.

## 1. Which measurements are in the text?

| Source and commentary | Quantity supplied | Use in this calculation |
| --- | --- | --- |
| [SS I.11–12](https://vishvasa.github.io/jyotiSham/observation/history/hindu/sUrya-siddhAntaH/sarva-prastutiH/01/) | Six prāṇas per vināḍī, 60 vināḍīs per nāḍī, 60 nāḍīs per sidereal day | Clock scale |
| [SS II.28, 34, 47–51, 58–63 with Raṅganātha](https://vishvasa.github.io/jyotiSham/observation/history/hindu/sUrya-siddhAntaH/sarva-prastutiH/02/) | Daily solar motion, day radius, signed declination and ascensional difference | Day and night compared in the same time unit |
| [SS III.1–20, 42–44, 49](https://vishvasa.github.io/jyotiSham/observation/history/hindu/sUrya-siddhAntaH/sarva-prastutiH/03/) | Signed meridian shadows and Laṅkā rising times | Two routes to obliquity |
| [SS XII.68–69 with Raṅganātha](https://vishvasa.github.io/jyotiSham/observation/history/hindu/sUrya-siddhAntaH/sarva-prastutiH/12/) | Overhead solar limit at one fifteenth of the circle | Separate check at 360°/15 = 24° |
| [SS XIII.3–16 with Parameśvara and Raṅganātha](https://vishvasa.github.io/jyotiSham/observation/history/hindu/sUrya-siddhAntaH/sarva-prastutiH/13/) | Graduated globe, day circles, meridian from Laṅkā, water drive | Hoop settings and rotation |
| [SS XIII.20–24](https://sa.wikisource.org/wiki/सूर्यसिद्धान्तः/अध्यायः_१३) | Shadow instruments and 60 bowl sinkings | Timed shadow checks |
| [Printed commentary on XIII.23–24, p. 230](https://jainqq.org/explore/034621/239) and [Burgess on XIII.23, p. 361](https://classicalastrologer.com/wp-content/uploads/2018/04/surya_siddhanta_english.pdf#page=361) | Copper weight, vessel size, water capacity and pin specification | Nominal filling rate and its limitations |

The numerical vessel description occurs in a verse quoted by the commentary. The shorter digital transcription omits the quoted lines. The printed-page OCR and Burgess note agree on the numerical specification. This is an edition-level reading, pending manuscript collation. Parameśvara's Kali 4533 calculation on III.11 concerns longitudinal displacement. It supplies no measured solstice shadow. See the [existing evidence register](../ss-accuracy/OBLIQUITY_EVIDENCE_V1.csv), especially O03–O11.

## 2. Water clock and gravitational magnitude

Raṅganātha on XIII.23 specifies a sidereal day. The vessel is described with 10 palas of copper, height 6 aṅgulas, mouth width 12 aṅgulas and capacity 60 palas of water. The aperture is specified by a gold pin of length 4 aṅgulas and weight 10/3 māṣas.

```
One sinking = 1 nāḍī = 360 prāṇas = 6° of globe rotation
60 full fills = 3600 palas of water per sidereal day
Mean full-fill throughput = 60/360 = 1/6 pala per prāṇa
```

The last two results assume a complete fill on every sinking with no lost reset time. A mean throughput does not imply uniform flow at every instant. No conversion from pin weight to aperture area, measured head history, or law relating filling time to gravitational strength is supplied here. Even a perfect cycle count fixes the time for filling only. Any chosen strength could be paired with an unspecified vessel response that gives this count. The model therefore cannot identify gravitational magnitude.

## 3. From the Laṅkā circle to a testable shadow

XIII.14 explicitly links the meridian to the Laṅkā rising times. Starting with the equinox, the first quadrant gives the following conversion. Whole cycles in each row refer to that segment alone.

| Meridian reached | Segment in prāṇas | Complete cycles | Remaining prāṇas |
| --- | --- | --- | --- |
| 30° | 1670 | 4 | 230 |
| 60° | 1795 | 4 | 355 |
| 90° | 1935 | 5 | 135 |

Together the three segments take exactly 15 cycles. Individual crossings require partial-cycle timing. The graduations below test possible resolution. They make no claim about the historical precision of a bowl.

The [Laṅkā inversion](SS_INFERENCE.md) solves for the unknown maximum jyā j before consulting the value in II.28. Let J denote signed tabular sine, A its inverse, R = 3438, and K(z) = J(90° − A(z)). For each sign boundary x the day circle in XIII.5–8 has axial offset j J(x)/R² and radius K(j J(x)/R)/R per unit globe radius. Its corresponding cumulative rising time T in prāṇas obeys

```
J(T/60) K(j J(x)/R) = J(x) K(j)
```

Neither table fits all three durations within half a prāṇa. All three numbers are multiples of five, so we also tested a conditional half-width of 5/2 prāṇas. This choice is a sensitivity test. No historical rounding convention is assumed proven.

| Sine table | All feasible tilts under that condition | Solstice shadow magnitude at Laṅkā, aṅgulas |
| --- | --- | --- |
| Number words | 23.909711° to 24.249763° | 5.313957 to 5.399171 |
| Raṅganātha recurrence | 23.867761° to 24.193226° | 5.303491 to 5.384957 |

The solver intersects the first and third timing bounds using every root of the piecewise-linear residual. It certifies the middle duration over that intersection by splitting at all day-radius knots and 16 equal subdivisions. On each piece the two cumulative times are monotone arcs of linear fractions. Bounding them separately and subtracting bounds checks the whole interval, including positions between samples. The tables are alternative readings of the same textual tradition. Their overlap is not a statistical confidence interval.

For a 12-aṅgula gnomon take northward shadows as positive. At a signed zenith distance z the triangle predicts a noon shadow s. The inverse uses the signed shadow directly.

```
s = 12 J(z) / √(R² − J(z)²)
z = A(R s / √(144 + s²))
z_E = φ            z_N = φ − ε            z_S = φ + ε
ε = (z_S − z_N)/2
```

E denotes the equinox, N the northern solar limit and S the southern limit. The square-root complement follows III.8 and III.13–17. It avoids imposing an exact circle identity on two independently interpolated table entries. The native day circles still use the tabular complement under II.60. The forward square root uses 60-digit working precision. Inversion encloses square-root rounding with rational bounds.

At Laṅkā the predicted noon shadows at the XII.68 angle are −5.336517 and +5.336517 aṅgulas. At the northern boundary they are 0 and +13.318828. The zero follows from the definition of that site. Simulating and recovering these angles checks the algebra. It cannot establish an observation date.

## 4. Combining timed days and shadows

Let D and N be daylight and night measured in bowl cycles for one sunrise-to-sunrise interval around a solstice. Let P be that solar day in prāṇas and c the signed ascensional difference in prāṇas. II.59–63 gives the two halves of the day and night. Their difference eliminates P exactly.

```
360 D = P/2 + 2c           360 N = P/2 − 2c
c = 90(D − N)              P = 360(D + N)
J(c/60)/R = (s_E/12) J(δ)/J(90° − δ)
```

At Laṅkā the equinox shadow vanishes. The clock reports equal day and night for any tilt, so its difference has no power to distinguish tilt. Away from the equator we invert the signed ratio. At the southern limit the sign of the recovered declination is reversed to obtain ε. Both hemispheres are supported.

The sum supplies a separate consistency test. At either solstice the adjoining signs each take 1935 prāṇas at Laṅkā. In II.59 the solar day is 21600 + 1935 v/1800, where v is the Sun's motion in arcminutes per day. The largest tabular step and solar manda circumference bound its difference from mean motion by the mean times 14/360. The resulting conservative range is **60.169720–60.183454 bowl cycles**. Treating 60 as the exact solar-day count would bias this calculation. With uncertainty the code intersects the possible sums first, then reduces the allowed difference error by the distance to the closest feasible sum.

At the northern boundary the number-word table predicts D − N = 7.602777 cycles at the northern solstice. Holding the equinox shadow exact and perturbing each duration by half a timing unit gives the following sensitivity.

| Assumed timing unit | Tilt allowed by the clock |
| --- | --- |
| 1 bowl | 21.16315° to 26.67148° |
| 1 vināḍī | 23.95449° to 24.04547° |
| 1 prāṇa | 23.99242° to 24.00758° |

Each result is a synthetic sensitivity calculation about the unrounded prediction. It assumes a stable clock, solstice identification and clear ordinary horizon crossings. It does not account for systematic instrument error.

## 5. Can the globe give solar and lunar torque?

Raṅganātha on XIII.16 describes an external water stream driving the model. The period fixes a rotation rate. No water impact strength, drive arm or resisting load is given. The timekeeper in XIII.23 and the globe drive in XIII.16 are separate devices. Applying the bowl throughput to the drive would require an extra assumption.

For a conditional celestial test place the Sun at the northern solstice and the Moon at the opposite ecliptic longitude. Using I.68–70, II.58 and XIII.12–13, let lunar latitude β range from −4½° to +4½°. In this special geometry the projected directions oppose one another. Consider parallel rays at a single polar sample with unknown positive effective weights W. The day-circle radii measure the transverse components, giving a signed moment up to a common lever length.

```
M ∝ W_sun J(90° − ε) − W_moon J(90° − (−ε + β))
At balance, W_moon / W_sun = J(90° − ε) / J(90° − (−ε + β))
```

The number-word table gives balance ratios 1.039928, 1 and 0.969265 for β = −4½°, 0 and +4½°. These are required ratios under the stated assumptions. Neither the actual weights nor the distribution of material on Earth is measured. Both signs of a nonzero moment and exact cancellation remain possible. The [general polar direction test](SS_INFERENCE.md) treats noncollinear alignments separately.

## 6. Input for dated observations

[Request](../../examples/ss_instruments.json) · [Calculated results](INSTRUMENTS.json) · [Code](../../optimized/ss_accuracy/instruments.py) · [Tests and synthetic fixtures](../../tests/test_ss_instruments.py)

```
PYTHONPATH=optimized python -m ss_accuracy.instruments examples/ss_instruments.json
PYTHONPATH=optimized python -m unittest discover -s tests -p 'test_ss_instruments.py'
```

The [synthetic input](../../examples/ss_instruments_synthetic.json) exercises two sites with the fixed XII.68 tilt. Its labels 0 and 365 are arbitrary test indices. The number-word predictions are rounded to five decimals with a test shadow error of 0.00001 aṅgula and a clock error of half a vināḍī. These are software tests, with no claim that the instruments achieve that precision. Both tables recover a change interval containing zero.

The main example leaves campaigns empty because no eligible dated campaign was identified. Each element of campaigns must contain all fields below. Use a single site per campaign, the same 12-aṅgula staff, and independently identified turning points in one seasonal cycle. Use integers or quoted decimal or fraction strings for readings. Dates must be distinct and increasing.

| Fields | Interpretation |
| --- | --- |
| citation | Text, commentary, edition, page or folio and observation details |
| kali_day | Integer native civil day identifying the campaign epoch |
| equinox_shadow, north_shadow, south_shadow | Signed noon lengths in aṅgulas at the equinox and northern and southern solstices |
| shadow_error | Nonnegative absolute bound for each shadow in aṅgulas |
| north_day_cycles, north_night_cycles | Day and night bowl counts at the northern solstice |
| south_day_cycles, south_night_cycles | Corresponding counts at the southern solstice |
| cycle_error | Nonnegative absolute bound for each duration in bowl cycles |

The shared latitude is eliminated by intersecting the three angle differences E − N, S − E and (S − N)/2. Because the equinox shadow enters the clock reduction too, the combined interval is a necessary enclosure. Nonempty overlap alone cannot certify jointly correct measurements. Empty intersections flag conflicts and suppress changes across the failed campaign. The undated Laṅkā interval is reported separately and never clips the measured change.

Between consecutive usable campaigns the output gives the interval of differences and that interval divided by elapsed native days. These finite rates describe only the input measurements. A citation supplied in JSON cannot authenticate itself. No readings are used to retune SS or extrapolate a physical time law.
