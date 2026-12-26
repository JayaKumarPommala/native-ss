# SS-ACCURACY-11 — Sanskrit working readings

All 74 records in the V10 queue now have an editorial choice for each of their 150 sites. The remaining 426 records retain their earlier normalized agreements or edition decisions. This completes a working apparatus for the archive's 500 verse records across 14 chapters. It leaves manuscript-critical authentication open. No astronomical constants, parameters, runtime operators or frozen baseline files changed.

## How to read the apparatus

[Verse decisions](VERSE_ADJUDICATION_11.csv) gives each reason and the selected normalized contexts in order. [Site evidence](LOCUS_EVIDENCE_11.csv) pairs each choice with both earlier spans, the previous evidence classification, a source location and a digest. [Reading impact](READING_IMPACT_11.csv) retains the previous interpretation limits alongside the selected contexts. [The V10 queue](TEXT_REVIEW_QUEUE_10.csv) preserves all original offsets and variant evidence.

| Code | Sites | Meaning |
| --- | ---: | --- |
| A | 52 | Choose the archive span at this site |
| G | 78 | Choose the GRETIL span at this site |
| W | 20 | Use the cited witness context as a unit where the earlier split or either spelling is inadequate |

A blank A or G span represents omission. A W context includes surrounding letters and must never be pasted into the old offsets. The choices are local readings, not a transcription of a single manuscript. The reader keeps the complete archived Sanskrit and shows the selected contexts below it.

## Evidence and judgment

The V10 review selected an edition only when all disputed sites supported the same reference without competition. That left 56 mixed or competing records and 18 with incomplete evidence. This review makes a local editorial decision at each site. It generally follows the verse in the Hall commentary transcription where legible. For a damaged form, a competing inflection or a verse break it uses the other specified prints and checks the sense of the calculation. The records preserve the reason for each choice. No majority vote or numerical fit determines the text.

The direct locators comprise 130 Hall, 12 Raṅganātha digital and 8 GRETIL sites. These editions share textual ancestry. In particular, the previously incomplete III.21, III.50 and XII.69 take their exact junction from GRETIL. The commentary supports the interpretation without independently confirming every letter. All 18 previously incomplete loci have selections. The prior evidence classifications remain visible.

- IV.7 uses the dual before the word for equal in the second half. The instrumental belongs to the first half.
- V.7 uses the square in the divisor. Hall lines 1962 and 1981 and Raṅganātha lines 1807 and 1819 support this interpretation. Both engine tables give 1719 for the sine of one sign. Its square is 3438²/4, agreeing with the existing factor 4/3438². The new test checks both signs and zero for each table at zero transverse component.
- XII.44 follows the negative with polar elevation, supported by the horizon explanation at Hall line 3559.
- XIII.18 ends at the printed marker on Hall line 4081. The following half at line 4083 corresponds to GRETIL XIII.19a. The archive places it at the end of XIII.18. The archival segmentation and all words are preserved.

## Sources and reproduction

- H refers to [Hall, Sūryasiddhānta with Raṅganātha's Gūḍhārthaprakāśaka](https://vishvasa.github.io/jyotiSham/observation/history/hindu/sUrya-siddhAntaH/sUrya-siddhAntaH_saTIkaH_BI/).
- R refers to the [Raṅganātha digital print](https://www.sanskrit.nic.in/DigitalBook/S/suryasiddhanta.pdf).
- G refers to [Yano's GRETIL Sūryasiddhānta](https://gretil.sub.uni-goettingen.de/gretil/corpustei/transformations/html/sa_sUryasiddhAnta.htm). MUM comparisons use the [eBhārati text](https://www.ebharatisampat.in/pdfs/ebharati-pdf-1621407056Suryasidhanta-text-only.pdf).

Line numbers refer to the numbered retrieval extracts, not printed page numbers. The extracts are external. With the original extracts at the relative paths in [the summary](TEXT_ADJUDICATION_SUMMARY_11.json), run `python research/ss-accuracy/accuracy11_text.py EXTRACT_ROOT`. The script verifies input hashes, prior reference strings, unique local matches and the flanks of the selected A/G spans. The source digest covers the normalized line or GRETIL verse. Two lines at XII.4 have separate digests. The normalized tokens follow the prior nasal and avagraha conventions. Human choices are recorded in READING_CHOICES_11.txt and POLICY in the script.

Without the extracts, run `bash run_ss_only_checks.sh` to check ledger coverage, retained alternatives, the V.7 identity and baseline parity. The [log](VALIDATION_11.log) records 33 recovered tests and 95 SS tests. These tests do not establish manuscript priority or observational accuracy.
