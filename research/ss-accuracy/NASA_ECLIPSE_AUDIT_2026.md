# SS comparison with NASA's 2026 eclipse catalogue

## Reference and scope

This audit follows the request to use NASA's eclipse listings as the external reference. It uses no other ephemeris library, observing site, fitted state, changed SS constant or change to the existing baseline. Earlier research remains historical; it is not an input to this calculation.

[NASA's 2026 eclipse page](https://eclipse.gsfc.nasa.gov/OH/OH2026.html) lists two solar and two lunar eclipses. Its times are **catalogue predictions**, not independently measured contact times; the listed lunar contacts are rounded to the nearest minute. The curated inputs are `NASA_ECLIPSE_2026_INPUT.json`, with no location data. The source is the existing R94 nominal axis and SS source rules. Treat its displayed UT-like labels as a declared comparison convention, not a historically authenticated UT conversion.

To reproduce without an external ephemeris:

```sh
PYTHONPATH=optimized python benchmarks/ss-nasa-eclipses-2026.py > /tmp/nasa-2026.json
```

The saved output is `NASA_ECLIPSE_2026_COMPARISON.json`. `--debug` sends event, source syzygy and NASA time to stderr. Both the continuous default and the opt-in `UNVE_R94_DECLARED` jyā-manda case are included; neither changes source constants. Lunar contacts use a planar SS Earth-umbra/Moon model at time-varying longitude, latitude and source disk sizes. Roots are bracketed every five minutes within four hours of SS opposition. A tangency without a sign change could be missed. The source minimum is found by optimizing a relative time offset within ±3 hours; it is minimum center separation, not necessarily greatest obscuration.

The solar calculation is an instantaneous source-derived **necessary envelope bound**. `NOT_EXCLUDED` does not mean that the shadow intersects Earth, that a location sees an eclipse, or that the eclipse is total or annular. Solar longitude conjunction and NASA greatest eclipse are different events; their times must not be labeled a contact-time error.

## Four NASA events

| NASA event and greatest eclipse UT | NASA classification | SS continuous result at NASA greatest time | Status |
| --- | --- | --- | --- |
| Feb 17, 12:12 | Annular solar | Source envelope **not excluded** | Bound alone cannot determine whether an eclipse occurs or distinguish annular from total. |
| Mar 3, 11:34 | Total lunar | Source Moon is inside umbra at this instant | Momentary stage agrees; calculated contacts differ. |
| Aug 12, 17:46 | Total solar | Source envelope **not excluded** | Bound alone cannot classify totality or global visibility. |
| Aug 28, 04:13 | Partial lunar | Source overlap is partial at this instant | Momentary stage agrees, but the model also predicts a total phase earlier, which conflicts with the NASA partial-only event. |

## Lunar contacts

All times are UT labels; SS uses its nominal axis. NASA U1/U4 are umbral first/last contacts and U2/U3 are the beginning/end of totality. Dashes indicate that NASA lists no totality for that partial eclipse.

| Event and contact | NASA predicted | SS continuous | SS jyā manda |
| --- | --- | --- | --- |
| Mar 3 U1 | 09:50 | 09:25:57 | 09:26:18 |
| Mar 3 U2 | 11:04 | 10:28:52 | 10:29:08 |
| Mar 3 U3 | 12:03 | 12:07:20 | 12:07:32 |
| Mar 3 U4 | 13:17 | 13:10:04 | 13:10:21 |
| Aug 28 U1 | 02:34 | 01:30:44 | 01:30:27 |
| Aug 28 U2 | — | 02:33:49 | 02:33:37 |
| Aug 28 U3 | — | 04:11:35 | 04:11:25 |
| Aug 28 U4 | 05:52 | 05:14:50 | 05:14:34 |

The March SS source-plane minimum center separations are approximately 11:18:07 (continuous) and 11:18:20 (jyā), while NASA's predicted greatest eclipse is 11:34. The August source-plane minimum is approximately 03:22:40 (continuous) and 03:22:31 (jyā), while NASA's greatest eclipse is 04:13. These quantities use different geometry, so their time differences are diagnostic comparisons, not direct residuals between identical event definitions.

The results identify both a timing disagreement and an August classification disagreement. They do not isolate a unique historical cause. Do not regard the 04:13 instantaneous August partial state as validating the whole eclipse, because the SS model produces an additional total phase. The NASA catalog does not supply independent measured geocentric state or instrument uncertainties sufficient to initialize a source correction.

## Verification and limits

`tests/test_nasa_eclipses_2026.py` checks the four-event scope, Gregorian/JD conversion, solar-bound labeling, the August false total phase and the interior minimum search. The minimum search optimizes a time **offset** instead of the large Julian-day value so optimizer tolerance does not create a spurious shifted minimum. The source model and constants are unchanged; no catalogue times are fed back into the source phases. Full three-dimensional shadow/Earth geometry, source text adjudication and observationally documented holdouts remain open.
