# Ujjain: Kali clock and eclipse validation

The Ujjain test makes the observing location explicit. **It does not resolve the Swiss-initialized source discrepancies or determine the ancient TT–UT conversion.** The separate Swiss-initialized experimental core and the unchanged native SS baseline are evaluated side by side. Swiss local eclipse predictions are model outputs, not an observing log.

## Site and clock

The calculation uses Vedh Shala, Ujjain, at 23.1764° N, 75.7655° E, using [a published OpenStreetMap-derived site coordinate](https://geolocale.io/en/india/ujjain/vedh-shala-jantar-mantar). Elevation is **assumed 0 m**, not measured; this and local terrain/refraction affect horizon cases. The [district description](https://ujjain.nic.in/en/tourist-place/observatory/) identifies the observatory and notes Ujjain's traditional meridian role. Sūrya Siddhānta I.60–62 discusses the central meridian and Ujjayinī; it does not provide this modern measured longitude.

The existing R94 mapping uses 75°46′ E = 75.7666667° E to convert local mean midnight to a nominal JD. Vedh Shala's adopted longitude differs by **−0.28 seconds of mean solar time**. At the existing nominal epoch JD 6355425127/10800, the code's Julian-calendar UT-like label is 17 February 3102 BCE, 18:56:56, and the adopted site mean local time is about 23:59:59.72 on the same date. This expresses the mapping already in the model; it is **not an independent demonstration of the physical Kali epoch**. Astronomical year −3101 is 3102 BCE. The clock is nominal: local mean solar time is not local apparent solar time, and the physical meaning of the ancient UT/TT conversion and its uncertainty remain open.

For modern display, IST is UT + 05:30 as an approximation to UTC; at the adopted longitude IST is **26 minutes 56.28 seconds ahead of local mean solar time**. IST is not applied retroactively to the ancient epoch.

## Swiss local reference and SS controls

Swiss's `sol_eclipse_when_loc` and `lun_eclipse_when_loc` search for events visible above its model horizon at the specified location. The local maximum can differ from the global greatest eclipse, especially when the Moon is rising or setting. Swiss's reported flags and values are predictions, not independent measurements. See the [Swiss programming documentation](https://www.astro.com/swisseph/swephprg.htm).

| Event | Swiss global type | Swiss result at Ujjain | SS Swiss-initialized experiment | Native SS control |
|---|---|---|---|---|
| 3 Mar 2026 lunar | Total | Partial portion after moonrise; local maximum 18:33:08 IST, apparent altitude 0.185° | No umbral source overlap in the target window | Global umbral **total** calculation exists, but site projection is `UNKNOWN`; source opposition ~16:48 IST |
| 2 Aug 2027 solar | Total | Partial; local maximum 16:37:15 IST, magnitude 0.297, obscuration 0.188 | No source local solar event in the target window | Partial **candidate**, source apparent conjunction ~17:36:41 IST; actual visibility `UNKNOWN` |
| 20–21 Feb 2027 lunar | Penumbral | Swiss local maximum 04:42:52 IST on 21 Feb | No source umbral event; penumbral unsupported | Source umbral calculation is not validation of a penumbral event |
| 18 Jul 2027 lunar | Penumbral | Swiss flags local geometry at 21:33 IST | Penumbral unsupported | Penumbral unsupported |

For March 2026, Swiss returns local partial-phase end near 18:47 IST, with moonrise/local maximum near 18:33 IST. Because the apparent altitude is only about 0.19°, terrain, refraction and the zero-elevation assumption matter. The global total maximum precedes moonrise; a global total classification must not be reported as totality visible at Ujjain. The native SS 16:48 value is a **geocentric source opposition**, not a local maximum, and its drawing projection is unresolved. The comparison to 18:33 is contextual, not a like-for-like timing residual.

For August 2027, the native source result is a local partial candidate, not a certified sighting; its apparent conjunction is not necessarily the same instant as Swiss's maximum obscuration. The Swiss-initialized source test reports no local event within ±2 days of the global reference. This does not by itself identify whether the problem is the source epoch, frame, rates, eclipse geometry or their interactions. The Swiss 2027 solar value is an advance prediction, not a measured observation.

The Swiss local search finds **no Ujjain solar eclipse in 2026**, and finds no local August 2026 lunar eclipse; these are site- and horizon-dependent model results. It finds the February and July 2027 penumbral lunar geometry locally, but the source umbral algorithm cannot validate penumbral visibility. NASA notes the [July 2027 penumbral event is exceptionally subtle](https://science.nasa.gov/moon/eclipses/); an above-horizon flag is not a guarantee of visual detectability.

The [JSON result](SS_UJJAIN_ECLIPSE_VALIDATION.json) records all four global 2026 events and all five global 2027 events, Swiss local matches, both source streams, unknowns and errors. Each target uses a four-day source window around a Swiss global event, so this is a targeted comparison, **not a complete blind search for false positives**. Both source pipelines explicitly report actual visibility as `UNKNOWN`. The local search is not a test of the earlier 2000–2026 all-year data.

## Reproduce

Install the optional Swiss Ephemeris binding and supply the four file-backed ephemerides described in [the Swiss Kali pilot](SS_SWISS_KALI_PILOT.md), then run:

```sh
PYTHONPATH=optimized SS_SWISS_EPHE_PATH=/path/to/ephe python benchmarks/ss-ujjain-eclipse-validation.py --log /tmp/ss-ujjain.jsonl --output /tmp/ss-ujjain.json
PYTHONPATH=optimized python -m unittest discover -s tests -p 'test_ss_ujjain_eclipse_validation.py'
```

Structured logs capture the per-event stage and preserve errors. Constants and native baseline are unchanged. The local reference output itself does not provide an independent backend flag for the eclipse-search APIs.
