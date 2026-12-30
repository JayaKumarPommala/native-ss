# Lunar apparent radius, manda and phase timing: 2026

## Result

The SS apparent lunar-radius discrepancy has a **structural, source-documented component**. SS uses Moon and Earth diameters of 480 and 1600 yojanas, a ratio of 0.3000. Burgess explicitly notes this ratio in his commentary to SS IV.1 and contrasts it with the value known in his period. SS IV.2–5 scales both the lunar disk and the corrected Earth diameter (*sūcī*) by the same source lunar true/mean motion ratio.

NASA's predicted lunar angular semidiameter divided by its predicted equatorial horizontal parallax is about **0.2725** for both 2026 lunar eclipses. The source's lunar semidiameter divided by half the *sūcī* diameter, expressed in source arcminutes, is exactly **0.3000** under the implemented rules. These are **not exactly the same geometric quantity**: the source value is a linearized Earth-radius-at-the-Moon proxy; NASA's value is an angle of equatorial horizontal parallax, subject to its own model, Earth shape, and geometry. Treat the comparison as a diagnostic, not an exact measurement of the physical Moon/Earth diameter ratio.

The alternating phase errors remain open. Comparing source mean-apsis alignments to NASA's predicted radial apsides finds changing timing differences, but those are different definitions of apsis and cannot identify a unique manda error. No SS constant, Kali epoch, baseline implementation, or observer location was changed. NASA inputs are predictions, not measured observations; the March state is initialized from NASA-predicted geometry.

## 1. Lunar radius versus Earth-radius projection

At each NASA-predicted greatest eclipse, the first three radius quantities below are model outputs from source IV.1–5 or NASA's eclipse figure. The SS Earth-radius proxy is half the source *sūcī* diameter after the text's angular conversion. The source apparent lunar radius is computed from the same SS lunar true/mean motion ratio. NASA's HP is its published equatorial lunar horizontal parallax.

| Greatest eclipse | SS Moon radius | NASA Moon radius | SS Earth-radius proxy | NASA lunar HP | NASA Moon radius / HP |
|---|---:|---:|---:|---:|---:|
| March 3, 2026 | 16.1356′ | 15.6167′ | 53.7854′ | 57.3117′ | 0.27249 |
| August 28, 2026 | 15.4256′ | 15.3033′ | 51.4186′ | 56.1650′ | 0.27247 |

Under these declared approximations, the source radius difference can be written as an **algebraic identity**:

`SS Moon radius − NASA Moon radius = 0.3 × (SS Earth-radius proxy − NASA HP) + (0.3 − NASA Moon radius / NASA HP) × NASA HP`.

| Event | Earth-projection proxy term | Moon/Earth ratio term | Sum: SS minus NASA Moon radius |
|---|---:|---:|---:|
| March | −1.0579′ | +1.5768′ | **+0.5190′** |
| August | −1.4239′ | +1.5462′ | **+0.1223′** |

The two terms partly cancel. They are not separately measured physical causes: the source proxy and NASA equatorial HP differ in definition, and the numbers use model predictions. Their significance is that matching the NASA HP numerically while retaining the implemented 0.3 source ratio would leave a large lunar-radius difference in this proxy comparison. Changing source constants to hide it would violate the task; no such change is made. This does not exclude a separately authenticated SS interpretation or observational convention, and does not prove the remaining source algorithm is bug-free.

## 2. Apsidal phase and alternating Sun–Moon errors

SS defines manda from the mean Moon and the moving lunar mandocca. To trace its reference phase, the audit compares NASA SKYCAL's predicted physical radial apogee/perigee time with the nearby time at which the **source mean Moon and source mandocca** are aligned (0° for the apogee proxy, 180° for the opposite proxy). The March NASA-state-initialized core and source revolution counts are unchanged.

| NASA 2026 predicted event | Source mean-apsis alignment minus NASA time |
|---|---:|
| March 10 apogee | +6.79 h |
| March 22 perigee | +51.49 h |
| May 17 perigee | +27.98 h |
| June 14 perigee | +7.79 h |
| July 13 perigee | −11.43 h |
| August 10 perigee | −25.59 h |
| August 22 apogee | +20.03 h |

These are **not direct errors in the same variable**: a mean-longitude/mandocca alignment is not necessarily the time of NASA's modelled radial extremum, and the source/NASA coordinate and time conventions can differ. NASA times are minute-rounded model outputs. The changing offset motivates tracing apsidal geometry but does not prove a wrong mandocca rate, missing evection term, or unique cause of the phase mismatch. All 13 pairs are stored in `NASA_LUNAR_RADIUS_TRACE_2026.json`.

A complementary calculation compares **average Sun–Moon relative longitude rates over the same consecutive NASA phase intervals**. Since the reference event types alternate, the reference covers 180° per interval; source motion on each interval is reconstructed from its mean and manda changes. This is an interval average, not an instantaneous measured speed.

| NASA predicted phase interval | NASA average | SS average over same time interval | SS minus NASA |
|---|---:|---:|---:|
| May 31 full → June 15 new | 12.1982°/day | 12.1212°/day | −0.0770°/day |
| June 15 new → June 29 full | 12.0991°/day | 12.1700°/day | +0.0708°/day |

The sign reversal demonstrates a relative-phase difference that varies within a lunar cycle for this reference-initialized comparison. It does not independently apportion error to the Sun, Moon, their manda corrections, mean rates, or frames. The 12 rows, source inputs and prior residual decomposition are in the JSON. NASA phase times are rounded to minutes and the SS `R94_NOMINAL_JD` labels are a declared UT-like comparison convention.

## Source and reference limitations

* [SS I and IV.1–5](https://vishvasa.github.io/jyotiSham/observation/history/hindu/sUrya-siddhAntaH/sarva-prastutiH/04/) and Burgess's commentary give the diameter and Earth-radius projection context. Burgess's ratio comparison is a historical comment, not an independently authenticated modern observation.
* [Raṅganātha on IV.1–2](https://indike.org/pramana/in.astro.siddhanta.early.suryasiddhanta!ranganatha.4.1) explains the true-to-mean daily-motion scaling. [SS II.29–49](https://indike.org/pramana/in.astro.siddhanta.early.suryasiddhanta.2) supplies the selected manda and true-motion context. No fresh manuscript authentication is claimed.
* NASA's [March eclipse](https://eclipse.gsfc.nasa.gov/LEplot/LEplot2001/LE2026Mar03T.pdf), [August eclipse](https://eclipse.gsfc.nasa.gov/LEplot/LEplot2001/LE2026Aug28P.pdf) and [2026 SKYCAL](https://eclipse.gsfc.nasa.gov/SKYCAL/SKYCAL.html?cal=2026) are computed references. Sky Events Calendar by Fred Espenak and Sumit Dutta (NASA's GSFC).
* The NASA Danjon shadow convention is a separate issue from the Moon's apparent radius, documented in `NASA_SHADOW_CONVENTION_AUDIT_2026.md`. Neither the NASA convention nor a fitted constant is applied to SS.

## Reproduce

```sh
PYTHONPATH=optimized python benchmarks/ss-nasa-lunar-radius-2026.py --debug
PYTHONPATH=optimized python -m unittest discover -s tests -p 'test_nasa*.py'
```

`NASA_SKYCAL_APSIDES_2026.json` contains the 13 declared NASA model inputs; `NASA_LUNAR_RADIUS_TRACE_2026.json` contains the results; logger `ss.audit.lunar_radius_2026` records the radius decomposition and source apsis-proxy offsets. No external ephemeris library is invoked.
