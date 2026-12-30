# Photographed lunar eclipses, 2024–2026: SS source validation

## Result

Of the five photographed umbral events examined, the current Kali-origin SS source workflow reproduces the **type of one**, the March 2026 total eclipse. It returns no umbral overlap for the 2024 partial eclipse, partial classifications for the two 2025 total eclipses, and total for the August 2026 partial eclipse. The calculations below **do not resolve** those four discrepancies or establish a unique correction in the text.

The March 2024 penumbral eclipse is included as catalog context. No photographic record was verified in this audit and the source workflow does not model a penumbra. A source result of no *umbral* overlap is therefore not a test of penumbral prediction.

## Input and evidence

The SS calculation uses the existing Kali-origin phase law and the explicitly declared `UNVE_R94_DECLARED` jyā witness for lunar latitude and manda. [SS II.57](https://indike.org/pramana/in.astro.siddhanta.early.suryasiddhanta.2) and [Raṅganātha II.57](https://indike.org/pramana/in.astro.siddhanta.early.suryasiddhanta!ranganatha.2.57) are the source readings for Moon–node latitude; [SS IV.1–15](https://indike.org/pramana/in.astro.siddhanta.early.suryasiddhanta.4) and [Raṅganātha IV.15](https://indike.org/pramana/in.astro.siddhanta.early.suryasiddhanta!ranganatha.4.15) cover umbral geometry and repeated contact calculations. This audit does not claim that all commentary witnesses or textual alternatives are authenticated.

NASA's [2024](https://eclipse.gsfc.nasa.gov/OH/OH2024.html), [2025](https://eclipse.gsfc.nasa.gov/OH/OH2025.html) and [2026](https://eclipse.gsfc.nasa.gov/OH/OH2026.html) catalogs provide **predicted** greatest-eclipse UT labels used to select ±2-day source search windows. They do not initialize the source state or tune any constant. Separate post-event records support the five umbral classifications:

- 2024-09-18: [NASA-published partial-eclipse photographic sequence](https://science.nasa.gov/image-article/apod-2024-september-20-a-hazy-harvest-moon/).
- 2025-03-14: [totality photographs from Cerro Tololo](https://science.nasa.gov/image-article/apod-2025-march-15-tololo-totality/).
- 2025-09-07: [totality time-lapse sequences](https://science.nasa.gov/image-article/apod-2025-september-12-lunar-eclipse-in-two-hemispheres/).
- 2026-03-03: [NASA photographs of totality in Utah](https://science.nasa.gov/resource/march-2026-total-lunar-eclipse-as-seen-from-knolls-utah/).
- 2026-08-28: [NASA's partial-eclipse photograph and post-event report](https://www.nasa.gov/image-article/rising-over-louisiana/).

These published pages supply photographic or qualitative event evidence; they do not, as used here, supply an independently measured set of contact times, measured Moon–node longitudes or measured shadow radii. A single partial-phase image is not itself a complete time series proving the absence of totality; the August event type is also stated in NASA's post-event report and prediction catalog. No images were downloaded into the repository.

## Bounded source results

The source minimum is found in a ±3-hour window around its source-model opposition; source umbral contacts are bracketed in ±4 hours. It is a bounded numerical comparison, not a proof that every grazing or off-window event is found. Positive outer margin means the source's planar center is outside the half-sum of its disk diameters; negative inner margin means it is inside the half-difference at the reported minimum. The last two columns use source geometry, not NASA measurements.

| UTC date | Record / catalog type | SS bounded result | Source Moon latitude at opposition | Source inner / outer margin at minimum |
|---|---|---|---:|---:|
| 2024-03-25 | Penumbral, catalog context | No umbral overlap; **penumbra unsupported** | +71.58′ | +49.40′ / +20.17′ |
| 2024-09-18 | Partial, photographed | **No umbral overlap in source window** | −74.05′ | +45.28′ / +10.60′ |
| 2025-03-14 | Total, photographed | **Partial or contained overlap** | +36.77′ | +13.94′ / −16.03′ |
| 2025-09-07 | Total, photographed | **Partial or contained overlap** | −35.19′ | +8.21′ / −24.94′ |
| 2026-03-03 | Total, photographed | Total | +0.45′ | −24.82′ / −57.09′ |
| 2026-08-28 | Partial, photographed and reported | **Total** | +3.65′ | −20.65′ / −51.50′ |

The “partial or contained” label is the inherited planar overlap classification. These events have source umbra larger than the source Moon, but their opposite classifications remain subject to the bounded-search and source-geometry qualifications.

## Trace and interpretation

At the source oppositions the source Moon–pāta angles modulo 360° are approximately 344.08° (2024 September), 172.18° (2025 March), 352.52° (2025 September), 179.90° (2026 March), and 0.77° (2026 August). The source's own chosen jyā converts these source angles to the latitudes in the table. At source minima, the positive or negative margins explain the source's returned type. They are not independently observed node positions.

The September 2025 source minimum occurs approximately **4.9 nominal minutes after** the NASA catalog's predicted greatest-eclipse time, yet the source remains 8.21′ outside its totality threshold. This is evidence against assuming that a small match in event timing alone demonstrates correct latitude and shadow geometry for that event. It is not a comparison of identical physical coordinates: the source time scale is nominal, NASA's value is predicted and rounded to a minute, and the two models' planes and shadow definitions are not independently aligned.

For each event, the audit also ran both existing source-workflow readings: derivative motion with recomputed latitude, and SS II.47–49 traditional daily motion with SS IV.14–15 fixed-motion contact propagation. Their **opposition classifications agree** across these six dates. This does not show that every possible source interpretation has been exhausted, nor that any one component (epoch, pāta, mandocca, lunar phase, latitude, radius or frame) is uniquely responsible.

The data do not support changing a revolution count, maximum latitude, shadow constant or initial phase to force the observed outcomes. No such fit was attempted. March/September 2026 solar false-positive questions are outside this lunar umbral audit.

## Reproduce

```sh
PYTHONPATH=optimized python benchmarks/ss-recorded-lunar-2024-2026.py \
  --log /tmp/new-recorded-lunar.jsonl > /tmp/recorded-lunar.json
PYTHONPATH=optimized python -m unittest discover -s tests -p 'test_ss_recorded_lunar_2024_2026.py'
```

The JSONL destination must not already exist. [Inputs and provenance](RECORDED_LUNAR_ECLIPSES_2024_2026_INPUT.json) and [complete numerical output](SS_RECORDED_LUNAR_2024_2026.json) are versioned. Per-event structured logs include source Sun–Moon phase, pāta, mandocca, Moon–node angle, latitude and geometric margins. SS constants, Kali epoch, original baseline and observer-independent design remain unchanged; no Swiss ephemeris data or NASA-derived phase initialization is used.
