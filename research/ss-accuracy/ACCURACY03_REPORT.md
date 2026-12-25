# SS-ACCURACY-03 — exact epoch, planetary stages, recovered eclipse workflows

25 December 2026. Parent: `d20031a0cc80840c705780f3fa5910943edf5fce`. Preserve `baseline/` tree `e22aa23b910a6e72c6b6ebe70f673619aebc8807` and `data/` tree `29b04d2b7715f3b015c598d2f387d9ecdaae6e53`. No V4 defaults, previous reference diagnostics, lunar/planetary parameters or benchmark artifacts changed. No bīja, historical fitting or performance optimization.

## Coverage and promotion gates

| Scope | Accuracy-02 | Accuracy-03 |
|---|---:|---:|
| Recovered formula groups | 125 | 125 |
| Exact declared arithmetic/discrete rules | 50 | 58 |
| Partial executable binding | 75 | 67 |
| No executable binding | 0 | 0 |
| R94 atomic rules accessible with explicitly declared dependencies | 35 | 40 |
| Formula groups with new binding/evidence | — | 38 |
| Fully certified chapters | 0 | 0 |

15 new source-scoped operations in `SS_SOURCE_RULES_V3`. Eight groups now supply exact declared arithmetic (variable epicycle, manda, sign, luminary correction, explicit latitude ratio and direction, ecliptic and signed true declination). Exact given supplied values is NOT exact astronomical state: the śīghra radical is approximated at 60 significant digits, physical location and time are underdetermined, source variants remain open. All 125 groups still require full textual/interpretive and applicable empirical certification. See [master ledger](MASTER_FORMULA_LEDGER.csv), [atomic rule ledger](MASTER_ATOMIC_RULE_LEDGER.csv) and [validation log](VALIDATION_03.log).

## 1. Chapter I — two internal epochs, three declared time coordinates

`epoch_rules.py` derives the end of Kṛta (1,953,720,000 years from creation) and start of Kali (1,955,880,000) from I.15–24,45–47 and the exact civil day ratio. Whole day counts are 713,613,337,713 and 714,402,296,627. I.29–44,53–58 gives the full mean phase laws, including slow apsides/nodes on the kalpa denominator. The mean bodies and śīghroccas are at Meṣa 0 at each epoch; Moon's apsis goes from 270° to 90°, its node stays 180°. All V4 initial phases are independently reproduced.

[Burgess/Whitney 1860, I.57–58](https://classicalastrologer.com/wp-content/uploads/2018/04/surya_siddhanta_english.pdf) explains that I.58 has an interpretive tension: the natural wording can suggest the remaining slow positions have whole signs, yet the given counts and commentary table require non-integral sign positions. We retain rate-derived phases, do not change Sanskrit, and match all eleven of the corrected slow-point values from that worked table exactly. Node advances there are expressed in the reverse direction.

| Named axis | Coordinate at Kali start |
|---|---|
| KALI_CIVIL_AHARGANA | 0 |
| ICRE_DECLARED_JD_TT_APPROX | 588465.5 |
| R94_NOMINAL_JD | 6355425127/10800 = 588465.5 − 2273/10800 |

The difference 2273/10800 day = 0.210462962963 day (5 h 3 m 4 s) follows the 75°46′ nominal meridian convention. The earlier sensitivity used the rounded 0.210500-day shift. V4 uses signed native day and nominal Julian calendar label, not an authoritative UT or TT clock. These named coordinates permit exact phase reproduction, not physical historical conversion.

### Ahargaṇa and worked 1860 example

[Raṅganātha Gūḍhārthaprakāśaka I.51.1](https://indike.org/pramana/in.astro.siddhanta.early.suryasiddhanta!ranganatha.1) explains the elapsed regular month enumeration and the one extra intercalation if actual occurrence is not yet represented by the mean integer quotient; no extra month is inferred. The new function exposes that explicit +1 alternative, mean calculation, residual fractions, and source midnight count. Weekday labels distinguish current vs completed and 30-/360-day blocks; they are not regional month/year labels.

Burgess/Whitney I.48–55, worked Jan 1 1860: 4960 elapsed Kali years, 9 months, 7 tithis. The mean quotient reproduces every intermediate stage, 714,404,108,572 creation ahargaṇa and 1,811,945 Kali days; current weekday Sunday and 39th year from Vijaya. The V4 nominal Julian-day-label difference agrees. The 1860 mean longitude table matches eight of nine entries within 2 arcseconds; lunar mean entry differs by −299.546 arcsec in the digitized table. The calculated lunar reading is 11 signs, 15°23′24.454″, retrieved uncorrected column 11 signs, 15°28′24″. Possible print/OCR or edition issue remains open. No bīja column is used. [Historical evidence](HISTORICAL_WORKED_03.json).

## 2. Chapter II — correction sequence and source arithmetic

[Raṅganātha commentary on II.43–45,47,51,56–58](https://indike.org/pramana/in.astro.siddhanta.early.suryasiddhanta!ranganatha.2) supports the half-śīghra, half-manda, full-manda from the original mean, then full-śīghra sequence. The sign is based on the apex-minus-planet anomaly. Reuse the existing exact tabular interpolation/inversion and ICRE literal motion function. The 60-digit square root is labeled an approximation; no hidden float conversion in the geometric stages. All intermediary jyā, circumference, bhujaphala, kotiphala, radical and equation fields are returned. For Sun/Moon the single manda correction is explicit.

II.47 deducts lunar apsis speed, while other slower apsidal speeds are neglected in the prescribed approximation. II.51 commentary identifies cosine of the second śīghra equation as a separate radius reading. Keep explicit `TRIJYA` and `COSINE_FINAL_SIGHRA` branches. Direction from traditional bhukti and literal commutation station thresholds remain independent of finite-difference velocity. The eight historical motion classes are not fabricated from a single threshold.

II.56–57: Mars/Jupiter/Saturn use the final śīghra correction on their nodes with the same sign; Mercury/Venus reverse the third manda correction and use śīghrocca instead of true longitude; Moon uses uncorrected node and trijyā. II.58 requires the ayanāṃśa-corrected ecliptic longitude and signed vikṣepa. The source approximation is not a full spherical rotation.

### Identical mean phase numerical comparison

512 deterministic native dates; compare at equal elapsed time, not physical UTC or TT. Pure tabular reference uses the declared table and tabular inverse; ICRE uses that table for forward sine and analytic inverse. The five-planet R94 standalone source uses the table for both. R94 integrated continuous luminaries are preserved distinctly.

| Graha | Pure tabular vs ICRE RMS (arcsec) |
|---|---:|
| Sun | 0.649 |
| Moon | 3.618 |
| Mercury | 37.858 |
| Venus | 56.331 |
| Mars | 52.489 |
| Jupiter | 8.309 |
| Saturn | 8.055 |

Same-table V4 match maximum 6.14e−10 arcsec over 3,584 comparisons. R94 standalone using same mean inputs maximum 8.19e−10 arcsec over 2,560 comparisons. The ICRE differences are mathematical convention, not observational errors. A separate historical Mercury first śīghra example (II.39–42, same historical inputs) yields −21.1977998°, compared to printed −21°12′, a 7.9206 arcsecond difference. Published intermediate integer rounding not imposed on the high precision branch. [Profile comparison](PROFILE_COMPARISON_03.json).

## 3. Chapters IV–VI — restored atomic dependencies and composed workflows

R94's `SS_RECEIVED_CONTINUOUS` original luminary manda, phase law, ayana and finite-difference rates are now available through a deliberately small core adapter. The original R92/R93 eclipse modules are reused with relative import changes only; `disks` is an exact extracted function and constants from R94 `ss_geometry.py`. Do not combine ICRE inverse sine or V4 longitude with R94 observer defaults. Require caller-declared R94 nominal JD and observer. A local-offset, bounded root provider avoids subtraction of large absolute float dates. Quarter-day samples are checked for monotonicity, never advertised as proof of exhaustive grazing coverage.

| Restored rule | Required dependency |
|---|---|
| SS-E11 | Explicit source latitude callback (linear daily motions or R94 continuous luminaries) |
| SS-E14 | Same latitude provider for inverse raw obscuration |
| SS-P08 | Geocentric true new-moon root and R94 nominal observer |
| SS-P12 | Same R94 core/observer and side-specific contact interpolation |
| SS-P13 | Same R94 core/observer, total contact dependency |

The two composed R93/R94 source pipelines retain their original contact, magnitude, valana, IV.26 scale, VI path, historical visibility and colour rules, and optional phase/inverse samples. Actual visibility/colour and physical timing are UNKNOWN. No unsupported eclipse completeness claim. Old R94 scalar route still rejects callbacks lacking explicit dependencies; V3 is the new safe explicit route.

Archive replay: 516 nominal dates, 8,772 scalar comparisons, zero difference (phase, longitude, speed, ayana). All five callback outputs identical, plus solar and lunar source pipeline objects identical when the same roots are passed to each. Independent archived root difference 0.000135693 and 0.000007805 seconds respectively (numeric source root agreement, not observational eclipse timing). The archive import used a no-JIT shim only if numba absent and did not call physical or compiled paths. [Archive parity](ARCHIVE_PARITY_03.json).

## 4. All 67 originally unlinked verses reviewed

[Unlinked review register](UNLINKED_VERSE_REVIEW_03.csv) keeps the original unlinked verse IDs intact. It distinguishes 7 supplemental computational/structural source links, 19 contextual links to existing groups, 41 narrative/ritual/cosmological passages with no new standalone formula identified. VII.20–23 previously lacked links; new explicit appearance predicates retain brightness, faintness, power and positional descriptors. Venus is identified as a textual usual tendency, not a guaranteed winner; thresholds, priority and ambiguous appearance are not invented. XII.25,30–31 covers twelve signs, 27 nakṣatras and the source sphere order. Master formula ledger has separate supplemental references without modifying raw source formula IDs. All 500 Sanskrit verses remain intact. The prior 189 normalized text agreements and 311 unresolved text readings stay unchanged; this is contextual triage, not critical recension authentication.

## 5. Reproduce and remaining gates

```bash
bash run_accuracy_checks.sh
python research/ss-accuracy/accuracy03_historical.py
python research/ss-accuracy/accuracy03_profile_comparison.py
python research/ss-accuracy/accuracy03_archive_parity.py /path/to/retrieved_ss_sources
python research/ss-accuracy/archive_parity.py /path/to/retrieved_ss_sources
python research/ss-accuracy/accuracy03_update_ledger.py
```

Source accuracy request example:
```json
{"mode":"source_accuracy","profile":"SS_SOURCE_RULES_V3","operation":"planet_trace","arguments":{"value":"1811945","axis":"KALI_CIVIL_AHARGANA","body":"MERCURY","witness":"ICRE_DECLARED","motion_radius":"TRIJYA"}}
```

The exact arithmetic JSON represents fractions as numerator/denominator. Existing default profile, retained archives and frozen baseline are unchanged. Remaining: 67 partially bound groups, textual adjudication of 311 readings, definitive historical time-scale alignment, exact historical intermediate rounding, station thresholds, physical event accuracy, visibility and projection context. The textual authentication of every formula remains open; no full chapter certification.
