# Historical frame, nominal clock and four lunar phase traces

**Result: partially verified.** SS and Raṅganātha identify a traditional ecliptic/equator relationship, a calculated lunar pāta and a prime-meridian civil-day procedure. The 1860 SS worked-example day count is consistent with the repository's declared meridian clock. These facts do **not** establish that the traditional ecliptic is identical to the JPL J2000 ecliptic, equate the mean node with an osculating node, or independently certify the absolute SS-to-UT clock. All four eclipse discrepancies remain open. The baseline and SS constants are unchanged.

## What the sources actually support

- [SS I.50–54, I.60–67](https://indike.org/pramana/in.astro.siddhanta.early.suryasiddhanta.1) describes a Laṅkā-meridian midnight civil-day count, mean motions, retrograde node, terrestrial longitude correction and calculation at a specified time. It does not specify Greenwich UT or a modern numerical longitude for the meridian.
- [SS III.9–12](https://indike.org/pramana/in.astro.siddhanta.early.suryasiddhanta.3) relates ayana correction to the solstitial/equinoctial frame and shadows. [Raṅganātha III.10](https://indike.org/pramana/in.astro.siddhanta.early.suryasiddhanta!ranganatha.3.10) discusses the moving ecliptic/equator intersection and a reference near Revatī. This is evidence for a traditional relationship; it does not uniquely specify an ICRF/J2000 physical orientation without an independently supported mapping. No star identification is assumed.
- [SS II.57 and Raṅganātha II.57](https://indike.org/pramana/in.astro.siddhanta.early.suryasiddhanta!ranganatha.2.57) describe lunar latitude relative to the calculated pāta; Raṅganātha states that the lunar node is taken as obtained. They do not give a transformation from that mean node to a JPL instantaneous osculating node.

The electronic readings and Burgess translation are cited as textual witnesses, not a fresh manuscript collation. The traditional ayana position is a change of longitude reference; a **common** in-plane shift of both node and Sun cancels from `(node − Sun)`. This algebra does not prove that the underlying physical ecliptic planes coincide. Both signs were checked against the unmodified source values in this run; no ayana offset was fitted.

## Clock anchor and limits

The previously documented Burgess I.53 worked mean-state example gives **1,811,945** elapsed Kali civil days at the beginning of 1 January 1860 on the traditional reference meridian; see [native epoch audit](NATIVE_EPOCH_AUDIT_V1.md) for the printed numerical state comparisons. With the existing R94 meridian convention of **75°46′ east**, 00:00 local nominal time corresponds arithmetically to **18:56:56 on 31 December 1859**, a difference of **5 h 3 m 4 s**. The exact rational day-count identity passes. The meridian's modern numerical longitude and UT interpretation are assumptions of the existing adapter, not quantities proven by this worked example. It verifies a calendar/meridian calculation, not an observed eclipse or historical ΔT.

The earlier [clock audit](SS_COMMON_FRAME_PHASE_AUDIT.md) records an additional 3.2-second difference between two repository reference-longitude conventions. That is not silently corrected here. A real SS-to-UT conversion would need independently supported calendar, local time/mean-versus-apparent time, meridian and time-scale conventions. Neither the source verses nor this worked calculation alone supply all of them.

## Four source phases and mean pāta

Each row evaluates the unchanged SS source at NASA's predicted **opposition time**, with R94 nominal JD treated as UT-like solely for comparison. The source phase decomposition is an identity in degrees:

`true phase − 180° = (mean Moon − mean Sun − 180°) + lunar manda − solar manda`, wrapped to ±180°.

| NASA opposition | SS elapsed Kali days | SS mean pāta | Mean phase − 180° | Lunar manda | Minus solar manda | True phase − 180° | SS opposition minus NASA |
|---|---:|---:|---:|---:|---:|---:|---:|
| 2024-09-18 | 1872106.318 | 346.798° | -0.859° | -1.615° | +2.109° | -0.365° | +39.55 min |
| 2025-03-14 | 1872283.498 | 337.410° | -0.894° | +3.491° | -2.050° | +0.547° | -69.50 min |
| 2025-09-07 | 1872460.967 | 328.007° | +2.577° | -4.578° | +1.979° | -0.022° | +2.51 min |
| 2026-08-28 | 1872815.390 | 309.228° | +3.263° | -4.591° | +1.779° | +0.451° | -55.29 min |

The components show why an error in a single common clock shift cannot explain these signed differences under the declared comparison convention. They do **not** independently establish which SS component is physically wrong: the NASA phase target is a separate model prediction, while the source mean and manda terms belong to one SS computation. Local phase-speed estimates reproduce the four time differences within 0.1 minute, confirming the phase-to-time bookkeeping. Source node motion is also traced directly from the Kali anchor using the unchanged retrograde count, and its wrapped value is checked against the active source state.

The previously reported node-minus-Sun residuals of +5.012°, +4.333°, +4.538° and +4.269° are evaluated at NASA's **greatest-eclipse** instants, not the opposition times used in the table above. Their frame and mean-versus-instantaneous qualifications remain in [the common frame audit](SS_COMMON_FRAME_PHASE_AUDIT.md). They cannot be attributed uniquely to mean pāta drift.

## Reproduce

```sh
PYTHONPATH=optimized python benchmarks/ss-historical-frame-clock-trace.py --log /tmp/ss-historical-frame-clock.jsonl
PYTHONPATH=optimized python -m unittest discover -s tests -p 'test_ss_historical_frame_clock_trace.py'
```

[Machine-readable output](SS_HISTORICAL_FRAME_CLOCK_TRACE.json) includes the unwrapped node, lunar apsis, ayana, mean and manda intermediates, clock anchor and logging. NASA eclipse sheets and JPL geometric vectors are external model references only; no values are fitted to them. No observer site or Swiss data is used.
