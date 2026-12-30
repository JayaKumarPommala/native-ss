# Kali-origin Moon–node and opposition intervals: 2026

## Outcome

The August 2026 false totality remains **unresolved**. This audit traces the native Kali-derived Sun, Moon, lunar mandocca and lunar pāta without changing the source constants or using a NASA state to initialize the source. The clearest diagnostic is the interval from the ascending-node crossing to full Moon: the source interval is about **1h 27m**, while the cached NASA reference interval is about **9h 31m**. A uniform shift of all source timestamps would leave the source interval unchanged; it cannot by itself resolve this difference.

This does **not** prove which source component is wrong. A node crossing depends on both the Moon's corrected longitude and the node, and the NASA ecliptic-of-date and assumed SS plane need not coincide. Source nominal JD labels are treated as UT-like for comparison; that conversion is not independently authenticated. NASA calendar and eclipse results are model predictions, not measured contacts. No observer, Swiss ephemeris, bīja, fitted correction or source-constant adjustment was used, and baseline files remain unchanged.

## SS path and source interpretation

The source uses the full revolution counts from the creation-count convention, including the Kali-derived initial source pāta 180° and lunar mandocca 90°. The Moon's true longitude applies the jyā-based single lunar manda; lunar latitude follows its longitude relative to pāta with the `UNVE_R94_DECLARED` jyā witness. SS II.57 describes the lunar node-relative latitude and SS IV.6–15 uses it in the eclipse construction; [SS II electronic text and Burgess translation](https://indike.org/pramana/in.astro.siddhanta.early.suryasiddhanta.2) and [SS IV with Burgess translation](https://indike.org/pramana/in.astro.siddhanta.early.suryasiddhanta.4). [Raṅganātha's IV.15 commentary](https://indike.org/pramana/in.astro.siddhanta.early.suryasiddhanta!ranganatha.4.15) describes opposite node motion during contact iteration. These are electronic readings, not a new collation of manuscripts or all commentaries.

The source latitude-zero search uses two-hour brackets in a ±48-hour window around each cached reference event, includes exact sampled zeros and verifies the ascending or descending direction. It finds one matching source crossing for each of the 14 cached March–August events. This is a bounded search, not a proof of completeness for arbitrary inputs.

## August node-to-full-Moon comparison

| Event | Native SS source, nominal UT-like | NASA predicted reference, UT |
|---|---|---|
| Ascending-node crossing | 28 Aug 2026 01:55:46 | 27 Aug 2026 18:47 (minute-rounded) |
| Full Moon / ecliptic opposition | 28 Aug 2026 03:23:09 | 28 Aug 2026 04:18:26 |
| Time from crossing to opposition | 1h 27m 22s | 9h 31m 26s |

The source crossing is approximately **7h 09m later** than the cached reference crossing, while its opposition is approximately **55m earlier** than the NASA reference. Their separation differs by about **8h 04m**. Node times are rounded to minutes and source seconds are numerical reporting, not accuracy claims.

The reference crossing is from the repository's cached [NASA SKYCAL fixture](NASA_SKYCAL_MAR_AUG_2026.json). The NASA page currently serves an interactive calendar whose generated table could not be independently retrieved as static text during this run. The 18:47 entry is corroborated by [AstroPixels' 2026 almanac](https://www.astropixels.com/almanac/almanac21/almanac2026gmt.html), by Fred Espenak, the same NASA calendar author; it is not an independent measurement. The opposition and partial-eclipse status are from [NASA's August 2026 eclipse sheet](https://eclipse.gsfc.nasa.gov/LEplot/LEplot2001/LE2026Aug28P.pdf). NASA's [Saros guidance](https://eclipse.gsfc.nasa.gov/SEsaros/SEsaros.html) associates even lunar Saros numbers with the ascending node; the NASA sheet lists Saros 138.

At the source opposition, the Moon–pāta argument is +0.773967° and source latitude is +3.646966′. That lies inside the source IV.1–5 inner shadow threshold of approximately 24.280′ and explains **why this source calculation produces totality**. NASA reports a partial eclipse. It does not demonstrate an error in the node rate alone, since the source Moon, mandocca, phase root and comparison plane also contribute.

## How the source reaches its argument

From the source node crossing to source opposition, the source mean Moon advances +0.799457°, its manda correction changes −0.028704°, and source pāta advances −0.003215° (retrograde). The source crossing begins essentially at a zero argument, so:

`0.799457° − 0.028704° − (−0.003215°) = 0.773967°`.

The exact calculated identity residual is below 10⁻⁸ degrees. This decomposes the **source's own argument**, not the NASA difference into independently measured physical causes. Across the 14 cached reference node events, source crossing residuals range from about +1.64 h to +14.62 h. The variability in this sample does not support treating all crossing residuals as one uniform clock offset; it does not establish a particular alternative formula.

The prior [Kali August state and shadow trace](SS_KALI_AUGUST_PATA_TRACE_2026.md) compares the same-time source longitude/latitude components with a NASA-derived approximate shadow-plane proxy and documents reference-frame limitations. The earlier [bounded source window audit](SS_KALI_ROOT_WINDOW_2026.md) found an opposition-only `NO_SEED` search limitation in a synthetic case; it did not change the August result. No source-authenticated correction has yet been demonstrated to eliminate the disagreement without changing constants.

## Reproduction

```sh
PYTHONPATH=optimized python benchmarks/ss-kali-node-phase-2026.py \
  --log /tmp/ss-kali-node-phase.jsonl > /tmp/ss-kali-node-phase.json
PYTHONPATH=optimized python -m unittest discover -s tests -p 'test_ss_kali_node_phase_2026.py'
```

The log path must not exist; detailed logs contain dates and computed positions. Results are in `SS_KALI_NODE_PHASE_2026.json`. Logs retain 14 source roots, root residuals, mandocca, source Moon and pāta, plus the separate August interval and phase decomposition.
