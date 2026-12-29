# SS Sun–Moon phase, seasons and nodal recurrence, 2021–2026

## Scope

This audit uses the existing Sūrya Siddhānta R94 source counts and Sun/Moon manda rules, with the continuous baseline and the explicitly selected `UNVE_R94_DECLARED` jyā option evaluated separately. The user-supplied Āryabhaṭīya figures are treated as a separate model and are not substituted into SS. Swiss Ephemeris is only a calculated reference; no source constant, phase or tolerance is fitted. SS `R94_NOMINAL_JD` labels are compared to Swiss UT as a declared model convention, not a proof that the clocks or reference planes are historically identical. No star identities or observer locations are used.

The 148 SS roots are 74 new and 74 full moons from 2021 through 2026. Each is paired with a Swiss geocentric true-position root of the same phase within one day. Swiss ephemeris files are required and silent backend fallback is rejected. The exported `SS_PHASE_SEASONS_2021_2026.json` records both models, both roots, signed errors, source phase terms and latitude; the two runs use exactly the same source constants. Reproduce with `PYTHONPATH=optimized python benchmarks/ss-phase-seasons-2021-2026.py --ephe-path /path/to/swiss/files`.

## Six and twelve lunations

SS uses 53,433,336 synodic revolutions and **1,577,917,828** civil days per mahāyuga, giving 12.1907494919°/day. The supplied 1,577,917,500-day denominator and 12.190752°/day belong to the separate input calculation; do not transfer them to SS.

| SS mean interval | Days | Mean Sun advance | Mean Sun–node axis advance modulo 180° |
| --- | ---: | ---: | ---: |
| 6 lunations | 177.183528 | 174.632555° | +4.020591° |
| 12 lunations | 354.367055 | 349.265110° | +8.041182° |

The six-month interval is a mean: successive true conjunctions need not be exactly this long. The quantity reduced modulo 180° is an **unoriented nodal axis**, not the directed ascending-node longitude. An axis moving by +8° does not automatically move every event closer to it; position and side of the axis matter.

In these four explicitly selected historical eclipse pairs the distance does decrease, but that is not a universal rule:

| Pair | Distance to SS mean nodal axis at first / second full moon |
| --- | ---: |
| May 2021 / May 2022 | 11.17° / 2.78° |
| November 2021 / November 2022 | 7.53° / 0.25° |
| March 2025 / March 2026 | 9.87° / 1.97° |
| September 2025 / August 2026 | 5.51° / 2.55° |

These are selected examples, not an exhaustive historical test or evidence of a year-independent recurrence in a fixed season.

## Ayana, ṛtu and longitude conventions

[SS XIV.9](https://vishvasa.github.io/jyotiSham/observation/history/hindu/sUrya-siddhAntaH/sarva-prastutiH/14/) describes six solar months from Makara and six from Karka. XIV.10 discusses the seasons. The user-supplied Bhāskara/Āryabhaṭīya table is useful as a **hypothesis for classification**, not as an SS source or proof that its numerical longitudes can be directly substituted here.

For auditability the JSON retains two different bins: `raw_solar_sign_bin` is the six 60° sectors starting at 270° applied directly to the R94 corrected source Sun; `ritu` applies the same bins after the existing R94 eclipse pipeline's `Sun + ayana` convention. These are model conventions, not independently authenticated historical season boundaries. They can disagree: on 26 May 2021 the raw Sun is 41.11° (Grīṣma bin), while `Sun + ayana` is 18.28° (Vasanta bin). Without adjudicating ayana sign, longitude zero and seasonal meaning, do not label the raw bin an observed physical season or combine it with a tropical reference.

Grouping the 148 **continuous-baseline** events by the inherited `Sun + ayana` convention:

| SS model bin | Count | SS early | SS late | Mean SS − Swiss phase time | Range |
| --- | ---: | ---: | ---: | ---: | ---: |
| Uttarāyaṇa | 75 | 43 | 32 | −18.12 min | −112.07 to +59.36 min |
| Dakṣiṇāyana | 73 | 42 | 31 | −22.24 min | −117.77 to +61.94 min |

Across all 148, the mean is −20.15 min, median −11.78 min, and mean absolute error 43.43 min; 85 are early and 63 late. The jyā-manda run produces 85 early / 63 late and a mean of −20.14 min. The user's reported 148/148 early and approximately −219 min were produced in a different Āryabhaṭīya audit; **they do not reproduce in this SS workflow**. A diagnostic conversion of an assumed 1.869° offset at the SS mean relative rate would be about 221 minutes, but no 1.869° SS offset was established by these data. One short six-year selection cannot prove a unique epoch or accumulated rate error.

## Eight eclipse dates: source and reference

NASA classifications below are **catalogue predictions**, not measured contacts. The SS labels are geocentric planar umbral overlap *at its own full-moon instant*; they are not a complete eclipse search, best-separation classification or local visibility. They are not the user's Āryabhaṭīya classifications.

| Date | SS raw Sun bin | NASA catalogue | SS overlap at opposition | SS − Swiss full moon |
| --- | --- | --- | --- | ---: |
| 2021-05-26 | Grīṣma | Total | Partial/contained | +42.43 min |
| 2021-11-19 | Hemanta | Partial | Partial/contained | −95.71 min |
| 2022-05-16 | Grīṣma | Total | Total | +27.94 min |
| 2022-11-08 | Śarad | Total | Total | −53.98 min |
| 2025-03-14 | Śiśira | Total | Partial/contained | −70.60 min |
| 2025-09-07 | Varṣā | Total | Partial/contained | +1.98 min |
| 2026-03-03 | Śiśira | Total | Total | −20.50 min |
| 2026-08-28 | Varṣā | Partial | Total | −55.90 min |

References: [NASA 2021](https://eclipse.gsfc.nasa.gov/OH/OH2021.html), [2022](https://eclipse.gsfc.nasa.gov/OH/OH2022.html), [2025](https://eclipse.gsfc.nasa.gov/OH/OH2025.html), [2026](https://eclipse.gsfc.nasa.gov/OH/OH2026.html). Because the models' opposition times differ, comparing lunar latitude at each SS root is a same-instant diagnostic, not a fitted observation or independent measurement. The known 2026 contact discrepancies remain open.

## Interpretation

The useful shared concept is the relationship between the Sun–node axis and a sequence of lunar phases. The six-year SS results do not support a universal phase lead or isolate a single cause as accumulated mean-motion drift. Mean counts, epoch and the two manda terms remain separate components in the data; SS/Swiss model and time-axis differences remain possible contributors. The near-zero residual near 499 CE mentioned in the input is about a separate model and was not independently tested or assumed here. No constants were altered, no epoch was reinitialized and no eclipse discrepancy is claimed resolved.
