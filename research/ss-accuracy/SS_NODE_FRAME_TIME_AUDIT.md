# Lunar pāta: reference plane and time audit

Status: **open**. This audit does not establish a correction for the SS lunar node or resolve the four eclipse classifications. It tests whether the prior Sun-referenced comparison can be interpreted as a node error and whether reference time conventions account for the phase differences. The baseline and all SS constants remain unchanged.

## Source and reference

SS II.28 gives the maximum-declination jyā of 1,397 with radius 3,438; II.56–58 describes node and latitude procedures. [Raṅganātha II.57](https://indike.org/pramana/in.astro.siddhanta.early.suryasiddhanta!ranganatha.2.57) explicitly states that the Moon's pāta is taken as obtained, and describes its latitude in relation to the ecliptic. The selected jyā table inversely maps 1,397 to 24°. A continuous sine interpretation of 1,397/3,438 gives 23.97518°. These are diagnostic alternatives for the reference projection, not proposed changes to the source calculation. [SS II](https://indike.org/pramana/in.astro.siddhanta.early.suryasiddhanta.2)

The existing [NASA Horizons geocentric vectors](NASA_HORIZONS_FOUR_GEOCENTRIC_2024_2026.json) are modeled JPL DE441 geometric states in the J2000 ecliptic, not observed contacts. The reference node is the instantaneous ascending node of the plane defined by position and velocity. The SS result is the traditionally calculated **mean** pāta. These are different quantities; the reference node is not a new SS rule. Solar-anchored relative angles cancel a common in-plane longitude zero but still share a Sun error. J2000 and SS ecliptic definitions and the relationship between mean and instantaneous nodes remain open. See the [prior audit](SS_GEOCENTRIC_MOON_NODE_REFERENCE.md) and the [JPL Horizons manual](https://ssd.jpl.nasa.gov/horizons/manual.html).

## Frame test at NASA greatest eclipse

For a sensitivity test only, rotate the reference vectors from their published J2000 ecliptic plane to a hypothetical plane that shares the J2000 equator and has the SS maximum declination. This is **not** a validated SS-to-JPL transformation: the equatorial axes, time, orientation and origin are not established as equivalent. The rotation preserves vector lengths and changes no SS input or constant. The 24° column uses the selected jyā-table inverse; the 23.97518° alternative is retained in the machine-readable results.

| Event | SS minus JPL node−Sun, J2000 | Same residual after hypothetical 24° projection | Reference solar latitude in hypothetical plane |
|---|---:|---:|---:|
| 2024-09-18 | +5.012° | +4.270° | −2.73′ |
| 2025-03-14 | +4.333° | +4.684° | +3.75′ |
| 2025-09-07 | +4.538° | +5.950° | −8.73′ |
| 2026-08-28 | +4.269° | +7.665° | −14.54′ |

The reference Sun's nonzero projected latitude demonstrates that the hypothetical plane is not the same as the reference's actual solar ecliptic. For August 2026 the residual shifts by about 3.40° just from this assumed plane. Consequently, the previously reported 4–5° cannot be interpreted as an independently identified SS node error. The sensitivity experiment neither proves a frame mismatch is the whole cause nor supplies a valid correction.

## Opposition and clock

NASA's sheets label their full-moon phase “ecliptic conjunction”; at a lunar eclipse this means opposition of solar and lunar longitudes. Greatest eclipse is a different event. We find the SS source opposition using the unchanged jyā witness, and compare it to NASA's published phase. The R94 nominal time is only **assumed** UT-like; both NASA eclipse-sheet times and NASA DE441 vectors are separate model predictions.

| Event | NASA phase UT | SS nominal phase, UT-like | SS minus NASA |
|---|---|---|---:|
| 2024-09-18 | 02:34:22.9 | 03:13:56 | +39.55 min |
| 2025-03-14 | 06:54:33.5 | 05:45:04 | −69.50 min |
| 2025-09-07 | 18:08:48.3 | 18:11:19 | +2.51 min |
| 2026-08-28 | 04:18:26.0 | 03:23:09 | −55.29 min |

The NASA sheets specify ΔT rounded to 74–75 seconds. At each greatest-eclipse label, evaluating the SS state at ± that interval changes its mean pāta by at most 0.166 arcsecond, Moon–pāta by at most 0.737 arcminute, and latitude by at most 0.056 arcminute. This is a time sensitivity, not a conversion of the SS clock or a claim that all clock conventions differ by ΔT alone. A single common clock shift cannot remove all four signed phase offsets under the stated assumptions. The changing offsets require further examination of source time conventions and model phase corrections, not a fitted epoch.

## Reproduction and evidence

Run `PYTHONPATH=optimized python benchmarks/ss-node-frame-time-audit.py --log /tmp/ss-node-frame-time.jsonl`. [JSON data](SS_NODE_FRAME_TIME_AUDIT.json) records all assumptions and both projections. The logger retains source phase search and reference-comparison events; the reference ephemeris is never used to initialize the source model. No observer location is used.

NASA sheets: [18 September 2024](https://eclipse.gsfc.nasa.gov/LEplot/LEplot2001/LE2024Sep18P.pdf), [14 March 2025](https://eclipse.gsfc.nasa.gov/LEplot/LEplot2001/LE2025Mar14T.pdf), [7 September 2025](https://eclipse.gsfc.nasa.gov/LEplot/LEplot2001/LE2025Sep07T.pdf), [28 August 2026](https://eclipse.gsfc.nasa.gov/LEplot/LEplot2001/LE2026Aug28P.pdf). These are NASA's calculations and not direct timing measurements. The remaining work is a source-supported common frame and node-definition mapping, plus an independent check of the SS nominal time axis and source-model phase calculations. No historical frame is asserted from the declination amplitude alone.
