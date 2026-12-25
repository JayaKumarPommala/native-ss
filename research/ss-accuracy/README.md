# Master source, formula and accuracy ledger

**Current iteration: [SS-ACCURACY-03](ACCURACY03_REPORT.md).** 58 exact declared groups, 67 partial groups, 0 groups without executable binding; 40/40 R94 atomic rules accessible with explicit dependencies; 189 normalized text agreements and 311 unresolved readings. All 67 originally unlinked verses reviewed in a separate context register. No full certification. Below is the archived Accuracy-01 narrative; linked live machine ledgers reflect Accuracy-03.

**Precision and source fidelity phase (25 December 2026).** Additive to OPT-04. Frozen `baseline/` and `data/`, default V4 computation, constants and previous benchmarks are not modified. No observational fit or performance tuning is performed in this phase.

## Source coverage and certification

- [Master verse ledger](MASTER_VERSE_LEDGER.csv): 500 numbered verses, raw Sanskrit IAST, separately identified archive corrections, mechanically generated Devanagari, source IDs, formula references, issue references, textual comparison and unresolved status.
- [Master formula ledger](MASTER_FORMULA_LEDGER.csv): all 125 recovered formula groups, source verses, rule description, input/output, archived evidence, code binding, scope and outstanding authentication/validation requirements.
- [Atomic rule ledger](MASTER_ATOMIC_RULE_LEDGER.csv): all 40 R94 eclipse, parallax and projection rules, their executable or dependency-blocked status.
- [Parameter ledger](PARAMETER_LEDGER.csv): 171 source parameters; not a single merged constant set.
- [Source issue ledger](SOURCE_ISSUE_LEDGER.csv): 26 inherited issues retained, not considered closed by copying code.
- [Chapter status](CHAPTER_STATUS.csv) and [machine-readable totals](LEDGER_SUMMARY.json).
- [Selected source reading adjudications](SOURCE_READING_ADJUDICATION.md).

| Chapter | Sanskrit title | Verses | Formula groups | Full chapter certification |
|---|---|---:|---:|---|
| 1 | [Madhyamādhikāra](chapters/SS_CH_01.md) | 70 | 19 | Open |
| 2 | [Spaṣṭādhikāra](chapters/SS_CH_02.md) | 69 | 22 | Open |
| 3 | [Tripraśnādhikāra](chapters/SS_CH_03.md) | 51 | 22 | Open |
| 4 | [Candragrahaṇādhikāra](chapters/SS_CH_04.md) | 26 | 10 | Open |
| 5 | [Sūryagrahaṇādhikāra](chapters/SS_CH_05.md) | 17 | 4 | Open |
| 6 | [Parilekhādhikāra](chapters/SS_CH_06.md) | 24 | 4 | Open |
| 7 | [Grahayutyadhikāra](chapters/SS_CH_07.md) | 24 | 8 | Open |
| 8 | [Nakṣatragrahayutyadhikāra](chapters/SS_CH_08.md) | 21 | 4 | Open |
| 9 | [Udayāstādhikāra](chapters/SS_CH_09.md) | 18 | 6 | Open |
| 10 | [Candraśṛṅgonnatyadhikāra](chapters/SS_CH_10.md) | 15 | 5 | Open |
| 11 | [Pātādhikāra](chapters/SS_CH_11.md) | 23 | 4 | Open |
| 12 | [Bhūgolādhyāya](chapters/SS_CH_12.md) | 90 | 12 | Open |
| 13 | [Jyotiṣopaniṣadadhyāya](chapters/SS_CH_13.md) | 25 | 2 | Open |
| 14 | [Mānādhyāya](chapters/SS_CH_14.md) | 27 | 10 | Open |

### Edition and text policy

The user-recovered `ICRE_SS_NATIVE_CHAPTER_CLOSURE_20261026/ICRE_SS_FROM_SCRATCH_V1_1/data/ss_expanded_reference.sqlite` is the master transcription input (SHA-256 `5fbe452d8ee97c27738bd4e91762a2c1439161adc7400f49866274035654bdf0`); its source label is VEDASEEK, not a verified critical edition. Every one of its 500 verse IDs was compared against [GRETIL, Sūryasiddhānta, input by Michio Yano, version 2020-07-31](https://gretil.sub.uni-goettingen.de/gretil/corpustei/transformations/html/sa_sUryasiddhAnta.htm), based on the Hall 1854 edition with Gūḍhārthaprakāśaka and the C/D 1987 edition. This is an independent electronic witness, not independent manuscript collation. Only comparison metadata and digests, not GRETIL editorial text, are redistributed. Reader Devanagari is transliteration of the archived IAST, **not** a verified Sanskrit manuscript. Uncertain readings remain visible.

122 raw text agreements under the stated normalization, 3 archive-corrected agreements, 20 additional transliteration-equivalent matches; 353 differences, 2 witness numbering conflicts. Thus 145 normalized agreements, 355 unresolved. A difference may be a spelling, transcription or edition variant, not necessarily a numerical error. Even the 145 matches require source context, interpretation and commentary adjudication before certification. 67 verses are not explicitly connected to a grouped formula in the recovered database; descriptive/cosmological/ritual/invocation context is not discarded. The 125 grouped formulas are the recovered inventory, not proof there are exactly 125 atomic computational rules in the text.

### Numerical implementation

27 groups have exact arithmetic for declared portions of their rules, 63 partial bindings, 13 candidate bindings not promoted, 22 no verified binding. All 125 groups remain open for full certification. Mixed profiles are prohibited. No blanket claim of precision, observational accuracy or completeness is made.

`optimized/ss_accuracy/exact.py` implements exact integer/rational operations for time and angular units, revolutions and day counts, creation intervals, ahargaṇa, mean motions and phase, temporal correction, weekday remainders, deśāntara, orbit and Earth-scale arithmetic, declared sine tables and inverse interpolation, pañcāṅga differences, and selected period arithmetic. Origin, witness and time units are explicit. The unrounded sine recurrence and constant-motion boundary estimate are diagnostic only; the Earth circumference approximation returns a symbolic exact expression as well as a decimal. Exact arithmetic is not exact astronomy. No modern constants enter the source-exact path.

Additional ICRE procedures and R94 scalar rules are reused, not re-derived by guesswork. Three recovered files are compared to their original archives (only a namespace import adaptation for R94), and [archive parity](ARCHIVE_PARITY.json) records 72 original-source comparisons for the additional dispatches. Five R94 rule IDs require a latitude callback or a complete source-specific native core/observer: E11, E14, P08, P12, P13. They remain unavailable through JSON, not silently substituted with another profile. The ICRE and R94 sine table alternatives 3177/3409 are preserved separately from the V4 table 3179/3401. Existing defaults are unchanged.

Example (send to `optimized/solver_v4.py --input ... --output ...`):

```json
{"mode":"source_accuracy","profile":"SS_EXACT_ARITHMETIC_V1","operation":"mean_longitude","arguments":{"body":"MOON","elapsed_civil_days":"1234567890123456789/10","origin_deg":"0"}}
```

Rational results are objects with `numerator` and `denominator`. An explicit phase origin is not a historical epoch claim. See `optimized/ss_accuracy/api.py` and `optimized/ss_accuracy/exact.py` for enumerated operations. To rerun correctness only: `bash run_accuracy_checks.sh`. If the recovered archives are available, `python research/ss-accuracy/archive_parity.py ../retrieved_ss_sources` and `python tests/recovered_profile_regression.py --recovered ../retrieved_ss_sources` compare against the originals rather than only copied fixtures. Rebuild the ledger from the original SQLite plus the line-numbered GRETIL witness with `python research/ss-accuracy/build_ledger.py --help`. The recovered corpus and witness are inputs, not generated from the engine's output.

### Accuracy diagnostics — no fit

[Reference diagnostics](REFERENCE_DIAGNOSTICS.json) compare 56 archived traditional model checkpoints, and 82,890 daily modern-reference epochs (1800–2026) using the archived UNVE V07 comparator vectors and original geometry transform. ICRE tabular/smooth residual RMS at the 56 source checkpoints: 0.008411° / 0.006334° respectively. Those are model checkpoint comparisons, not observational validation.

| V4 body | RMS modern-reference longitude residual (degrees) |
|---|---:|
| Sun | 0.263445 |
| Moon | 1.416761 |
| Mercury | 2.758455 |
| Venus | 5.882898 |
| Mars | 1.936814 |
| Jupiter | 4.334352 |
| Saturn | 5.258789 |

Mean ecliptic of date (IAU1976), fixed J2000 Lahiri zero, nominal JD TT as model day; not apparent longitude, not new observations. Origins differ: V4 JD 588465.2895, R94 588465.289537037, ICRE approximate TT 588465.5; do not rank unlike profiles without time/origin reconciliation. In particular, the roughly 0.21 day ICRE origin difference can produce large lunar residuals. No fit, bīja correction, change of astronomical constants, or performance measurement has been used to improve these residuals.

### Closure gates and next steps

1. Complete the 355 unresolved Sanskrit readings by checking the printed Hall edition and Gūḍhārthaprakāśaka, then other edition/commentary witnesses. Review the 145 matches in context. Capture the exact reading, interpretation and any edition disagreement as separate fields; never correct a reading just to make code fit.
2. Individually decompose compound formula groups and link the 67 unlinked verses where appropriate; classify noncomputational material explicitly. Resolve unit, sign, quadrant, epoch and rounding conventions first.
3. Verify Ch. 1 chronology and Ch. 2 true position/latitude/velocity before promoting Ch. 3 observer geometry or Ch. 4–6 total eclipse workflows. Isolate the native R94 callback dependencies. Audit Ch. 7–11 event timing, Ch. 12 geometry/cosmology, Ch. 13 instruments and Ch. 14 time definitions; do not replace descriptive instrument rules with generic modern formulas.
4. For each executable rule require exact source identity, dimensioned inputs/outputs, branch and boundary tests, original worked example or independent derivation. For event workflows add independent conventional and physical reference cases with a declared frame and time scale. Do not promote until the gate passes.
5. No performance phase until source and accuracy acceptance criteria are agreed. A parity pass only proves agreement with a specified implementation, not the correctness of every source interpretation.
