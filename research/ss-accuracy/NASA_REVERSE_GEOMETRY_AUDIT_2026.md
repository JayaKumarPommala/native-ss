# Reverse check: lunar size and Sun–Moon phase at four 2026 eclipses

## Result

The reverse calculation exposes a **conditional identifiability limit** in the existing source disk scaling. SS IV.1–5 uses Moon and Earth diameters of 480 and 1600 yojanas, so its lunar radius divided by its linearized *sūcī* Earth-radius proxy is 0.3000 when both use the same lunar true/mean motion scale. If NASA's geocentric horizontal parallax is provisionally treated as comparable to that source proxy, NASA's published lunar semidiameter and parallax demand **different values of that one scale factor** at all four 2026 eclipses. No single scale can make both equal while holding the source 0.3 ratio fixed under this approximation.

This is not a new SS formula, a fitted correction, or proof that either source is physically exact: NASA's equatorial horizontal parallax and the source linearized sūcī proxy are not identical observables; frame, oblateness and small-angle conventions remain. NASA values are **predictions**, not observations. Its solar eclipse tables explicitly state common lunar-radius factors (k1 = 0.272488 and k2 = 0.272281), so four dates are consistency checks of a shared NASA model, not four independent measurements of lunar size.

The alternating Sun–Moon phase discrepancy remains **unresolved**. A common-origin comparison with NASA's published geocentric coordinates shows that the source Sun and Moon both change relative to the reconstructed NASA plane between March and August; their difference reverses between the August new- and full-Moon events. These differences depend on the reference-plane mapping and do not uniquely assign an error to either body or authorize changing any SS constant.

No baseline, source constant, epoch or observer location was changed. The source model is initialized from NASA's predicted March geocentric geometry; March is therefore a reference alignment, not an independent prediction from Kali 0. No third-party ephemeris software is invoked.

## 1. Reverse the two source size equations

The source mean lunar angular semidiameter is `480 / 30 = 16′`; the source Earth-radius proxy is `1600 / 30 = 53.3333′`. The same source lunar true/mean daily-motion multiplier `q` scales both under the existing SS IV.2–5 reading and Raṅganātha's commentary. As a diagnostic, solve each relation backward separately:

* `q from NASA radius = NASA predicted lunar semidiameter / 16′`.
* `q from NASA parallax proxy = NASA predicted equatorial lunar horizontal parallax / 53.3333′`.

The second equality is deliberately labelled a **proxy**: NASA's equatorial angular parallax is not exactly the source linearized *sūcī* radius. These numbers are not fed back into the SS engine and do not change the source motion or its constants.

| 2026 eclipse | NASA Moon radius | NASA lunar HP | q from radius | q from HP proxy |
|---|---:|---:|---:|---:|
| Feb 17 solar | 15.5400′ | 57.0333′ | 0.97125 | 1.06938 |
| Mar 3 lunar | 15.6167′ | 57.3117′ | 0.97604 | 1.07459 |
| Aug 12 solar | 16.2817′ | 59.7517′ | 1.01760 | 1.12034 |
| Aug 28 lunar | 15.3033′ | 56.1650′ | 0.95646 | 1.05309 |

The q values differ by roughly 10% in this proxy comparison. A separate sine-of-angle ratio in the JSON shows the small-angle approximation alone does not bridge that numerical gap, but it does **not** remove the other definition or model differences. The solar NASA figures' specified common lunar-radius factors explain why the NASA angular ratios are stable across dates; this is not fourfold independent confirmation.

The comparison does not establish that source constants are incorrect as a historical text or that source motions are bug-free. Burgess already explicitly discusses the 0.3 Moon/Earth diameter ratio and the mean apparent sizes in his notes on SS IV.1–5. The remaining issue is the model/geometry and observational convention difference, not something that can honestly be eliminated by deriving a new numerical source constant from NASA while claiming no calibration.

## 2. Reverse-check phase changes with Sun and Moon separately

NASA's solar eclipse pages give **geocentric** Sun and Moon right ascension and declination at greatest eclipse; NASA's lunar figures give the same at their greatest eclipses. No Earth observation location is used. The printed equatorial coordinates are rotated using the declared SS `1397/3438` inclination into the same approximate plane used in the earlier source/NASA comparison. March is the common reference epoch. Subtracting each body's change from March removes one common constant longitude origin; it does not correct the SS engine or establish a perfect time-dependent frame transformation.

| NASA predicted greatest eclipse | Change in SS−NASA Sun since March | Change in SS−NASA Moon since March | Difference in relative Moon−Sun change |
|---|---:|---:|---:|
| Feb 17 solar | −0.0275° | −0.1744° | −0.1469° |
| Mar 3 lunar | 0° | 0° | 0° |
| Aug 12 solar | −0.4902° | −0.8103° | −0.3202° |
| Aug 28 lunar | −0.5250° | −0.2337° | +0.2913° |

The relative residual changes sign between the August events, consistent with the alternating phase-time pattern. This comparison shows why assigning the entire discrepancy to the Moon alone is not warranted: both separate differences change in the selected plane. However, the separate Sun and Moon columns are **frame-dependent** and do not prove that either body has a unique faulty formula. A constant longitude-origin rotation cancels, but date-dependent frame, time-scale and model differences do not necessarily cancel. NASA's solar and lunar tables also use predictions issued at different times and printed rounding; their UT/ΔT assumptions differ by seconds.

The NASA solar tables explicitly identify their reported right ascension, declination, semidiameter and parallax as geocentric at greatest eclipse. They do not provide independent measured contacts or separately observed mean/manda states. The earlier 13-phase and 13-apsis-proxy comparisons remain relevant, including their limitations.

## 3. What has and has not been established

* **Established within the declared source computation:** 480/1600 = 0.3 and the two source IV size equations share the same lunar motion scale. The reverse q values are incompatible if NASA HP is equated to the source Earth-radius proxy.
* **Reference convention:** NASA's apparent lunar size and parallax follow a shared model, with solar eclipse k1 and k2 lunar-radius factors explicitly documented. NASA's atmospheric Danjon shadow convention is separate from the lunar-size calculation and is not introduced into SS.
* **Not established:** an independent value for a missing source bīja, a unique lunar manda correction, a physical lunar rotation, a validated Kali 0, or observed 2026 contacts. None is inferred from the reverse calculation.
* The source coordinate plane, nominal time conversion, true-motion meaning and time-varying disk/contact treatment remain validation limits. Reverse results are diagnostic, not implementation fixes.

## Reproduction and references

```sh
PYTHONPATH=optimized python benchmarks/ss-nasa-reverse-geometry-2026.py --debug
PYTHONPATH=optimized python -m unittest discover -s tests -p 'test_nasa*.py'
```

`NASA_GEOCENTRIC_ECLIPSES_2026.json` contains the four printed inputs and provenance. `NASA_REVERSE_GEOMETRY_TRACE_2026.json` contains reverse factors, source radii and Sun/Moon phase changes. The logger is `ss.audit.reverse_geometry_2026`.

Sources:

1. [SS IV and Burgess notes](https://vishvasa.github.io/jyotiSham/observation/history/hindu/sUrya-siddhAntaH/sarva-prastutiH/04/); [Raṅganātha on IV.1–2](https://indike.org/pramana/in.astro.siddhanta.early.suryasiddhanta!ranganatha.4.1). Electronic texts; no fresh manuscript collation claimed.
2. [NASA Feb 17 solar eclipse geocentric data](https://eclipse.gsfc.nasa.gov/SEbeselm/SEbeselm2001/SE2026Feb17Abeselm.html), [NASA Aug 12 solar eclipse geocentric data](https://eclipse.gsfc.nasa.gov/SEbeselm/SEbeselm2001/SE2026Aug12Tbeselm.html). Eclipse Predictions by Fred Espenak, NASA's GSFC.
3. [NASA Mar 3 lunar eclipse figure](https://eclipse.gsfc.nasa.gov/LEplot/LEplot2001/LE2026Mar03T.pdf), [NASA Aug 28 lunar eclipse figure](https://eclipse.gsfc.nasa.gov/LEplot/LEplot2001/LE2026Aug28P.pdf).
