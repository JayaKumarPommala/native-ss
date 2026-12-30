# Burgess 1860 lunar eclipse: ordered source replay and NASA 2026 rerun

## Status and first mismatch

**The 1860 calendar input conflict and the 2026 eclipse discrepancies remain open.** Burgess's appendix states 4,960 elapsed Kali years, 10 months, 14 tithis and a Kali ahargaṇa of 1,811,981. Applying the existing SS I.48–51 integer arithmetic to those exact elapsed-tithi inputs gives **1,811,982**. This is the first disagreement; no supported evidence establishes that a blanket one-day change to the calendar algorithm would be correct.

The source model evaluated at Burgess's *printed Washington mean midnight*, using his `.42453` sidereal-day meridian fraction, has 13 completed tithis. The calendar arithmetic for 13 gives 1,811,981. This is a **case-specific boundary diagnostic**, not proof of why Burgess printed 14, a general rule to subtract a tithi, or an independent observation. His paper explicitly states 14 and both values are preserved.

The new opt-in `burgess_1860_replay` is **strict by default**: it returns `BLOCKED_CALENDAR_CONFLICT` and performs no downstream replay when those inputs disagree. The explicit `boundary='PRINTED_DAY'` choice continues from the independently printed ahargaṇa and labels all downstream output conditional. This fixes the handling of the inconsistency; it does **not** fix the historically unresolved source or silently change the calendar, epoch, baseline or SS constants. NASA does not initialize either replay.

Burgess's worked example is a historical commentator's own connection of the SS rules. He says he used no bīja and acknowledges that his arrangement might differ from a traditional calculator. It is not a fresh collation of manuscripts, a historically independent validation of Kali 0 or a modern measured event. See the [1860 journal appendix](https://upload.wikimedia.org/wikipedia/commons/a/a3/Journal_Of_The_American_Oriental_Society_Vol._6_%28IA_in.ernet.dli.2015.55129%29.pdf#page=173), pp. 433–448, and [SS IV with Burgess translation](https://indike.org/pramana/in.astro.siddhanta.early.suryasiddhanta.4).

## Step-by-step results, conditional on the printed day

The tool stores 34 quantity-level comparisons with their units, declared tolerances and statuses in `SS_BURGESS_1860_NASA_2026_REPLAY.json`. Tolerances reflect a **working comparison** to rounded published figures, not independent accuracy certification. Only stages V, IX and X replay selected printed intermediate inputs rather than reconstructing the entire observer/time/visualization pipeline.

| Burgess stage | Published reading / procedure | Source replay | Status |
|---|---|---|---|
| I. Ahargaṇa | 1,811,981; 14 elapsed tithis | Literal 14 gives 1,811,982; computed Washington-midnight tithi is 13 | **Conflict; strict replay stops** |
| II. Mean positions | Ujjain, then Washington correction; Sun 9s23°42′03″, Moon 3s15°19′02″, lunar apsis 10s13°45′51″ | Corresponding values within 3″; lunar node also checked | Pass, conditional on printed day |
| III. True positions and motion | Sun 9s25°00′, Moon 3s12°54′; sidereal daily motions 60′48″ and 849′33″ | Both longitudes and motions within stated comparison tolerances | Pass |
| IV. Opposition | 55 ghaṭī 3 vināḍī after mean midnight | 55.05626 sidereal ghaṭī | Pass; numerical precision is not observation accuracy |
| V. Local time | 37 ghaṭī 31 vināḍī after sunrise; ascensional difference 819 prāṇa | Printed-component arithmetic reproduces 37:31; source cara gives about 817.91 prāṇa | Conditional: printed declination, shadow and timing inputs supplied |
| VI. Diameters | Corrected Sun about 6702.81 yojana; Moon 34′41″; umbra 90′30″ | About 6702.63; 34.687′; 90.503′ | Pass |
| VII. Pāta, latitude, obscuration | Pāta 9s22°27′19″, latitude 16′25″ south; obscuration 46′12″ | Latitude −16.389′; obscuration 46.213′; total at opposition | Pass within declared tolerance |
| VIII. Contact durations | External half-durations about 4:39:2 and 4:26:3 ghaṭī; printed inner half-durations 1:42:3 and 1:29:4 | External values agree within working tolerance; iterated inner values about 1.809 and 1.600 ghaṭī | **Printed square is arithmetically inconsistent**; using 724 closely reconstructs the printed one-pass results |
| IX. Valana | Middle −0.50, first +10.03, last −11.93 aṅgula | About −0.498, +10.026, −11.944 | Conditional: Burgess's printed corrected hour angles and longitudes supplied |
| X. Projection scale | About 3.7 arcminutes/aṅgula | 3.70059 | Conditional: printed half-day and altitude inputs supplied |

Visual collation of the 1935 reprint confirms that the table prints `724` as the square of `27′55″`. Its correct square is **779.3403 square arcminutes**. Reconstructing the subsequent calculation with the printed 724 and the two printed contact latitudes reproduces the printed inner half-times within about 3.5 seconds of sidereal time. Thus the square explains the inner-duration discrepancy; it is not necessary to change the engine formula to match the mistaken printed value. See [visual collation and node trace](SS_BURGESS_1860_VISUAL_COLLATION_2026.md). Burgess stops after one correction, whereas the engine iterates. The 1860 journal page image has not been independently collated.

Burgess explicitly says his uncorrected source calculation gives a **total** eclipse whereas the actual 1860 eclipse was **partial**, and attributes much of the disagreement in his historical comparison to the Moon's node and latitude. This is Burgess's report, not a new independent observation. [Appendix discussion and printed node/latitude](https://upload.wikimedia.org/wikipedia/commons/a/a3/Journal_Of_The_American_Oriental_Society_Vol._6_%28IA_in.ernet.dli.2015.55129%29.pdf#page=180). He discusses a bīja; it is **not applied here**.

## NASA 2026 rerun

The four NASA-listed 2026 eclipses were rerun with the unchanged native source, the selected jyā latitude and manda witness. NASA's [2026 catalog](https://eclipse.gsfc.nasa.gov/OH/OH2026.html) is a source of model predictions, not measured contact times. Source JD labels are nominal and compared to UT by convention.

| Date | NASA prediction | Source rerun |
|---|---|---|
| February 17 solar | Annular | Necessary envelope `NOT_EXCLUDED`; no global classification |
| March 3 lunar | Total | Total; source inner contacts 10:29:08–12:07:32 nominal |
| August 12 solar | Total | Necessary envelope `NOT_EXCLUDED`; no global classification |
| August 28 lunar | Partial | **Total**; source inner contacts 02:33:37–04:11:25 nominal |

A solar necessary envelope does not prove that an eclipse occurs or determine its type; the March and September solar false-positive question is not resolved by these bounds. NASA's lunar and source shadow conventions and frames are not assumed identical. The March source totality duration and August false totality remain open.

## Reproduce

```sh
PYTHONPATH=optimized python benchmarks/ss-burgess-1860-nasa-2026.py \
  --log /tmp/ss-burgess-1860-nasa-2026.jsonl > /tmp/ss-burgess-1860-nasa-2026.json
PYTHONPATH=optimized python -m unittest discover -s tests -p 'test_ss_burgess_1860_replay.py'
```

The JSONL file must not already exist; detailed logs contain source dates and calculated positions. Strict replay is exposed via `SS_SOURCE_RULES_V3` operation `burgess_1860_replay`; the explicit conditional option is `{"boundary":"PRINTED_DAY"}`. `SS_BURGESS_1860_NASA_2026_REPLAY.json` records both modes, all comparisons and all four NASA-reference rows. No source constants, baseline, epoch or 2026 observer location were changed.
