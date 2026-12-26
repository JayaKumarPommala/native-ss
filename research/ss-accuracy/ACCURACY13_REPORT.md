# SS-ACCURACY-13 — manuscript retrieval and dated evidence

**Result.** All 14 chapters were assessed. No complete new facsimile set or independent series of measured positions was retrieved. No chapter has both full manuscript authentication and observational certification. The 500 archival records and all numerical profiles remain unchanged.

[All 39 references](REFERENCES_13.md) · [Chapter evidence](CHAPTER_EVIDENCE_13.csv) · [Manuscript catalogue](NEPAL_RECORDS_13.tsv) · [Passage comparisons](CATALOGUE_COLLATION_13.csv) · [Date review](DATE_REVIEW_13.tsv) · [Validation](VALIDATION_13.log)

## Manuscript evidence

The 21 Nepal catalogue entries include seven complete-designated records with an opening and a Chapter XIV ending. They are **N04, N05, N06, N07, N09, N10 and N18**. These are records, not seven proven independent copies. N04 and N09 share accession 2/81 despite different folio counts. N15 and N20 share 5/629. Keep the reels separate until the underlying objects can be checked. The catalogue also describes copies as complete when their colophons end the first part at XI. Chapter coverage cannot be inferred from that label.

The most useful retrieval target is **N05, NAK 5/625, A 432-18**. Its catalogue reports tables on 3v, 6v and 16r, chapter I ending on 4v, XIII on 25r and XIV on 26r. Those folios would allow comparisons with the Penn tables and verification of the closing division. N01 and BL1 provide upper-section excerpts. The [project's access instructions](https://www.aai.uni-hamburg.de/en/forschung/ngmcp/about/access.html) direct readers to the repositories for film access. The records retrieved here supply descriptions and excerpts, not continuous images. No reproduction order or external correspondence was sent.

The [V12 image checks](PENN_LINKS_12.csv) remain limited to 29 local passages in I–IV. The new comparisons are catalogue transcriptions only. At I.3 the two catalogue forms differ from the archive. At XII.1 the N01 and BL1 excerpts preserve a nasal absent in the archive. At XIV.23 the corresponding N05 verse is numbered 24 and opens differently. Four of the seven end at 28 and three at 27. This is a numbering discrepancy, insufficient to establish a missing verse. The chapter matrix includes reference leads as well as direct checks. Its V12 catalogue note is historical. See the comparison register for the new readings.

## What can be tested from the dates

**Parameśvara on III.11.** PS lines 6439–6448 and PT section 3 lines 35–38 describe comparison of a shadow-derived solar position and a computed one. The year statement reads, with spacing and OCR noise normalized,

> कल्यब्देषु त्रिरामेषुवेदतुल्येषु साधिताः । अयनांशा मनुमिता धनाख्याः प्रोक्तवर्त्मना ।

Reading tri, rāma, iṣu, veda as 3, 3, 5, 4 in ascending decimal places gives Kali 4533. Manu gives 14 and dhana indicates positive. The text reports a result obtained by the stated method. The two extracts transmit the same commentary. The date does not identify an observation day, observer, raw noon shadow or separate pair of longitudes.

[Exact comparison](AYANA_COMPARISON_13.csv). Assume 4533 completed mean years from the zero of the SS libration argument, with 600 cycles per 4,320,000 years, and no epoch offset. The argument is 226°39′ and the signed arm is −46°39′. The existing SUBTRACT convention gives +13°59′42″. Its difference from the reported +14° is −18″, smaller than the quoted degree precision. ADD gives −13°59′42″. Neither the phase nor the convention was fitted. This conditional comparison cannot establish an 18″ sky error or choose a universal phase.

**Colophons.** N12 contains a year conflict between catalogue and text. N15 and N16 specify the calendar and time of copying. N16 also names a place of writing. None reports an independently timed sighting. The [angular constraints](CALENDAR_CONSTRAINTS_13.csv) use SS II.64–69 with the VIII sequence, omitting Abhijit for equal 27-fold divisions. Treat Mūla or Uttarāṣāḍhā as a lunar sector and take the indicated tithi. The possible solar longitudes follow by subtracting elongation from lunar longitude modulo 21600 arcminutes. Each half-tithi is shown separately. The ambiguous karaṇa spelling in N16 is left unresolved. These bounds do not verify the dates, weekday, yoga or time of copying.

**Exclusions.** A date alone cannot certify measured accuracy. A copying timestamp, worked declination example, prescriptive threshold or undated period has no independent measured residual here. Only SS and its commentaries were used for numerical claims. The search covered the previously retained print and OCR extracts, 41 indexed Pramāṇa chapter files and the listed catalogue excerpts. Partial digitization, OCR errors and missing folios prevent a claim that no other observations exist.

## Reproduction

Run `python research/ss-accuracy/accuracy13.py` for the offline register, chapter matrix, exact ayana comparison and calendar bounds. Run `bash run_ss_only_checks.sh` for regression and baseline parity. The programme uses the manually reviewed source tables. It does not fetch the manuscripts or automatically transcribe them. Numbered extract lines are local locators, not necessarily printed page numbers. Prior source fingerprints are in TEXT_ADJUDICATION_SUMMARY_07.json through TEXT_ADJUDICATION_SUMMARY_11.json.
