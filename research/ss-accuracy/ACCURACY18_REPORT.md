# SS-ACCURACY-18

## Operation review

All 26 historical flagged links were replayed, including all 22 left open in V17. The underlying V9 results and marker strings are preserved. Of the 190 repeated field-marker occurrences, 161 remain open. Compared with V17, 23 more marker occurrences have evidence-based dispositions.

| Link status | Count |
|---|---:|
| Complete within declared source boundary | 5 |
| Source calculation has no remaining marker except independent observation | 11 |
| Other source input or textual dependencies remain | 10 |
| Total | 26 |

One additional link, the XIII armillary layout, is now complete within the explicit scope of the source because XIII.17 and Raṅganātha expressly withhold the self-moving mechanism. This does not establish a functioning self-moving device. The 11 observation-only links still lack independent evidence. Counting both groups, 21 links remain open for full certification.

### New eclipse proofs

- **VI.14–22:** Reconstruct the matsya circumcircle exactly from the three declared drawing coordinates as rational decimals. For distance D from the origin, path radius R and inner-contact radius d, the strict condition D² + R² − d² > 0 and (D² + R² − d²)² > 4D²R² proves disjointness where d is smaller than the circumcircle's minimum distance. No inner tangency exists anywhere on the circle, including the prescribed arc. All three flagged pipeline links satisfy this bound.
- **IV.12–15:** A temporal inner-contact solution must lie within d/v days of conjunction, with v the frozen relative arcminutes per day. The existing R94 continuous lunar manda correction has an absolute derivative bounded by (32/360)(100/99) times the anomaly rate. The factor 100/99 safely bounds the inverse-sine derivative in the declared argument range. Enclose the exact native mean lunar, apsis and node phases using rational sine series and π bounds; over the entire possible interval, the latitude magnitude is greater than the inner-contact radius. For the lunar fixture the inner radius is about 22.746681 arcminutes, possible half-window about 0.033378 days, and latitude lower bound about 34.353212 arcminutes. This proves the eight repeated negative-seed marker occurrences across the two lunar links are genuine exclusions in that model. It does not certify observed contacts or a different eclipse profile.
- **IV.26:** Two repeated below-horizon drawing cases are correctly inapplicable.
- **VI.23:** The supplemental named Raṅganātha colour classification now uses each pipeline stage's calculated clamped linear obscuration, including the explicitly black eclipsed solar part. Legacy variant outputs remain separate. Actual colour cannot be inferred.
- **XIII.23:** Explicit source water mass per full immersion and day fraction are exposed. This is a commentary recipe, not a measured physical bore diameter or timed device accuracy.

See [source proofs](SOURCE_PROOFS_18.json), [link review](LINK_REVIEW_18.csv), and [field review](FIELD_REVIEW_18.csv). All formula constants and historical outputs are preserved.

## Whish MS 12

The original root-text crop inventory was hash-verified. Visual inspection of contact sheets covering all 44 candidate sides found 42 with a multiline writing body, 22r with a single long upper inscription, and 22v with faint sparse marks. Binding cords, surface lines and faint writing are evident. This confirms why automated candidate band count does not establish text extent. Neither sparse surface is assumed to consist of verified verse text.

The Royal Asiatic Society describes Whish 12(1) as Chapters I–XIV and notes differences from Hall. The additional unnumbered passage in the Winternitz catalogue must not be suppressed or forced into the 500-entry working edition. All six catalogue comparisons remain indirect; the other 494 records lack verse-level manuscript alignment. Direct independently adjudicated readings remain **0/500**, and no chapter has full observation certification. A complete reliable diplomatic transcription was not obtained in this run.

The new image-region collation interface verifies full crop hashes and exact rectangular pixel anchors, supports multiple regions per verse and additional Whish text, and compares two or more declared reviewers. Matching readings still require scholarly adjudication; reviewer identities are not independently verified. [Material review](WHISH_MATERIAL_18.csv) and [verse queue](WHISH_VERSES_18.csv) record the distinction.

## Sources

Only the SS and its commentary tradition are used as astronomical authorities. Archival descriptions are used for manuscript provenance.

- [SS and Raṅganātha, Hall digital transcription](https://vishvasa.github.io/jyotiSham/observation/history/hindu/sUrya-siddhAntaH/sUrya-siddhAntaH_saTIkaH_BI/), printed pp. 203–205 (VI.13–16 and matsya construction), pp. 207–208 (VI.23), p. 359 (XIII.17 explicit withholding), pp. 365–367 (XIII.23–24 water bowl and clear-day shadow).
- [Royal Asiatic Society, Whish MS 12](https://royalasiaticcollections.org/south-indian-sanskrit-ms-012-whish-ms-12-kamadogdhri/) — provenance, distinct manuscript hands, textual variation.
- [Winternitz, 1902, entry 12, pp.12–14](https://archive.org/download/catalogueofsouth00roya/catalogueofsouth00roya.pdf#page=32) — opening, ending and extra text excerpts.
- [Full previous source register](REFERENCES_15.md) and [original scan inventory](CAPTURES_15.csv).
- [Grantha reading and OCR previous limitations](ACCURACY17_REPORT.md).

## Regression validation

164 tests passed (33 recovered, 131 SS). 170 chapter-operation fixture comparisons passed with no mismatches or dependency conflicts. 1,572,064 numeric values and 167,680 additional batched chart values matched the frozen baseline. See [full validation log](VALIDATION_18.log) and [engine trace](DIAGNOSTICS_18.jsonl).

## Reproduce

From the repository root using existing test dependencies and Pillow:

```sh
bash run_ss_only_checks.sh /tmp/ss18-check
python research/ss-accuracy/diagnose.py /tmp/ss18-trace.jsonl
python research/ss-accuracy/accuracy18.py --sides /path/to/verified/crops
python site/build.py --output /tmp/ss18-site
```

For supplied diplomatic readings, pass `--readings` (JSON list of verse_id, reviewer, regions, grantha; each region contains side, box and pixel SHA-256) and `--collation-output` with a fresh path. The output preserves unresolved readings and does not authenticate them automatically.
