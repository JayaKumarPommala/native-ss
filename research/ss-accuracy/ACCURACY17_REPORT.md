# SS-ACCURACY-17

## Source operation review

Replayed all 26 flagged chapter-operation links from SS16 and preserved all 190 marker occurrences. Four of the original links have complete results within their declared source scope: two pāta searches that correctly reject candidate configurations, the fixed-latitude eclipse half duration with no real inner seed, and the source star selector without a modern identifier. Nineteen other geometry occurrences are still open; an initial negative seed in a moving model does not prove absence of a later contact.

| Disposition | Marker occurrences |
|---|---:|
| Independent observation required | 110 |
| Source text limit | 34 |
| Declared input required | 20 |
| Geometry branch open | 19 |
| Valid excluded candidate | 4 |
| Valid negative radicand (fixed input) | 1 |
| Outside declared SS scope | 1 |
| Source calibration recipe available | 1 |

Four links have only terminal dispositions; 22 still contain open source dependencies or evidence conditions. The calibration recipe is available but does not certify clock accuracy. The new opt-in SS_SOURCE_REVIEW_V17 profile preserves all V16 and V9 results, including unknowns.

The native armillary supplement accepts an explicitly declared SS elapsed-day epoch and motion-radius branch. II.56–57 corrected nodes and the instantaneous frozen latitude amplitude R × maximum latitude / final hypotenuse provide the six planetary drawing parameters. The Mercury and Venus argument is śīghrocca, while the other bodies use true longitude. This is a schematic at one instant, not a physical rigid-plane model. The test with 1811981 elapsed days exercises all six paths. The original fixture did not specify an epoch, so that fixture remains open. Additional stellar declinations still require supplied evidence. No constants or baseline outputs were altered.

See [operation register](LINK_REVIEW_17.csv), [field register](FIELD_REVIEW_17.csv), [SS16 references](REFERENCES_15.md) and [SS16 report](ACCURACY16_REPORT.md).

## Whish MS 12(1) manuscript

The [Royal Asiatic Society description](https://royalasiaticcollections.org/south-indian-sanskrit-ms-012-whish-ms-12-kamadogdhri/) identifies Grantha script and explicitly notes substantial differences from Hall's edition. Therefore the printed text is not a valid target for forced OCR completion. The source is the root-text portion of Whish 12, distinct from Tammayajvan's commentary in the second hand.

All 44 PNGs and 413 estimated bands passed hash checks against SS16. The 44 component probes yielded 35 disagreements and nine unanimous but unverified suggestions. The revised inference compares the legacy binary image, square-padded binary image, locally background-corrected grayscale and square-padded raw grayscale for one component per side, if available. Unanimous proposals remain unverified; disagreement causes abstention. This is a preprocessing and uncertainty-handling improvement, not a measured increase in character recognition accuracy. It does not recognize compounds, dependent vowels or full sequences. See [glyph diagnostics](GLYPH_VIEWS_17.csv) and the [500-verse queue](WHISH_VERSES_17.csv). The six catalogue excerpts are retained as catalogue evidence; no direct authentication has been asserted. The line bands are candidate image regions, not an independently verified verse alignment.

Technical model: [Grantha ViT pinned revision](https://huggingface.co/mahendra189/grantha-vision-ocr/tree/ba35c77359727df391eebd4d88e2ab1d4e354b61), SHA-256 verified as in SS16. The model is a transcription aid only, not an astronomical or textual witness.

## Validation

159 regression tests passed (33 recovered, 126 SS). Exact baseline parity covered 1,572,064 numeric values, 167,680 batched chart values, 22 inverse cases and 2,000,000 generated seeds. See the [validation log](VALIDATION_17.log) and [diagnostic trace](DIAGNOSTICS_17.jsonl).

## Reproduce

From the repository root, with the existing SS test dependencies and Pillow installed:

```sh
bash run_ss_only_checks.sh /tmp/ss17-check
python research/ss-accuracy/diagnose.py /tmp/ss17-trace.jsonl
cd research/ss-accuracy
python accuracy17.py
OPENBLAS_NUM_THREADS=1 python grantha17.py --sides /path/to/verified/crops --weights /path/to/model.safetensors
cd ../..
python site/build.py --output /tmp/ss17-site
```

The earlier SS16 transcription desk and collation tool remain available for diplomatic readings. An original scan and exact manually checked Grantha reading, including any variants and extra verses, are required before closing a verse. Independent astronomical certification remains open for all 14 chapters.
