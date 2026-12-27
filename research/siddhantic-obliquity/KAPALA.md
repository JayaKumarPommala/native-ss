# The gold gauge and the kapāla clock

The pin gives a weight per length. The bowl gives a mean quantity of water per time. Combining them constrains a product of aperture size and water speed. The same clock can also compare lengths of day and night without knowing its absolute rate. The derivations below use only SS and its commentaries for numerical inputs. The geometry and tests of uniqueness are our deductions.

## 1. Source audit

| Passage | Evidence used | Limit |
| --- | --- | --- |
| [SS XIII.21–24, GRETIL](https://gretil.sub.uni-goettingen.de/gretil/corpustei/transformations/html/sa_sUryasiddhAnta.htm) | A copper vessel with a bottom hole sinks 60 times in a day and night. | XIII.23 has no pin dimensions. The śalākā in VI.17 and VI.20 is a marker in an eclipse diagram. |
| [Raṅganātha on XIII.23–24, printed p. 230](https://jainqq.org/explore/034621/239) | The quoted recipe specifies 10 palas of copper, a vessel 6 aṅgulas high with a mouth twice that width, 60 palas of water and a gold gauge 4 aṅgulas long weighing 3⅓ māṣas. | The pin's cross-section and taper are absent. The searchable transcription has OCR defects. |
| [SS XIII.23, Burgess note, p. 361](https://classicalastrologer.com/wp-content/uploads/2018/04/surya_siddhanta_english.pdf#page=361) | Confirms the numerical reading of the quoted recipe. | Same underlying commentary. No independent clock trial or measured hole diameter. |
| [Raṅganātha and Parameśvara on XIII.16 and XIII.23](https://vishvasa.github.io/jyotiSham/observation/history/hindu/sUrya-siddhAntaH/sarva-prastutiH/13/) | Raṅganātha identifies a sidereal day. Parameśvara confirms the count. The globe drive and the sinking vessel have different roles. | The shorter online Sanskrit commentary omits the quoted specification between the construction introduction and its conclusion. |
| [SS I.11–12, 59, 68–70](https://vishvasa.github.io/jyotiSham/observation/history/hindu/sUrya-siddhAntaH/sarva-prastutiH/01/) | Clock units, circle proportion and lunar latitude scale. | No external density or weight conversion enters the calculation. |

These are edition-level checks. The [Whish alignment register](../ss-accuracy/WHISH_VERSES_18.csv) still marks XIII.23 open. No original manuscript collation or reconstructed missing text is claimed.

## 2. What the pin fixes

One sinking takes 360 prāṇas under the stated sidereal calibration. A full fill with negligible reset time gives the following two ratios.

```
Pin weight per length = (10/3) / 4 = 5/6 māṣa per aṅgula
Mean water throughput = 60 / 360 = 1/6 pala per prāṇa
```

These use different weight units. Dividing the bare numbers would silently equate a māṣa with a pala. Even knowing their conversion would leave the ratio of gold density to water density unknown. The bowl's copper weight supplies neither its displaced volume nor the gold pin's volume.

### Route A. Eliminate the circle factor

Assume a hemispherical inner cavity of radius r = 6 aṅgulas and a circular aperture of diameter d. The half-pot description and dimensions motivate this idealization. Wall thickness, the actual water level at sinking and the profile of the pierced hole are unmeasured.

Write C for the circle area factor. Its numerical value cancels. At depth h from the bottom, a horizontal slice has squared radius 2rh − h² by the right triangle. Summing thin slices gives the following geometric result. At full depth h = r the volume is 2Cr³/3.

```
V(h)/C = h² (r − h/3)
V(3)/C = 45                 V(6)/C = 144
V(3)/V(6) = 5/16           Water at half depth = 75/4 palas
```

Half depth does not correspond to half capacity. The text gives no timing at intermediate depths, so the 75/4 palas cannot be assigned a fill time. Let v denote the mean volume throughput divided by the aperture area over one entire fill. It need not be the instantaneous speed anywhere in the hole.

```
A = C d²/4                 A v T = V(r)
d² v = 8r³/(3T) = 8/5 cubic aṅgulas per prāṇa
```

This constraint uses the nominal fill time and the assumed usable volume. If the bowl actually sinks after a fraction f of that volume has entered, the right side becomes 8f/5 for the same time. A smaller opening requires a higher mean speed at the same throughput.

### Route B. Keep the missing scales symbolic

For this route also assume a uniform cylindrical gold pin, with its diameter transferred exactly to the hole. Let U be the unknown number of māṣas per pala and S the gold/water density ratio in common units. The following numerical relations use aṅgulas and prāṇas.

```
Water density in palas per cubic aṅgula = 60/(144 C)
Gold density in māṣas per cubic aṅgula = U S × 60/(144 C)
Pin weight = (C d²/4) × 4 × U S × 60/(144 C) = 10/3
d² = 8/(U S)               v = U S/5
d² v = 8/5
```

Thus the pin and bowl routes reproduce the same constraint. For every positive factor k, replacing U S by k U S divides d² by k and multiplies v by k. Every reported dimension, weight and period remains unchanged. A tapered pin would also break the identification of average cross-section with the cross-section that pierced the vessel.

No calibrated relationship between water speed and the magnitude of gravitational attraction was found in these passages. Even a measured diameter would recover a mean speed only. The clock gives no timed fall, no changing head record and no force calibration. The output leaves terrestrial gravitational magnitude undetermined.

## 3. A clock comparison independent of its common rate

[SS II.47–51, 59–63 and Raṅganātha](https://vishvasa.github.io/jyotiSham/observation/history/hindu/sUrya-siddhAntaH/sarva-prastutiH/02/) supplies the solar-day and ascensional-difference rules. [SS III.8, 13–17 and 42–44](https://vishvasa.github.io/jyotiSham/observation/history/hindu/sUrya-siddhAntaH/sarva-prastutiH/03/) supplies the signed equinox shadow and the rising times used in II.59. The [previous calculation](INSTRUMENTS.md) used nominal bowl cycles and checked the total against the permitted solar-day length. Here let t be an unknown positive number of prāṇas per cycle, constant throughout one day/night pair. Let D and N be the measured counts, P the solar day in prāṇas and c the signed ascensional difference in prāṇas.

```
t D = P/2 + 2c               t N = P/2 − 2c
t = P/(D + N)               4c/P = (D − N)/(D + N)
J(c/60)/3438 = (equinox shadow/12) × J(δ)/J(90° − δ)
```

At a solstice, the signed declination δ gives the tilt after the appropriate hemisphere and seasonal sign checks. A common change in t cancels from the ratio. It still changes the implied throughput 60/t and the conditional aperture product 8r³/(3t). Both are returned. The two timing methods are kept separate so a disagreement with the nominal clock remains visible.

The solar day is bounded using the SS solar motion range and the 1935-prāṇa rising time at either solstice. For equal absolute count errors b, the ratio extremes occur at opposite corners and are (D − N ± 2b)/(D + N). The implied period uses the sum extremes D + N ± 2b. Scale all three D, N and b together to preserve the angle interval. Each output is a marginal bound. Combining them as independent observations would overstate the information.

At the equator a zero equinox shadow removes the clock's ability to distinguish tilt. If the average cycle times differ between day and night, then for any admissible c the two durations (P/2 + 2c)/D and (P/2 − 2c)/N can reproduce the same counts. The gross filling rate alone cannot distinguish a change of clock behavior from a change of angle.

### Synthetic sensitivity check

Use the [XII.68](https://vishvasa.github.io/jyotiSham/observation/history/hindu/sUrya-siddhAntaH/sarva-prastutiH/12/) 24° northern boundary to generate the equinox shadow and solstitial counts, then withhold the cycle duration from the inverse. The midpoint of the allowed solar-day interval is a test choice. Only uncertainty in that solar-day length is propagated here.

| Sine table | Day cycles | Night cycles | Recovered tilt | Opposed moment balance ratio |
| --- | --- | --- | --- | --- |
| Number words | 33.889682 | 26.286905 | 23.997632° to 24.002368° | 0.969261 to 1.039932 |
| Raṅganātha recurrence | 33.891166 | 26.285422 | 23.997623° to 24.002377° | 0.969011 to 1.039535 |

Doubling both simulated counts halves the inferred cycle duration and doubles the required throughput. Both recovered tilt intervals are unchanged. The narrow bounds describe this exact-input test only. They cannot establish historical precision or time-dependent obliquity.

## 4. Consequence for solar and lunar torque

The water clock and the water-driven globe in XIII.16 are separate mechanisms. The bowl's flow cannot be used as an impact force on the globe. No terrestrial turning effect follows from that drive.

For the separate [conditional polar calculation](INSTRUMENTS.md), consider the Sun and Moon at opposing solstitial longitudes. Let β range over the SS lunar latitude scale from −4½° to +4½°. In the polar ray construction the required lunar/solar weight ratio for cancellation is

```
J(90° − ε) / J(90° − ε + β)
```

The code evaluates the extremes of this ratio across the recovered tilt interval. It tests both lunar endpoints and the maximum denominator at β = ε when accessible. Within each fixed-endpoint case, splitting the interval at every numerator and denominator sine-table knot leaves ratios of linear functions, so endpoints suffice. Cases crossing the zero-denominator limit are withheld. No actual external weights or terrestrial material distribution are inferred. The ratio is a condition for balance in this geometry, not a torque measurement.

## 5. Reproduction and dated readings

[Request](../../examples/ss_kapala.json) · [Result](KAPALA.json) · [Implementation](../../optimized/ss_accuracy/kapala.py) · [Tests](../../tests/test_ss_kapala.py)

```
PYTHONPATH=optimized python -m ss_accuracy.kapala examples/ss_kapala.json
PYTHONPATH=optimized python -m unittest discover -s tests -p 'test_ss_kapala.py'
```

The solver accepts mode ss_kapala and profile SS_KAPALA_V1. The campaigns array follows the [instrument reading format](INSTRUMENTS.md). The [synthetic record set](../../examples/ss_instruments_synthetic.json) supplies two example campaign objects. The published request has none. Clock and signed shadow constraints are intersected as necessary bounds. The undated rising-time interval never clips measured changes. Conflicts suppress changes across that campaign. Adjacent usable campaigns give interval differences and rates over their actual elapsed days. No input authenticates itself, and no trend is extrapolated. The baseline, native constants and prior instrument workflow are unchanged.
