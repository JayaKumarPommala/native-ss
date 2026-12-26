# SS-ACCURACY-14 — Whish MS 12 and dated eclipse examples

All 14 chapters were reviewed. **No chapter is certified.** The published Whish scan was retrieved in full. The catalogue describes all 14 chapters, but the completeness of the Sanskrit text on the leaves remains unverified. The dated eclipse material examined supplies calculated examples. No independently measured contact time was established.

[All 44 references](REFERENCES_14.md) · [Chapter evidence](CHAPTER_EVIDENCE_14.csv) · [304 scan links](WHISH_14.csv) · [New dates](DATE_REVIEW_14.csv) · [Prior dates](DATE_REVIEW_13.tsv) · [Validation](VALIDATION_14.log)

## Whish MS 12

[Royal Asiatic Society catalogue](https://royalasiaticcollections.org/south-indian-sanskrit-ms-012-whish-ms-12-kamadogdhri/) · [Open the scan](https://archive.org/details/raswhish12-12) · [Download both volumes](https://archive.org/download/raswhish12-12/raswhish12-12.pdf)

The catalogue assigns 22 leaves to the root text and 246 to Tammayajvan’s Kāmadogdhrī in another hand. The commentary changes volumes after leaf 146. The chapter table transcribes the available commentary end markers. Blank information is marked UNLOCATED. The catalogue's “2.212b” is indexed as 212b in volume 2. Folio numbers cannot be substituted for PDF page numbers.

The [archive metadata](https://archive.org/metadata/raswhish12-12) matches the downloaded PDF at 177,602,900 bytes and SHA-1 b926b05e7ce0e1db97b30f41cdadc0bb4fd06786. SHA-256 is 7e1ac6f0676b0561c52d27c1a0223150c6ad522d379ce3a5a279ec391ae7fd9b. The [scan XML](https://archive.org/download/raswhish12-12/raswhish12-12_scandata.xml) lists 306 captures. Excluding color cards 0 and 305 leaves two covers and 302 interior images. Each PDF page has a distinct embedded image stream digest. That verifies file coverage only. No manuscript binary is vendored.

Sampled images include [3](https://archive.org/download/raswhish12-12/raswhish12-12.pdf#page=3), [20](https://archive.org/download/raswhish12-12/raswhish12-12.pdf#page=20), [24](https://archive.org/download/raswhish12-12/raswhish12-12.pdf#page=24) and [26](https://archive.org/download/raswhish12-12/raswhish12-12.pdf#page=26). Early surfaces are very faint in these scans. More visible writing on the lower leaf of 26 does not establish a text boundary. No continuous diplomatic transcription or exhaustive search of the handwritten commentary for dates was possible. The [29 Penn passages](PENN_LINKS_12.csv) and [Nepal comparisons](CATALOGUE_COLLATION_13.csv) remain separate.

At I.1 the catalogue supplies an editorial correction to guṇātmane, which matches the archive. Its doubled consonant in mūrttaye differs from archived mūrtaye. At I.2 the words align after spacing normalization. The concluding colophon identifies chapter XIV but does not settle the [XIV.23 numbering issue](ACCURACY13_REPORT.md). These are catalogue comparisons only.

## Dated evidence and numerical findings

B denotes the supplied 1935 University of Calcutta reprint of Burgess with notes. The [register](REFERENCES_14.md) gives the file hash and bibliographic details. The entire 474-page scan was processed with English OCR for discovery. Selected numerical tables and dates were checked visually. The chapter table lists PDF starting pages, including XIII on PDF 351. OCR had misread XIII as XII and the editor’s dates as 1985 and 1988.

[Calendar checks](DAY_CHECKS_14.csv) apply SS I.48–51 with mean intercalation, no extra month. For the two creation counts subtract the engine's Kali origin of 714,402,296,627 days.

| B, PDF pages | Printed Kali days | Engine | Difference |
|---|---:|---:|---:|
| 26 May 1854, 409–410 | 1,809,900 | 1,809,900 | 0 |
| 1 January 1860, 87–88 | 1,811,945 | 1,811,945 | 0 |
| 6 February 1860, 392–393 | 1,811,981 | 1,811,982 | +1 |

The two 1860 dates are 36 civil days apart. The printed inputs advance by 37 tithis, from 9 months and 7 tithis to 10 and 14 after 4,960 Kali years. Both engine quotients discard the fractional part and omit 11,356,018,395 tithis. The omitted fraction rises from about 0.295 to 0.873. This localizes the discrepancy to the day calculation before longitude evaluation. The appendix gives no intervening arithmetic to establish how it resolved that difference. No day shift was applied.

[Ten mean-position comparisons](PHASE_CHECKS_14.csv) use SS I.53–58 at the **printed** day and prime meridian, before local corrections. For 1854 B printed p. 357 gives five positions. On p. 358 the editors revise the Sun’s seconds to 40 and the node’s retrograde motion to 317°12′43″ when combined with the preceding degrees. Its complement is 42°47′17″. The engine differs from these revised values by +0.346″ and +0.344″ respectively. The original entries remain visible. For February 1860 the three discrepancies at printed day 1,811,981 are +0.193″, +0.693″ and +1.304″. These compare arithmetic, not sky positions.

B PDF 408–409 identifies the 1854 Williamstown comparator as a calculation published in 1845. B PDF 408 identifies the 1860 Washington comparison as almanac data. B PDF 446–456 gives the editor’s Calcutta examples for 1935 and 1933. No external predictions or bīja corrections were imported. The [earlier Parameśvara III.11 finding](ACCURACY13_REPORT.md) remains a year-level derived value. Chapters with procedural or descriptive content also require textual review. A successful eclipse calculation cannot validate those passages.

## Reproduction

Run from research/ss-accuracy with Python 3.10 or later. The optional scan check requires PyMuPDF. The existing manifest can be used offline without this package. Supply the exact B file separately with --book to verify its digest.

```sh
curl -fL https://archive.org/download/raswhish12-12/raswhish12-12.pdf -o /tmp/whish12.pdf
curl -fL https://archive.org/download/raswhish12-12/raswhish12-12_scandata.xml -o /tmp/whish12.xml
python accuracy14.py --whish /tmp/whish12.pdf /tmp/whish12.xml
bash ../../run_ss_only_checks.sh
```
