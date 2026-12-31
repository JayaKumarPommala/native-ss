# Final acceptance gate: four lunar eclipses

**Decision: NOT ACCEPTED for four-eclipse accuracy.** The bounded acceptance audit is complete, but the unchanged source model does not match the NASA classifications on any of the four selected events. No newly verified implementation error was found in this gate, so no source algorithm or constant was changed. The baseline remains unchanged. This decision applies to these four events and the declared source workflow; it is not a certification of all SS readings or of the engine as a whole.

## Acceptance criteria

1. Replay an SS worked lunar eclipse with printed input, intermediate quantities, contact calculations and a documented treatment of conflicts.
2. Check source epoch/phase, manda, pāta, latitude and umbral geometry; change implementation only for a demonstrable error supported by SS or its commentaries.
3. Compare the four preselected eclipses with NASA classification and opposition, without NASA-derived initialization or adjusting constants.
4. Record tested outcomes, unverified causes, limits and final dispositions rather than start another unbounded optimization cycle.

## Worked example: Burgess 1860

The replay uses the repository's existing transcription, which the prior [visual collation](SS_BURGESS_1860_VISUAL_COLLATION_2026.md) describes as checked against the 1935 Calcutta reprint. It is one edition and is not an independently verified manuscript or observed contact set. Source rules include [SS I](https://indike.org/pramana/in.astro.siddhanta.early.suryasiddhanta.1), [II](https://indike.org/pramana/in.astro.siddhanta.early.suryasiddhanta.2), [IV](https://indike.org/pramana/in.astro.siddhanta.early.suryasiddhanta.4), and [Raṅganātha II.57](https://indike.org/pramana/in.astro.siddhanta.early.suryasiddhanta!ranganatha.2.57) and [IV.15](https://indike.org/pramana/in.astro.siddhanta.early.suryasiddhanta!ranganatha.4.15). The text and commentaries determine the source calculations; the worked example and NASA are external checks.

| Check | Result |
|---|---|
| Strict calendar replay | **Blocked:** 4,960 elapsed years, 10 months and 14 elapsed tithis calculate to Kali day 1,811,982; the worked example prints 1,811,981. The cause is not established. |
| Conditional replay using printed day | 26 stage checks pass; 6 checks pass conditionally using printed intermediate inputs; 2 printed inner half-durations disagree. |
| Printed inner-duration arithmetic | The previously collated print gives 724 as the square of 27′55″; the actual square is 779.3403 arcmin². The source routine already squares the half-difference, so reproducing 724 would introduce an error. |
| Source node and latitude | Under the printed-day condition, the replay checks mean node, lunar longitude, jyā and latitude against the printed rounded values. This supports internal replay, not physical accuracy or resolution of the one-day conflict. |

The complete [machine-readable output](SS_FINAL_ECLIPSE_ACCEPTANCE.json) includes the original calendar inputs, every recorded source stage, printed values, tolerances, conflicts, both duration checks and eclipse trace. The standalone replay's 34 stage checks are listed below. `CONDITIONAL_PASS` explicitly indicates a check dependent on printed inputs or a conditional interpretation; it is not a separate observational validation.

| Stage | Quantity | Computed | Printed | Unit | Outcome |
|---|---|---:|---:|---|---|
| II | ujjain_mean_Sun | 293.283665 | 293.283611 | degrees | PASS |
| II | ujjain_mean_Moon | 99.738803 | 99.738611 | degrees | PASS |
| II | ujjain_mean_Moon.apsis | 313.717307 | 313.716944 | degrees | PASS |
| II | ujjain_mean_Rahu | 292.526757 | 292.526389 | degrees | PASS |
| II | washington_mean_Sun | 293.700940 | 293.700833 | degrees | PASS |
| II | washington_mean_Moon | 105.317288 | 105.317222 | degrees | PASS |
| II | washington_mean_Moon.apsis | 313.764463 | 313.764167 | degrees | PASS |
| II | washington_mean_Sun.apsis | 77.289986 | 77.290000 | degrees | PASS |
| II | washington_mean_Rahu | 292.504324 | 292.503889 | degrees | PASS |
| III | Sun_true_midnight | 295.004391 | 295.000000 | degrees | PASS |
| III | Sun_sidereal_daily_midnight | 60.813696 | 60.800000 | arcmin/sidereal_day | PASS |
| III | Moon_true_midnight | 102.904722 | 102.900000 | degrees | PASS |
| III | Moon_sidereal_daily_midnight | 849.577520 | 849.550000 | arcmin/sidereal_day | PASS |
| IV | opposition_since_mean_midnight | 55.056262 | 55.050000 | sidereal_ghati | PASS |
| IV/VII | Sun_true_opposition | 295.934028 | 295.933333 | degrees | PASS |
| IV/VII | Moon_true_opposition | 115.934028 | 115.933333 | degrees | PASS |
| IV/VII | Moon_node_opposition | 292.455838 | 292.455278 | degrees | PASS |
| V | opposition_after_sunrise_from_printed_components | 37.516667 | 37.516667 | sidereal_ghati | CONDITIONAL_PASS |
| V | ascensional_difference | 817.907112 | 819.000000 | prana | CONDITIONAL_PASS |
| VI | sun_diameter_yojana | 6702.625558 | 6702.810000 | yojana | PASS |
| VI | moon_angular_diameter | 34.687083 | 34.683333 | arcmin | PASS |
| VI | shadow_angular_diameter | 90.502992 | 90.500000 | arcmin | PASS |
| VII | moon_node_bhuja | 3.478190 | 3.483333 | degrees | PASS |
| VII | moon_node_bhuja_jya | 208.691374 | 209.000000 | radius_units | PASS |
| VII | moon_latitude | -16.389375 | -16.416667 | arcmin | PASS |
| VII | raw_obscuration | 46.205662 | 46.200000 | arcmin | PASS |
| VIII | external_first_half_duration | 4.655374 | 4.655556 | sidereal_ghati | PASS |
| VIII | external_last_half_duration | 4.447060 | 4.441667 | sidereal_ghati | PASS |
| VIII | internal_first_half_duration | 1.808802 | 1.708333 | sidereal_ghati | DISAGREES |
| VIII | internal_last_half_duration | 1.600188 | 1.494444 | sidereal_ghati | DISAGREES |
| IX | middle_valana_at_printed_inputs | -0.497784 | -0.500000 | angula | CONDITIONAL_PASS |
| IX | first_valana_at_printed_inputs | 10.026436 | 10.030000 | angula | CONDITIONAL_PASS |
| IX | last_valana_at_printed_inputs | -11.944379 | -11.930000 | angula | CONDITIONAL_PASS |
| X | projection_scale_at_printed_inputs | 3.700592 | 3.700000 | arcmin/angula | CONDITIONAL_PASS |

## Four NASA comparisons

The source values below are computed at **source-model opposition**. Source classifications come from the existing source-only minimum-separation search over ±3 hours, with a ±4-hour contact search; off-window minima or exact tangencies can be missed. NASA's sheets supply the independent classification and predicted opposition time. Source nominal times are assumed UT-like for this comparison; an absolute SS-to-UT conversion is not certified. The Moon–pāta argument, mandocca, shadow margins and all contact outputs are in the JSON. NASA values never initialize the source state.

| Lunar eclipse | NASA | SS bounded source result | SS pāta | SS latitude | SS opposition − NASA |
|---|---|---|---:|---:|---:|
| 2024-09-18 | PARTIAL | NO_UMBRAL_OVERLAP | 346.797° | -74.047′ | +39.55 min |
| 2025-03-14 | TOTAL | PARTIAL_OR_CONTAINED | 337.413° | +36.771′ | -69.50 min |
| 2025-09-07 | TOTAL | PARTIAL_OR_CONTAINED | 328.007° | -35.189′ | +2.51 min |
| 2026-08-28 | PARTIAL | TOTAL | 309.230° | +3.647′ | -55.29 min |

The March and September 2025 source values are `PARTIAL_OR_CONTAINED`, the name returned by the existing source geometry. In these two cases they disagree with NASA's total class. The 2024 source search reports no umbral overlap while NASA reports partial; August 2026 gives source total versus NASA partial. These are **model–reference differences** under the declared conventions, not proof that an individual source constant or rule is wrong.

Sources: NASA eclipse sheets [18 Sep 2024](https://eclipse.gsfc.nasa.gov/LEplot/LEplot2001/LE2024Sep18P.pdf), [14 Mar 2025](https://eclipse.gsfc.nasa.gov/LEplot/LEplot2001/LE2025Mar14T.pdf), [7 Sep 2025](https://eclipse.gsfc.nasa.gov/LEplot/LEplot2001/LE2025Sep07T.pdf), and [28 Aug 2026](https://eclipse.gsfc.nasa.gov/LEplot/LEplot2001/LE2026Aug28P.pdf). These are NASA model predictions, not measured contact times. Photographic records and evidence status are listed in [the input register](RECORDED_LUNAR_ECLIPSES_2024_2026_INPUT.json).

## Issue dispositions

| Issue | Disposition | Why |
|---|---|---|
| Newly verified implementation defect | **None found in this gate** | Internal replay and existing source-rule checks did not establish a code change. The published arithmetic discrepancy is already handled correctly by the source routine. |
| Four classifications and phase offsets | **Model–reference difference** | Four source results differ from NASA; the comparison is bounded and relies on an unverified source-to-UT convention. |
| Cause of each classification difference | **Insufficient evidence** | Lunar longitude, pāta, latitude rule, source shadow and frame/time conventions are coupled; these cases do not uniquely apportion the error. |
| 1860 calendar conflict | **Insufficient evidence** | The printed elapsed-tithi input and printed day do not reproduce one another. |
| Historical frame and SS-to-UT | **Insufficient evidence** | No verified physical SS-to-J2000 frame or independent absolute time mapping was established. |
| Source implementation and prior error fixes | **Verified with limits** | The checked source identities and stage replay pass where indicated. Shared code and witness prevent treating them as independent astronomical certification. |

This closes the **audit gate**, not the physical discrepancies. A new investigation would require specific new evidence or a change in permitted model inputs; the current evidence does not justify another fitted correction.

## Reproduction

```sh
PYTHONPATH=optimized python benchmarks/ss-final-eclipse-acceptance.py --log /tmp/ss-final-eclipse-acceptance-new.jsonl
PYTHONPATH=optimized python -m unittest discover -s tests -p 'test_ss_final_eclipse_acceptance.py'
```

The logger records the strict and conditional 1860 replay and each source phase, geometry, minimum and classification. No Swiss data, observer location, external fitted source state, baseline change or SS constant change is used.
