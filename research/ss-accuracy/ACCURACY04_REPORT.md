# SS-ACCURACY-04 — SS-only source path and chapter audit

25 December 2026. Parent `5c3c15e25396930c6a8870222b19b868c30d1ba7`.

## Scope and acceptance

Source construction is restricted to the received Sūrya Siddhānta, its textual witnesses and Raṅganātha's Gūḍhārthaprakāśaka, with the 1860 Burgess/Whitney translation as an interpretive witness. No ICRE code, fitted parameters, bīja, physical ephemeris, or comparative ICRE numerical experiment was used for the new profile. Prior code and records remain archived and the old API is retained for reproducibility. The baseline and archived data Git trees remain identical. No optimization or new timing claim.

| Measure | Accuracy-03 | Accuracy-04 |
|---|---:|---:|
| Chapters | 14 | 14 |
| Sanskrit verses (unchanged) | 500 | 500 |
| Formula groups | 125 | 125 |
| Exact declared arithmetic/discrete groups | 58 | 72 |
| Partial executable bindings | 67 | 53 |
| Formula groups with a named SS-only V4 binding | — | 125 |
| Fully authenticated formula groups / chapters | 0 | 0 |

The V4 registry contains **108 named operations**, inclusive of carried-forward SS scalar and separately declared R94 SS eclipse operators. Operations are not unique formulas: many groups share a procedure. The 125-row [SS-only binding audit](SS_ONLY_BINDING_AUDIT_04.csv) explicitly maps each group and distinguishes exact declared arithmetic from a partial reconstruction. The 67 previously partial groups were mapped/reviewed; 14 moved to exact declared arithmetic, not observational certification. Earlier executable bindings are preserved in `accuracy04_archived_binding` and are not active V4 dependencies.

### Source witnesses and implementation

- [Received SS, Burgess/Whitney 1860](https://classicalastrologer.com/wp-content/uploads/2018/04/surya_siddhanta_english.pdf).
- [GRETIL edition-identified Sanskrit](https://gretil.sub.uni-goettingen.de/gretil/corpustei/transformations/html/sa_sUryasiddhAnta.htm).
- [Raṅganātha, II](https://indike.org/pramana/in.astro.siddhanta.early.suryasiddhanta!ranganatha.2): II.12–13, II.15–16, II.47–55; [III](https://indike.org/pramana/in.astro.siddhanta.early.suryasiddhanta!ranganatha.3): III.9–11, III.35–39; [VII](https://indike.org/pramana/in.astro.siddhanta.early.suryasiddhanta!ranganatha.7): VII.2,6–10; [IX](https://indike.org/pramana/in.astro.siddhanta.early.suryasiddhanta!ranganatha.9): IX.4–18; [XI](https://indike.org/pramana/in.astro.siddhanta.early.suryasiddhanta!ranganatha.11): XI.1–2,6–8,14–15,19. Partly digitized attributed commentary, not an image-level critical edition.
- Received text cross-checks: [II](https://www.swaveda.com/texts/surya-siddhanta/2/), [III](https://www.swaveda.com/texts/surya-siddhanta/3/), [VII](https://www.swaveda.com/texts/surya-siddhanta/7/), [VIII](https://www.swaveda.com/texts/surya-siddhanta/8/), [IX](https://www.swaveda.com/texts/surya-siddhanta/9/), [X](https://www.swaveda.com/texts/surya-siddhanta/10/), [XIV](https://www.swaveda.com/texts/surya-siddhanta/14/). These digitizations are not independent manuscripts.

## Source decisions

1. **II.12–14,52–55:** eight named motions (vakrā, ativakrā, vikalā, mandā, mandatarā, samā, śīghratarā, śīghrā); five direct classes and three historically grouped retrograde/transverse forms in Raṅganātha II.13. The sources consulted do not establish eight numerical speed intervals. No invented ratio thresholds. Entry and exit in fourth śīghra commutation are respectively Mars 164/196°, Mercury 144/216°, Jupiter 130/230°, Venus 163/197°, Saturn 115/245°. Literal interval [entry,exit) keeps the exit from II.54 distinct from zero-bhukti and from physical station calculations. V3 historic inclusive predicate unchanged.
2. **III.9–10:** explicitly signed triangular libration of 600 cycles per mahāyuga, amplitude 27°. Both initial correction directions selectable; no modern precession. Raṅganātha describes westward and eastward displacement, plus observational sign check in III.11; the numerical sign applied to a longitude is explicitly declared.
3. **II.60–63 / III.42–49:** tabular cara from earth-sine and day-radius, exact stated Laṅkā 1670/1795/1935 prāṇa values (not a recomputed modern obliquity). Local rising table sum 21600; lagna and madhyalagna use piecewise inversion. Invalid ordinary horizon geometry remains unknown or polar-limit classified. Gnomon, altitude and equal-shadow circle components have explicitly supplied inputs; radicals retain squared length or 60-digit approximation.
4. **VII.2–6,7–12 / VIII.14–15:** exact signed local conjunction quotient and signed latitude separation; both direct, both retrograde, mixed direction and longitude wrap tested. Equal rate / antipodal branch returns unknown. A separate bounded numerical conjunction scan refines tabular longitude equality; unsampled grazing not certified. Ākṣa dṛkkarma uses meridian distance and half-day/night; āyana product is in arcseconds, converted to arcminutes. The stellar operation receives apparent planet longitude and polar star longitude with star rate zero. It does not identify a star from a modern catalogue.
5. **VIII.1–12,20–21:** 28 junction stars plus 7 other named stars transcribed from the source's number words and special portions (Uttarāṣāḍhā, Abhijit, Śravaṇa, Śraviṣṭhā). Values are polar longitude/latitude as defined in this chapter, not physical ecliptic coordinates. VIII.16–19 and the actual cart geometry of VIII.13 remain open.
6. **IX.2–18 / X.1:** source threshold table: Mars 17, Jupiter 11, Saturn 15 degrees of time; Mercury 12 retrograde / 14 faster than Sun; Venus 8 / 10; Moon 12. All 28 junction stars and three separately named stars in IX.12–15 have threshold entries. IX.18's six never-lost assertions returned separately, not used to override the numerical comparison. IX.2–3 intermediate inner-planet speed case is not forced into a historical category. Sunrise or sunset positions, apparent longitude, and rising table are explicit. Time difference / relative time rate yields a linear estimate. Actual visibility always UNKNOWN, no atmospheric assumptions.
7. **X.2–9:** constant-bhukti sunset offset iteration, bright/dark drawing width and horn triangle given the prescribed noon geometry. Not a physical illumination model or an observed rise/set time.
8. **XI.1–2,6–15,19:** reused the bounded R94 SS signed-root search only; supplied pure tabular declinations with signed lunar latitude, no spherical branch. Vaidhṛti is near full sum and same direction of ayana; Vyatīpāta near half sum and opposite direction, with primary sign relationships. Raṅganātha also discusses difference-based equalities and secondary near-equator cases; the scan is not exhaustive for all such readings. Caller declares the branch and near-equator screening windows (not numerical constants stated in SS); both families sampled. XI.14–15 uses relative longitudinal bhukti, **not** difference of declination derivatives. Raṅganātha explicitly qualifies the approximation. Native ahargaṇa coordinate, not JD/UT/TT.
9. **XIII/XIV:** source armillary day-circle subset and nine mean time measures; mechanical construction details withheld/not quantified by the text remain open. No invented instruments or modern unit conversion.

## Verification

`bash run_ss_only_checks.sh` runs baseline versus optimized SS correctness tests and recovered SS IV–VI component fixtures, plus V4 source-only tests. Legacy ICRE regression tests intentionally excluded from this iteration. A fresh subprocess tests the V4 planetary path and asserts no ICRE astronomy module was imported. The previous Burgess worked day-count evidence (`HISTORICAL_WORKED_03.json`) is retained; no new observational event is certified in this iteration.

Source-only request example:
```json
{"mode":"source_accuracy","profile":"SS_SOURCE_RULES_V4","operation":"planet_state","arguments":{"elapsed_days":1811945,"body":"MERCURY","witness":"RANGANATHA_RECURRENCE","motion_radius":"TRIJYA"}}
```

Use `GRETIL_NUMBER_WORDS` or `RANGANATHA_RECURRENCE`; the two jyā variants are explicit. V4's tabular route is on Kali civil ahargaṇa. The recovered continuous SS IV–VI workflow (`r94_eclipse_pipeline`, `r94_atomic_rule`, `r94_parallax_rule`, `r94_duration_rule`, `r94_syzygies`) remains distinct, and requires its original explicit nominal axis and observer where applicable. It does not use tabular V4 states. See [Accuracy-03](ACCURACY03_REPORT.md) for original SS eclipse replay and dependency evidence.

## Remaining gates

The 500 verse records and 189 normalized textual agreements/311 unresolved readings remain unmodified. This iteration adds procedure-level interpretation and source bindings, not critical manuscript-level authentication. The 53 partial groups are not closed: notably the eight motion subclass boundaries, complete historical rounding, physical observer geometry, heliacal visibility, star identification and precise eclipse/event accuracy. Every group remains open for critical source and applicable accuracy certification. The previous historical worked arithmetic is not independent astronomical validation. Source-only implementation coverage is distinct from completion of all source formulas and physical verification.
