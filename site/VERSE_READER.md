# Sanskrit chapter reader: translation and evidence provenance

## Source and scope

All 500 verse IDs and their Sanskrit (raw IAST and its Devanagari display) come from `research/ss-accuracy/MASTER_VERSE_LEDGER.csv`, without rewriting the source ledger. The English reading register is `verse_translations.csv`.

The primary translation witness is reference **B**, Ebenezer Burgess, *Translation of the Sūrya-Siddhānta* (1860), 1935 reprint, supplied PDF (474 pages), SHA-256 `f765db0ab38947af21e394d2ceac308712d05d571e01b7827128c13656d2d231`. The translation was extracted from PDF pages 54–374 (one-based page numbers, not printed page numbers). The site links to the reference register and an alternate public copy of that edition; the alternate file has not been verified to have the same hash. The supplied scan itself is not redistributed by this change.

OCR with Tesseract was segmented by chapter and numbered verses. Continuations across pages and selected numbering errors were reconciled against the 500-ID ledger. The register retains PDF-page and OCR-line locators and a per-record status; some lines contain residual scan/OCR defects. This is a reading aid, not a new critical edition or a complete translation proofread.

| Status | Count | Meaning |
|---|---:|---|
| OCR_DRAFT | 478 | Numbered Burgess translation, machine extracted; proofreading is outstanding. |
| OCR_CONTINUITY_REVIEWED | 9 | Selected continuity or obvious OCR defects corrected; critical review remains outstanding. |
| SANSKRIT_WORKING_TRANSLATION | 13 | Editorial working translation from the recorded Sanskrit where the scan was damaged or text could not safely be recovered. |

English readings can span multiple numbered verses in the original; adjacent readings should be read together. The page/line locators identify the source area, not an assertion that every OCR token is correct.

## Formula and commentary references

The reader builds the formula index from the verse ledger, reverse source-verse links in the formula ledger and contextual review records. Direct formula links and contextual links are differentiated; a verse without a direct computational rule is not assigned an invented one. Formula groups remain the original 125 IDs. The rendered formulas retain their archived expressions, using separate aligned rows for semicolon-delimited clauses.

The commentary blocks link existing verse-specific loci where recorded, and separate them from chapter-level references. Textual status, Whish candidate leaf-side references, and the recorded manuscript evidence remain visible. Chapter coverage or a candidate leaf is not complete verse-level authentication.

The References menu separates actual audit scope from recorded document access. Catalogue-only records do not establish access to a complete underlying manuscript; discovery resources are not textual witnesses. All statuses are sourced from the existing 47-reference register, rather than a new universal audit of live URLs.

The frozen baseline, engine, constants and research ledgers are unchanged.

## Rebuild and verify

```sh
python site/build.py --output _site
python site/test_atlas.py --output _site
node site/test_sector_clock.mjs
```
