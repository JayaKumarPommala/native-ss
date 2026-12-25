# SS-ACCURACY-10

## Evidence

We compared the 153 variant sites in the 76 remaining verse records with digitized Sūrya Siddhānta texts and commentary editions. Six previously unsupported sites now have local evidence. Two additional verses have a supported choice at each disputed site. The 426 of 500 total includes normalized agreements and edition-level selections. No manuscript-critical edition is claimed.

| Verse and site | Numbered extract | Finding |
|---|---|---|
| I.33 #2 | Parameśvara 4631 | The apparatus records the single s in dasrakāḥ. This supports the GRETIL spelling at this site only. Site 1 already agreed with GRETIL. Preserve the original numerical parameters. |
| II.22 #2 | Hall 869 | The archive form occurs at verse 22. The repeat at 887 belongs to verse 27. The two sites support different editions. |
| III.35 #2 | Raṅganātha 1373 and Hall 1498 | Printed verse 34 has both forms across extracts, bhavet chedo and bhavec chedo in normalized segmentation. Preserve both. |
| V.10 #1 | MUM 852 and Kamalākara 3935 | Both print दृक्क्षेपः with double k. Select the GRETIL spelling. The alternative parallax rules remain distinct. |
| VI.4 #2 | MUM 907 and Kamalākara 3990 | The longer ending viparyayāt competes with the earlier reading. |
| X.10 #1 | MUM 1280, Hall 2961 and Raṅganātha 2587 | The opening datvā and dattvā differ in consonant doubling. Retain both. |
| XII.32 #3 | Hall 3477 and Raṅganātha 3052 | The archive ending in dhāraṇātmikām has local support. The earlier sites still differ. |
| XII.56 #1 | Hall 3635 and Raṅganātha 3194 | Atas tatra supports the GRETIL sandhi. Site 3 stays open. |

Of the 74 open records, 29 have competing readings, 27 combine sites supported by different editions and 18 lack complete evidence, including three with competing readings elsewhere in the verse. See TEXT_REVIEW_QUEUE_10.csv for each status and READING_IMPACT_10.csv for consequences. The reader displays the archived Sanskrit separately from the edition decision.

The code checks the two reference strings against their prior hashes, searches within chapters and records candidate line numbers, lengths and fragment hashes. Only inspected anchors affect decisions. Short matches in I.33 and X.10 are explicitly scoped to their lines. Extracts can share ancestry or contain OCR errors. No majority voting, reconstructed Sanskrit or numerical recalibration was used. The prior reports identify the sources. To replay with the numbered extracts, use the paths and hashes in TEXT_ADJUDICATION_SUMMARY_10.json and run `python research/ss-accuracy/accuracy10_text.py EXTRACT_ROOT` from the repository root. The extracts are external to this repository.

## Validation

The runtime remains SS_SOURCE_RULES_V9. Running `python research/ss-accuracy/accuracy09_validate.py` reproduced the existing fixtures across 125 groups, 145 entry points, 162 operator assertions, 170 chapter links and 40 atomic rules. The 78 exact arithmetic groups and 47 procedures retain their declared input requirements.

Run `bash run_ss_only_checks.sh` for parity and the two test suites. The new tests exercise mean solar motion, both sine witnesses at 5,401 first-quadrant minutes each, 21,600 ascendant inversions, 3,721 eclipse contact cases, signed parallax, projection scale, conjunction wrap, star coordinates, visibility boundaries, lunar disc width, pāta symmetry, both poles, water-clock calibration and 21,600 lunar angle positions with the Sun at zero. Round trips test internal consistency. They cannot detect every shared error or certify the observed sky. Independent observational validation requires evidence outside the current source restriction.
