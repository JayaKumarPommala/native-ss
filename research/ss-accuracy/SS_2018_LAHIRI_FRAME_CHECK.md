# 2018 eclipse: Swiss Lahiri frame check

**Result: Lahiri reduces the apparent absolute-longitude differences but does not remove the 2018 eclipse discrepancy.** The Sun–Moon phase, Moon–node angle and geocentric ecliptic latitude are invariant under the tested Swiss tropical-to-Lahiri longitude rotation. The unmodified SS calculation retains its 3.999′ positive totality margin and remains inconsistent with the ESA totality photograph under the nominal source-JD-as-UT assumption.

## Configuration and observations

Swiss Ephemeris is explicitly configured with `SE_SIDM_LAHIRI` and `FLG_SWIEPH | FLG_NONUT | FLG_SIDEREAL`, with an installed Swiss planetary/lunar ephemeris and fallback rejected. The tropical reference uses the same flags without `SIDEREAL`. The Swiss [programmer's documentation](https://www.astro.com/swisseph/swephprg.htm) describes the sidereal mode and flag. These use the ecliptic of date, geocentric positions and mean node; no observer coordinates or stars are used. SS is the previously selected `UNVE_R94_DECLARED` source configuration. Its numeric Julian date is treated as UT-like; its physical ecliptic and sidereal origin have not been independently authenticated as identical to Swiss's.

The [ESA photograph](https://www.esa.int/About_Us/ESAC/Lunar_eclipse_27_July_2018) shows total eclipse at 23:03 CEST, interpreted as 21:03 UTC. The image supplies no contact times or quantified timing uncertainty. The independent [Cooper and Jacobs report](https://www.mnassa.org.za/html/Dec2018/2018MNASSA..77..Dec.pdf) includes visual eclipse observations around 20:22 UT; its contact-time table is attributed to predicted times, not independent measured contacts.

## Longitudes at 21:03 UTC

Assuming a common longitude origin and physical plane solely for this diagnostic, Lahiri ayanāṃśa is **24.116493°** at the image time. Source and Swiss longitudes below are in degrees. The SS node is its calculated node and the Swiss node is its analytical mean node, neither a direct measurement. A common origin is an explicit comparison hypothesis, not a historical identification of SS's frame with Lahiri.

| Quantity | SS | Swiss Lahiri | SS − Swiss Lahiri | SS − Swiss tropical |
|---|---:|---:|---:|---:|
| Sun | 100.149460° | 100.663424° | −0.513964° | −24.630457° |
| Moon | 281.273198° | 280.984654° | +0.288543° | −23.827950° |
| Mean lunar node | 105.708195° | 101.775680° | +3.932515° | −20.183978° |

Absolute longitude residuals change because the coordinate zero changes. The **Moon−Sun residual +0.802508°** and **Moon−node residual −3.643972°** are unchanged by this common rotation. These values do not identify a unique erroneous SS parameter. The node comparison here is the raw `Session` source node; different source ayana transformations should not be mixed with it without a documented frame conversion.

## Recomputed eclipse sensitivity

The same 2018 and 2022 windows, source diameters and four substitutions were rerun, once with tropical and once with Lahiri Swiss inputs. Margins below are minimum angular separation minus the source totality threshold. Negative values indicate totality within this fixed-diameter diagnostic, not observed contact times.

| 2018 phase | Latitude | Tropical-reference margin | Lahiri-reference margin |
|---|---|---:|---:|
| SS | SS | +3.999′ | +3.999′ |
| Swiss | SS | −0.063′ | −0.063′ |
| SS | Swiss | −11.532′ | −11.532′ |
| Swiss | Swiss | −16.231′ | −16.231′ |

The phase-only margin is extremely close to zero and cannot establish a robust resolution. Mixed Swiss–SS rows are counterfactuals; they are not source predictions or proposed adjustments. The 2022 control also remains unchanged within numerical tolerance. The 2018 source model at 21:03 remains outside its umbral-overlap threshold by 18.866′ under the fixed-diameter, UT-like assumptions. See the [original trace](SS_2018_PHASE_LATITUDE_DIAGNOSTIC.md) for assumptions and full context.

The result is expected geometrically: if the same angle is subtracted from Sun, Moon and node, differences between their longitudes cancel that angle; the tested standard Swiss sidereal mode leaves latitude unchanged. Choosing Lahiri cannot by itself correct relative phase, latitude, clock, shadow radii, or physical-plane mismatch. This does not rule out a real reference-plane transformation issue, a source interpretation, or a clock/implementation error. No such error is demonstrated by the frame switch.

## Reproduce

```sh
PYTHONPATH=optimized SS_SWISS_EPHE_PATH=/path/to/ephe python benchmarks/ss-2018-lahiri-frame-check.py --log-prefix /tmp/ss-lahiri-fresh --output /tmp/ss-lahiri.json
PYTHONPATH=optimized python -m unittest discover -s tests -p 'test_ss_2018*py'
```

Use a fresh log prefix. Full inputs and results are in [SS_2018_LAHIRI_FRAME_CHECK.json](SS_2018_LAHIRI_FRAME_CHECK.json). No SS constant, epoch or production baseline was changed.
