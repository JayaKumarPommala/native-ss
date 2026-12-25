# SS-ACCURACY-02 — executable coverage and commentary reconstruction

25 December 2026 · Accuracy phase, no performance optimization. Parent: `71d0b996145e27f88b78f2afdf220fa19c9affa8`. Baseline tree `e22aa23b910a6e72c6b6ebe70f673619aebc8807`; archived data tree `29b04d2b7715f3b015c598d2f387d9ecdaae6e53`. Both preserved. No V4 defaults, constraints, timing evidence or source constants replaced.

## Master coverage

All 35 formerly unbound/candidate formula groups now have tested source-scoped executable components under `SS_SOURCE_RULES_V2`. 23 support declared arithmetic/discrete taxonomy, 12 partial components; together with previous bindings this yields 50 exact-declared groups and 75 partial groups, zero unbound. **No full formula or chapter certification:** an executable portion is not authentication of every linked verse, a complete event workflow or independent astronomical validity. The original descriptions and source-status columns remain available. The new profile contains 36 operations including the commentary sine recurrence. [Master ledger](MASTER_FORMULA_LEDGER.csv), [source decision register](SOURCE_RULE_DECISION_LEDGER.csv), [chapter status](CHAPTER_STATUS.csv), [validation log](VALIDATION_02.log).

### Text review

The same 500 verse corpus is retained in IAST and display Devanagari. Prior normalization mislabeled GRETIL's `e/o +a` markup as retained initial `a`, even where the IAST archive represents elision by avagraha. Reconcile only those contexts and separately compare anusvāra against the corresponding homorganic nasal directly before a stop. This adds 33 avagraha-equivalent and 11 combined/nasal-equivalent readings, raising normalized agreements from 145 to 189. 309 other differences and 2 numbering conflicts remain in [TEXT_REVIEW_QUEUE.csv](TEXT_REVIEW_QUEUE.csv), including edit-block shape and witness locators, without copying the other e-text into the repository. Prior classification is retained for every verse. Equivalence under normalization is not critical authentication; no raw Sanskrit reading changed. All 14 chapter readers retain every verse. See [master summary](LEDGER_SUMMARY.json).

## Commentary-based corrections and distinctions

The historical digitized Gūḍhārthaprakāśaka is available from [Pramāṇa, attributed to the 1871 Calcutta printing](https://indike.org/pramana/in.astro.siddhanta.early.suryasiddhanta!ranganatha). Its commentary passages are separate from the GRETIL verse witness. It is described as partially digitized; the linked quotations are not assumed to be a third independent Sanskrit transmission. The [1859 Hall volume catalog and preview](https://books.google.com/books/about/The_Surya_Siddhanta_an_ancient_system_of.html?id=__w9AAAAcAAJ) were located; its facsimile download was inaccessible, so no image-level transcription or full manuscript authentication is claimed. Interpretive checks also use the 1860 Burgess/Whitney translation in the [scanned historical translation](https://classicalastrologer.com/wp-content/uploads/2018/04/surya_siddhanta_english.pdf). Page numbering below is the historical translation's chapter/verse or Pramāṇa commentary passage, not unverifiable print-image folios.

1. **II.15–16, jyā recurrence.** [Raṅganātha, 2.16](https://indike.org/pramana/in.astro.siddhanta.early.suryasiddhanta!ranganatha.2) gives 225, 449, 671, 890, 1105 as worked entries, specifies rounding half-up except seven cited Brahmasiddhānta indices (6, 7, 12, 15, 17, 20, 21), and obtains radius 3438. With `J[0]=0, J[1]=225, D[1]=225`, subtract the rounded `J[i]/225` from `D[i]` to produce `D[i+1]`, then add to `J[i]`. At exceptions truncate. Exact integer recurrence reproduces all 24 recovered nonzero ICRE/R94 values. At indices 18 and 22 the generated 3177/3409 differ from the V4/GRETIL number-word readings 3179/3401 respectively. Numerical disagreement is source-method/edition-sensitive, not grounds for silent correction. [Full trace](SINE_RECURRENCE_02.json). Earlier unrounded recurrence stays available, and no tables were edited.
2. **III.11–12, sign of observed ayanāṃśa.** [Raṅganātha 3.11](https://indike.org/pramana/in.astro.siddhanta.early.suryasiddhanta!ranganatha.3) and Burgess both specify eastward when computed Sun is less than the shadow-derived Sun, westward conversely. Implement signed observed minus calculated angle and explicit direction; require like units, source frame and context rather than infer an epoch.
3. **VII.13–14, planetary diameters.** [Raṅganātha 7.14](https://indike.org/pramana/in.astro.siddhanta.early.suryasiddhanta!ranganatha.7) explicitly separates the traditional third/manda plus fourth/śīghra hypotenuses from newer trijyā plus fourth interpretation. Both use 2R times the lunar-orbit-equivalent diameter divided by the chosen sum and then by fifteen; both are source apparent scale, not physical diameters. Third hypotenuse must be supplied; never synthesize it from another model.
4. **XI.20, third vyatīpāta.** [Raṅganātha 11.20](https://indike.org/pramana/in.astro.siddhanta.early.suryasiddhanta!ranganatha.11) clarifies the interval after sixteen and through seventeen, using ayanāṃśa-corrected Sun/Moon. Use [16×800,17×800) arcmin with explicit source frame, retaining the literal end-boundary for diagnostics, not just an instantaneous flag. XI.21 commentary separately records the fourth/first pāda and an alternative two-ghaṭikā reading. The time alternative requires actual elapsed time from an identified boundary; never substitute a fixed angle assuming constant Moon speed.
5. **XIV.8–10, solar calendar.** [Raṅganātha 14.8](https://indike.org/pramana/in.astro.siddhanta.early.suryasiddhanta!ranganatha.14) explains Viṣṇupadī as the first ingress after each viṣuvat/ayana, giving exact source zodiac points 30°,120°,210°,300°. Named Makara/Karka ayanas and two-sign seasons remain source-zodiac classifications, not observed tropical solstice dates. XIV.17 explicitly names Jupiter's year according to the Moon's asterism on the day of Jupiter's heliacal phenomenon; keep the optional Jupiter-asterism diagnostic (Burgess), not a forced conflation. The detection of the event is separate. XIV.16 gives the 2/3 asterism grouping, not modern lunar-month ownership.
6. **XII.80,89, stellar orbit.** 60× rounded solar orbit 4,331,500 gives 259,890,000 yojanas; the exact revolution-derived solar orbit is 4,331,500.2 and its 60× counterpart 259,890,012. Report both instead of confusing rounding error with physical orbit or adjusting constants.
7. **III.41–42 and X.10–15, diagrams.** The source three-point circular construction is implemented exactly (including collinear/half-disc degeneracies). A circle is not generally the real ground shadow track or physical lunar terminator. The crescent API requires supplied illuminated/dark width, and does not manufacture a complete horn-elevation solution.

## Precision and tests

Parameters remain explicit. The code returns Fraction numerator/denominator values, not rounded intermediate floats. Irrational geometry returns rational radicands and labeled 51-digit Decimal approximations. The inverse solar manda is intentionally tested against the original adopted ICRE float64 tabular implementation rather than rewritten with a different sine table; 2,160 inverse→forward round trips produce a maximum inverse error of 5.684341886080802e-14 degree. This indicates numerical inversion fidelity, not observational accuracy. Independent spherical identity checks and circle constructions are tested, all 36 endpoints exercised, including signs, boundaries, invalid inputs and alternative readings. `SINE_RECURRENCE_02.json` contains exact calculation trace; no physical model fit.

Run: `bash run_accuracy_checks.sh`. Example request to `optimized/solver_v4.py`:

```json
{"mode":"source_accuracy","profile":"SS_SOURCE_RULES_V2","operation":"sine_recursion_commentary","arguments":{}}
```

[Controlled sensitivity](ACCURACY02_SENSITIVITY.json) isolates two factors over the same archived 82,890 daily reference epochs: using reconstructed jyā values only (sine/inverse) and using the archived approximate ICRE JD origin only, within a V4 diagnostic subclass. Neither is the full ICRE/R94 profile; neither is a promoted model, a new ephemeris, or a fit. Earlier [reference evidence](REFERENCE_DIAGNOSTICS.json) remains unchanged.


| Body | Table-only RMS change (°) | Origin-only RMS change (°) | Existing RMS reference residual (°) |
|---|---:|---:|---:|
| Sun | 0.000849 | 0.207542 | 0.263445 |
| Moon | 0.002003 | 2.778900 | 1.416761 |
| Mercury | 0.007679 | 0.276683 | 2.758455 |
| Venus | 0.017080 | 0.228982 | 5.882898 |
| Mars | 0.013818 | 0.125716 | 1.936814 |
| Jupiter | 0.005014 | 0.032422 | 4.334352 |
| Saturn | 0.004060 | 0.017252 | 5.258789 |

The declared origin shift is 0.210500 day. The table-only change is small relative to existing residuals, especially for Venus, Jupiter and Saturn. The epoch-origin shift has a much larger lunar effect; its physical validity remains unadjudicated.

## Remaining closure gates

311 readings still require review; 189 matches are still not independent manuscript certification. 75 groups have only partial implementation, and even the 50 exact declared arithmetic/discrete groups require complete textual/source-context and accuracy audit. Source dependencies still include R94 rule callbacks, epoch conventions, complete full-event workflows, physical visibility, historical time-scale and independent observational/modern comparator reconciliation. The 67 verses that have no formula-group link are retained for contextual review. No claim that the 125 groups exhaust every atomic rule. Do not introduce modern formula replacements, fitted phase corrections or performance tuning before source validation.
