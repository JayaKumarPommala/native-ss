# SS-ACCURACY-08 – all-chapter implementation and source-only accuracy audit

**Scope:** Sūrya Siddhānta (SS) and its own commentaries only. Accuracy before performance. Preserve archived baseline, data, recorded benchmarks and V7 operations. This iteration makes every registered formula group callable through a chapter-level execution route; it does not claim independent astronomical certification.

## 1. Results

- 14/14 chapters: declared-input execution route available.
- 125/125 registered formula groups: executable bindings; 78 exact declared arithmetic groups and 47 declared-input procedure groups. 145 operations including all 141 V7 operators unchanged.
- 132/132 chapter-group fixtures passed, covering all unique 125 groups and multi-chapter links. One explicit expected result per linked group is checked; not a proof for the full input domain.
- 500 verse records retained in archival IAST and derived Devanagari; 89 outstanding V7 records re-collated, 12 edition-level decisions (7 GRETIL-side, 5 archive-side) and 77 open.
- 423/500 records have a normalized agreement or edition-level decision under the cumulative ledger methodology; zero critically authenticated verses and zero observationally certified chapters.
- Neither astronomical observations nor another astronomical model was used to fit or validate parameters. No bīja or epoch fitting.

## 2. Chapter register

| Chapter | Name | Verses | Linked groups | Fixture passes | Readings reviewed | Edition resolved | Edition open |
| ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | Madhyamādhikāra | 70 | 19 | 19 | 11 | 0 | 11 |
| 2 | Spaṣṭādhikāra | 69 | 22 | 22 | 15 | 2 | 13 |
| 3 | Tripraśnādhikāra | 51 | 22 | 22 | 7 | 1 | 6 |
| 4 | Candragrahaṇādhikāra | 26 | 10 | 10 | 7 | 1 | 6 |
| 5 | Sūryagrahaṇādhikāra | 17 | 4 | 4 | 4 | 0 | 4 |
| 6 | Parilekhādhikāra | 24 | 4 | 4 | 3 | 1 | 2 |
| 7 | Grahayutyadhikāra | 24 | 8 | 8 | 6 | 4 | 2 |
| 8 | Nakṣatragrahayutyadhikāra | 21 | 4 | 4 | 2 | 1 | 1 |
| 9 | Udayāstādhikāra | 18 | 6 | 6 | 3 | 0 | 3 |
| 10 | Candraśṛṅgonnatyadhikāra | 15 | 5 | 5 | 3 | 0 | 3 |
| 11 | Pātādhikāra | 23 | 4 | 4 | 5 | 0 | 5 |
| 12 | Bhūgolādhyāya | 90 | 12 | 12 | 16 | 0 | 16 |
| 13 | Jyotiṣopaniṣadadhyāya | 25 | 2 | 2 | 5 | 2 | 3 |
| 14 | Mānādhyāya | 27 | 10 | 10 | 2 | 0 | 2 |
| Total | | 500 | 132 | 132 | 89 | 12 | 77 |

The group counts sum to 132 because seven group links cross chapter boundaries; there are 125 unique groups. Each row remains uncertified for critical text and independent observations.

## 3. Sanskrit reading re-collation

Primary source witnesses and commentary editions examined:

- [K. S. Shukla (1957), Sūryasiddhānta with Parameśvara's commentary and manuscript apparatus](https://archive.org/details/suryasiddhanta-shukla): digitized OCR, distinct edition with manuscript variants. 76/89 numbered loci aligned; 1 exact complete normalized reading. Two-column OCR and variant footnote association limitations prevent reliable use as a complete critical apparatus.
- [CSU Lucknow Raṅganātha e-text](https://www.csu-lucknow.edu.in/e-books/suryasiddhant/index.html): partial accessible pages, 31 aligned loci, 6 exact whole readings. Related Raṅganātha edition tradition, not a newly independent manuscript.
- [Typed EB/MUM text](https://vishvasa.github.io/jyotiSham/observation/history/hindu/prakIrNam/sUryasiddhAntaH/): partial accessible text, 58 aligned loci, 22 exact whole readings. Related received-text lineage.
- [GRETIL, Yano numbered text](https://gretil.sub.uni-goettingen.de/gretil/corpustei/transformations/html/sa_sUryasiddhAnta.htm): earlier baseline witness, rerun against the frozen V7 edit clusters.

The extraction script retains printed numeral, location, similarities, normalized digests, and exact anchored reading evidence at edit sites. Candidate matches are restricted to the chapter and nearby printed verse number; similarity alone is not a vote. An unlinked OCR apparatus occurrence is only a candidate locator. The selected edition remains an edition-scoped decision, not an authorial reconstruction. Earlier supported variants are not discarded. Original Sanskrit, including unresolved alternatives, is not overwritten.

| Decision | Records |
| --- | ---: |
| GRETIL-side all sites corroborated | 7 |
| Archive-side all sites corroborated | 5 |
| All sites attested, mixed edition | 27 |
| Competing readings attested, all sites | 26 |
| Competing readings, incomplete evidence | 3 |
| Incomplete evidence | 21 |
| Total | 89 |

Of the 89 records, 65 now have evidence at every edit site; 21 previously unsupported edit sites gain evidence. The 77 open records include 53 with all sites attested but a mixed edition or competing readings, and 24 with incomplete evidence. A complete scan-and-apparatus review and independent manuscript witnesses remain necessary for critical authentication. The ledger preserves each unresolved reading and the linked formula group; policies concerning disputed numerals, sign conventions and geometric recipes must continue to use explicit named source branches.

## 4. Implementation

`SS_SOURCE_RULES_V8` preserves V7 operator identities and adds:

- `chapter_manifest`: verse/group/operator register for all 14 chapters.
- `chapter_execute`: explicit ordered inputs for one chapter.
- `engine_execute`: execute and report all 14 chapters, with permitted earlier-step dependency references; missing and unknown steps remain visible.
- `tabular_solar_eclipse`: SS V.7–17 local source procedure using native elapsed days, ghaṭikā, arcminutes and jyā. Exact conjunction, constant true daily motions, a declared signed dṛkkṣepa and linear reference longitude are required. V.9 middle iteration, V.13 latitude half-duration refinement, and V.14–17 longitude corrections are separate stages; negative radicands, unresolved contact order, grazing and failed iteration remain unknown. Named latitude reading and jyā witness are mandatory. The fixed-point tolerance is a computational residual, not an observational accuracy bound. This is not a general dynamic observer-geometry or global solar eclipse solver. The previous V7 route remains available.

Chapter execution accepts only registered group/operator combinations and explicit inputs. A prior step can supply a value via a declared result path; unresolved outputs cannot be used as whole-result dependencies. The all-chapter JSON example is a source fixture, not an actual epoch ephemeris.

## 5. Certification boundaries

Numerical and structural expectations are evaluated against explicit SS relations and declared example assumptions, with existing unit, regression and baseline parity checks retained. The fixture assertions cover the registered group surface, not every alternative operation or every possible branch. Critical Sanskrit authentication requires examination of the witnesses themselves, not counts of OCR agreements. Independent sky-accuracy certification requires independent observed celestial positions/events and stated epoch, observer and uncertainty conventions; SS and its commentaries alone cannot establish that certification. No external model or evidence has been substituted. Existing physical mechanism, boundary, witness and observational gates remain open in the master formula ledger. All chapter certification flags remain NO.

## 6. Reproduction and evidence

- `python research/ss-accuracy/accuracy08_validate_chapters.py`: regenerate fixture results and all-chapter request.
- `python research/ss-accuracy/accuracy08_update_ledger.py`: regenerate current bindings and gate ledgers.
- `python research/ss-accuracy/accuracy08_text_adjudicate.py GRETiL_EXTRACT SHUKLA_OCR EB_TEXT CSU_PAGES`: witness-extract inputs; original extracts not republished, source URLs/checksums in the summary.
- `bash run_ss_only_checks.sh`: SS-only regression suite including V8.
- [Chapter validation](CHAPTER_VALIDATION_08.csv), [formula fixtures](FORMULA_VALIDATION_08.csv), [binding audit](SS_ONLY_BINDING_AUDIT_08.csv), [reading audit](VERSE_ADJUDICATION_08.csv), [remaining queue](TEXT_REVIEW_QUEUE_08.csv), [text summary](TEXT_ADJUDICATION_SUMMARY_08.json), [test log](VALIDATION_08.log).
- [All-chapter invocation](../../examples/ss_accuracy08_all_chapters.json).
