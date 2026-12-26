# SS-ACCURACY-15 — The February 1860 midnight and Whish MS 12

**The civil date is resolved.** For the Washington calculation, use Kali day **1,811,981** at the midnight beginning 6 February. SS I.48–51 with the **14** elapsed tithis printed in the appendix still gives **1,811,982**. The source's inputs and intermediate result disagree. Both are retained. There is no change to the engine, the baseline, the constants or the [original regression](DAY_CHECKS_14.csv).

**Authentication remains open.** Six of the 500 archive entries can be compared with excerpts explicitly ascribed to Whish 12(1). The other 494 lack verse-level alignment to this manuscript. No chapter has a full verified transcription or an independent observational certificate.

[References](REFERENCES_15.md) · [Boundaries](BOUNDARIES_15.csv) · [Opposition](OPPOSITION_15.csv) · [Chapter audit](CHAPTER_EVIDENCE_15.csv) · [Tests](VALIDATION_15.log)

## How the day was selected

B is the 1935 Calcutta reprint of Burgess. Page pairs below give printed page followed by PDF page. The table and appendix were read against the scan. No modern ephemeris or outside calendar was consulted.

1. **Civil anchor.** B 34–37 / 87–90 gives creation day 714,404,108,572 for 1 January and identifies Sunday. Subtracting the established Kali origin 714,402,296,627 gives 1,811,945. Advancing by 31 + 5 complete days reaches Monday 6 February, day 1,811,981. B 34 / 87 independently lists Māgha from 24 January and Phālguna from 22 February. The SS calendar reproduces both month starts. The elapsed civil interval from 24 January to 6 February is 13 days. Civil days alone do not count tithis.
2. **Literal calculation.** B 339–340 / 392–393 uses 4,960 completed Kali years, 10 months and 14 tithis. SS I.48–51 with these inputs gives 725,760,127,004 lunar days less 11,356,018,395 omitted days. This is creation day 714,404,108,609, or Kali 1,811,982, Tuesday. With 13 elapsed tithis the quotient is unchanged and the result falls one day earlier. The fractional omission must not be rounded up to force agreement. See Raṅganātha RT I.51.4 line 364, Kamalākara KT section 2 lines 176–177 and Parameśvara PT I line 233 on the reference midnight.
3. **Independent calculation of the boundary within SS.** The existing R94 continuous manda solver scans all 29 days between the two month starts for a 180° lunar elongation. It finds just one opposition at reference day 1,811,982.338531. At the preceding reference midnight the elongation is 175.513°, hence 14 completed tithis by II.66. This computation does not use the appendix event day as a seed.
4. **Local meridian.** B 340 / 393 applies 1,671.28 / 3,936.75 of a sidereal day's motion westward, consistent with I.60–61. Convert that interval to the engine's civil-day units by multiplying by civil days divided by civil days plus solar revolutions in a mahāyuga. Subtract it from the event coordinate to express the event in Washington time. The result is day 1,811,981.915157. At local midnight beginning 6 February the Moon is 167.898° ahead, still just inside the **14th** tithi, with **13 completed**. At the next local midnight it is 181.126° ahead, with 15 completed. Tithi 15 falls entirely between these local midnights. The civil-day interpretation of the same meridian fraction gives the same two day labels.
5. **Check against the narrative.** B 342–343 / 395–396 gives a remaining arc of 12°06′, equivalent to an elongation of 167°54′. The authors explicitly discuss starting at the preceding midnight and the advantage of the following midnight. The printed arc and the engine therefore place the start on the same side of the 168° boundary. The local date is established without guessing which step produced the published inconsistency.

Thus 14 is appropriate for the reference midnight preceding opposition, while the appendix's Washington start requires the previous numbered day. This explains the numerical difference. It does not prove the historical cause of the printed mismatch. The following Washington midnight shares the integer label 1,811,982 with the preceding reference midnight but describes a different instant. The 13-tithi calculation is a diagnostic for this case, never a general rule to subtract one. The internal solver is continuous and uses a nominal time axis. It does not independently measure the sky.

## Whish manuscript findings

[Original image archive](https://archive.org/download/raswhish12-12/raswhish12-12_orig_jp2.tar) · [Capture inventory](CAPTURES_15.csv) · [Leaf-side links](FOLIOS_15.csv) · [Winternitz pp. 12–14](https://archive.org/download/catalogueofsouth00roya/catalogueofsouth00roya.pdf#page=32)

The 522,885,120-byte original tar matches WM SHA-1 cc081b0beaab046de6a80dae05b32f9132fedbd9. All 306 JP2 members were individually hashed. WX gives the orientation and crop rectangle. The two color cards are outside the 304-page PDF. Physical completeness cannot be inferred from file integrity. The early, largely blank surfaces cited in Accuracy-14 were a poor guide to the location of the text.

The candidate root sequence starts at the upper leaf of [195](https://archive.org/download/raswhish12-12/raswhish12-12.pdf#page=195), beside the board. Read down in capture number. The next face is the lower half of 194, then its upper half. For leaf n, recto is the upper half of 196 − n and verso the lower half of 195 − n. The end on 21b reported by Winternitz corresponds to lower [174](https://archive.org/download/raswhish12-12/raswhish12-12.pdf#page=174), with a short closing line above it and the largely blank lower half of 173 before the commentary. This reconstruction fits the change of hand, the 22 leaves, the opening and the closing area. The 44 side locations are provisional. The scan halves are navigation aids, not asserted verse boundaries.

[Verse ledger](WHISH_VERSES_15.csv) · [Sanskrit excerpts](WHISH_READINGS_15.md) · [Six excerpt comparisons](WHISH_EXCERPTS_15.csv)

Winternitz no. 12(1), pp. 12–13, extends the RAS opening extract through the equivalents of I.3–5 and supplies the close on 21b. RAS and Winternitz are not independent witnesses. I.5 changes two expressions. The catalogue's XIV.27 equivalent opens with sarvebhyaḥ. Its note 1 marks Hall's endpoint. **A further passage follows**, beginning vedasya nirmmalañ cakṣur and ending with the catalogue's parenthesized restoration in brahmā(dhi)gacchati. It is unnumbered in the excerpt. It is not assigned an invented archive ID. N04 54v–55r and N07 30v–31r number the Hall-like ending 28. N06 31v–32r, N09 30v and N10 37r number it 27. None of those numbers by itself identifies the additional Whish passage. The 500-row archive cannot be presumed to be the manuscript's exact extent.

Winternitz 12(2) also supplies commentary endpoints 37, 65b and 104b for I–III. These are commentary folios, separate from the 22 root leaves. The script is Grantha. No continuous independently checked Grantha transcription was obtained. No aggregate character similarity, folio count, or catalogue transcription is counted as full direct authentication. No new measured event was found in the reviewed passages. The manuscript commentary has not been exhaustively transcribed for observations.

## Reproduction

From research/ss-accuracy, run `python accuracy15.py` with the project dependencies. To regenerate the original file inventory and full-resolution leaf crops, add Pillow and use the following commands. The crop directory is optional. The script uses the original scan coordinates, without sharpening or generated strokes. The repository stores links and digests rather than large binaries.

```sh
curl -fL https://archive.org/download/raswhish12-12/raswhish12-12_orig_jp2.tar -o /tmp/whish.tar
curl -fL https://archive.org/download/raswhish12-12/raswhish12-12_scandata.xml -o /tmp/whish.xml
python accuracy15.py --originals /tmp/whish.tar /tmp/whish.xml --crops /tmp/whish-sides
bash ../../run_ss_only_checks.sh
```
