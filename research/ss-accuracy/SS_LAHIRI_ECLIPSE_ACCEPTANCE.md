# Finite SS–Lahiri acceptance check: 2018 and 2022 lunar eclipses

**Decision: unresolved.** None of the 32 tested combinations of the five source-versus-Lahiri-seeded initial values produces totality in the tested **2018** source window, and none predicts totality at both reported 2018 and 2022 image times. This is a finite computational result under the documented source and clock assumptions, not a proof about all SS interpretations or a license to fit an offset. No source constant or baseline was changed.

## Textual and computational scope

The selected SS path uses the existing creation-derived revolution and epoch laws (I.29–58), jyā manda rules (II.34–39), and lunar latitude based on Moon minus its calculated node (II.56–58). The selected commentary, [Raṅganātha II.57](https://indike.org/pramana/in.astro.siddhanta.early.suryasiddhanta!ranganatha.2.57), states that the Moon's node is used as calculated and describes the radius divisor for lunar vikṣepa. [Raṅganātha IV.15](https://indike.org/pramana/in.astro.siddhanta.early.suryasiddhanta!ranganatha.4.15) describes recomputing Moon/node latitude for ingress and egress. The sampled search advances the Moon and node over the eclipse window, but the search is a numerical diagnostic and does not certify every historical textual interpretation or observed contact.

The seed is the previously described Swiss Lahiri state at the engine's Kali 0 nominal JD, treated as UT. Solar and lunar true longitudes are inverted through the unchanged SS manda rule to infer SS mean initial phases; the modeled Swiss mean node and solar/lunar mean apogees are mapped to the SS node and apsides. This mapping, the common physical ecliptic plane, and the ancient clock are hypotheses, not authenticated equivalences. A prior [UT/TT sensitivity](SS_2018_LAHIRI_KALI_INITIALIZATION.md) demonstrates substantial ancient time-scale dependence.

The five independently toggled initial parameters are source mean Sun, source mean Moon, lunar pāta, solar mandocca and lunar mandocca. Each takes either its unchanged original SS initial value or the value from that one specified Kali Lahiri seed. The original SS rates, jyā table, maximum lunar latitude, shadow geometry and production baseline remain unchanged. All 2⁵ = **32** subsets are evaluated; a later selection based on these same two events would be post-hoc, not independent validation.

## Swiss modeled reference and independently recorded eclipse states

| Eclipse | Swiss model U2 | Swiss model U3 | Independent image time |
|---|---|---|---|
| 27 July 2018 | 19:30:18 UTC | 21:13:13 UTC | [ESA](https://www.esa.int/About_Us/ESAC/Lunar_eclipse_27_July_2018), 21:03 UTC during total eclipse |
| 16 May 2022 | 03:29:05 UTC | 04:54:01 UTC | [NASA/USGS Landsat](https://ntrs.nasa.gov/api/citations/20230010150/downloads/montanaro_TIRS_eclipse_SPIE_12686.pdf), 04:22:38 UTC, described as full eclipse |

Swiss eclipse searches classify both as total and place both images within modeled U2–U3. The Swiss U2/U3 values are computed references, **not independently measured contacts**; image observations do not supply precise U2/U3. The lunar spacecraft-view geometry of the Landsat image is not equivalent to a precise geocentric contact observation.

## 32-combination result

For each input combination and event, the unchanged SS true Sun/Moon phase root is bracketed near the event, SS source Moon/node latitude is recomputed across ±6 hours, and the source umbral threshold is computed from the source diameters at that opposition. Candidate classification uses a sampled minimum, opposition diameters held fixed, and local source relative longitude speed. It is not a full contact or visibility certification.

| Check | 2018 | 2022 |
|---|---:|---:|
| Total candidates in source window | 0 / 32 | 8 / 32 |
| Partial candidates in source window | 8 / 32 | 8 / 32 |
| No umbral candidate in source window | 24 / 32 | 16 / 32 |
| Total at the reported image time | 0 / 32 | 4 / 32 |

No combination passes both reported image-state checks. In 2018, even the tested scenario with the smallest source-window totality margin remains **2.238′ outside** its inner threshold. That scenario was identified after examining the data and is not a proposed model or source-authenticated correction. All 32 source configurations classify the 2018 reported image time as outside umbral overlap under the nominal UT-like clock and fixed-opposition-diameter assumptions.

The all-original baseline yields a **partial candidate in 2018** and **total candidate in 2022**; at the reported 2018 image time it yields no umbra, while at the 2022 image time it yields totality. The all-Lahiri-seeded variant gives **no umbral candidate in either tested source window**, with opposition approximately **1016 minutes early in 2018** and **647 minutes early in 2022** relative to Swiss true opposition. Swiss totality time and Swiss true opposition are distinct quantities: the latter, not Swiss U2/U3 or observed maximum, is the timing comparator in these residuals.

These outcomes support the earlier stage and [quarterly-interval traces](SS_LAHIRI_KALI_INTERVAL_AUDIT.md): phase and Moon–node/latitude differences are both present. Changing a common sidereal longitude zero cannot eliminate their relative angles. They do not uniquely determine whether the historical clock, reference-plane and apsis conventions, implementation, epoch, or physical model approximations cause the discrepancies. No verified SS-source implementation error was found in this finite check, so none was promoted.

## Reproduce and limits

```sh
PYTHONPATH=optimized SS_SWISS_EPHE_PATH=/path/to/ephe python benchmarks/ss-lahiri-eclipse-acceptance.py --log /tmp/lahiri-acceptance-fresh.jsonl --output /tmp/lahiri-acceptance.json
PYTHONPATH=optimized SS_SWISS_EPHE_PATH=/path/to/ephe python -m unittest discover -s tests -p 'test_ss_lahiri_eclipse_acceptance.py'
```

Use a fresh JSONL log name and provide Swiss planetary/lunar files covering both Kali 0 and the 2018/2022 windows. File-backed Sun/Moon flags are checked separately; Swiss lunar eclipse type flags do not themselves identify the backend. The [JSON data](SS_LAHIRI_ECLIPSE_ACCEPTANCE.json) include the 32 scenarios, all image and source-window diagnostics and the Swiss model reference contacts. The log records every scenario. Quarterly samples, charts and the ancient Swiss coverage gap remain documented in the [interval audit](SS_LAHIRI_KALI_INTERVAL_AUDIT.md).
