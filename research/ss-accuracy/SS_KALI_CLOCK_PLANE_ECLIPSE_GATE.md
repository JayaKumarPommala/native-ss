# Kali clock, reference plane and lunar pāta: four-eclipse gate

**Result: a single constant clock correction and a common rotation from tropical to Lahiri longitude cannot resolve the tested phase discrepancies.** This is a finite statement about the four computed SS opposition roots and their Swiss references. It does not rule out time-dependent clocks, a different source interpretation, a physical-plane discrepancy or an implementation error. The 2018 lunar-eclipse classification remains unresolved; no constants, source initial phases or production baseline were changed.

## Clock and textual basis

SS I.60–67 describes longitude-related time correction and the prime meridian. The [Burgess translation and notes](https://vishvasa.github.io/jyotiSham/observation/history/hindu/sUrya-siddhAntaH/sarva-prastutiH/01/) identify the source's Laṅkā/Ujjayinī meridian and discuss deriving deśāntara from a lunar eclipse. The current `R94_NOMINAL_JD` code defines its source epoch as `588465.5 − (75°46′)/360`, an embedded **5 h 03 m 04 s** offset from that declared numerical origin. This states what the code does; neither the modern longitude number nor interpreting this nominal source JD as physical UT has been independently authenticated from the verse. Applying a second meridian correction without a documented conversion would double-count the *declared* offset.

[Raṅganātha II.57](https://indike.org/pramana/in.astro.siddhanta.early.suryasiddhanta!ranganatha.2.57) discusses using the calculated lunar node and the Moon–node jyā for latitude. [IV.15](https://indike.org/pramana/in.astro.siddhanta.early.suryasiddhanta!ranganatha.4.15) describes recomputing Moon/node corrections for eclipse contacts. The finite numerical search here advances source lunar node and latitude during each window, but is not a complete authentication of every source procedure or a measured contact calculation.

## Four Swiss opposition comparisons

Swiss Ephemeris is used in explicit Lahiri sidereal mode with file-backed Sun/Moon checks. Its total-eclipse search is a modeled reference; NASA's catalogs independently list the relevant [2018](https://eclipse.gsfc.nasa.gov/LEdecade/LEdecade2011.html) and [2022](https://eclipse.gsfc.nasa.gov/OH/OH2022.html) events, but catalog phase times are predictions rather than directly measured contacts. Source `R94_NOMINAL_JD` is assumed UT-like solely for comparison. All rows below compare **true opposition roots**, not eclipse maxima or U1–U4 contacts.

| Eclipse date | Swiss opposition UTC | SS opposition, nominal UT-like | SS − Swiss | SS window candidate |
|---|---|---|---:|---|
| 31 Jan 2018 | 13:26:44 | 14:03:25 | +36.69 min | Partial |
| 27 Jul 2018 | 20:20:21 | 18:36:44 | −103.61 min | Partial |
| 16 May 2022 | 04:14:09 | 04:42:24 | +28.24 min | Total |
| 8 Nov 2022 | 11:02:09 | 10:09:02 | −53.11 min | Total |

Swiss classifies all four events as total. The source candidates are found in a sampled ±6-hour window with source opposition diameters held fixed and local source relative longitude speed; they are not observer-specific visibility, measured contacts, or a proof of global nonexistence.

## What one constant clock offset can and cannot do

If a single additive clock conversion is applied to all source results, it shifts every opposition by the same amount and **cannot change the intervals between them**. The source interval from July 2018 to May 2022 is **131.85 minutes longer** than the Swiss opposition interval. Therefore no single constant reporting offset can reduce *both* errors below **65.93 minutes**. Considering all four events, their error range is **140.30 minutes**, so at least one must remain **70.15 minutes or more** away for any common additive offset.

This lower bound follows from the range of the observed *model-to-model residuals*. It is not an inferred historical clock correction, a fitted production value or a claim that time-dependent UT–TT mappings are impossible. No offset was applied to the engine. The earlier [node/phase ledger](SS_LAHIRI_NODE_PHASE_LEDGER.md) separately shows that holding the same ancient numerical JD while evaluating Swiss as UT versus TT changes the Kali Moon–Sun residual from −6.373° to +5.182°. Swiss's modeled ancient TT−UT is not an observed uncertainty bound.

## Longitude zero, physical plane and pāta

At each opposition the program computes Swiss Sun, Moon and mean node both tropically and in Lahiri mode, with the **same ecliptic-of-date and no-nutation settings**. In all four cases, the Moon−Sun angle and node−Sun angle agree to better than 10⁻⁸°, and lunar latitude to better than 10⁻⁸ arcminutes. This confirms that changing a **common longitude zero** does not change the tested relative geometry. It does not show that the SS ecliptic plane or clock is physically equivalent to the Swiss plane; an actual plane tilt or time conversion is a separate question.

At the four Swiss oppositions the source node minus Swiss **mean** node is +3.931°, +3.933°, +3.942° and +3.944°. Against Swiss **true** node it is +4.276°, +3.935°, +3.790° and +3.581°, respectively. These depend on an assumed common source/Swiss physical frame and on comparing model node definitions; neither Swiss mean nor true node is an observed SS pāta. They do not authorize importing Swiss nodes into the source model.

## Disposition and reproduction

A fixed common clock adjustment and a pure longitude-zero switch have been ruled out as complete fixes **for these tested model roots**. The broader cause of the phase and eclipse discrepancies remains unresolved; there is no text-authenticated basis here for modifying a source formula, constant, epoch or baseline. The four events, reference model U1–U4 values, source window details, same-plane rotation checks and limitations are in [SS_KALI_CLOCK_PLANE_ECLIPSE_GATE.json](SS_KALI_CLOCK_PLANE_ECLIPSE_GATE.json).

```sh
PYTHONPATH=optimized SS_SWISS_EPHE_PATH=/path/to/ephe python benchmarks/ss-kali-clock-plane-eclipse-gate.py --log /tmp/ss-clock-plane-fresh.jsonl --output /tmp/ss-clock-plane.json
PYTHONPATH=optimized python -m unittest discover -s tests -p 'test_ss_kali_clock_plane_eclipse_gate.py'
```

The ephemeris files must cover 2018 and 2022 and the log path must not already exist. Source values are not initialized or fitted from Swiss.
