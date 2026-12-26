# SS-ACCURACY-16

## Dependency handling and source limits

All 170 chapter-operation fixture comparisons passed across 14 chapters. Five false dependency conflicts fell to zero. The evaluator now distinguishes eclipse classification PARTIAL and candidate PARTIAL_CANDIDATE in their named fields from unresolved status values. Other partial results still block dependencies. See the [trace](DIAGNOSTICS_16.jsonl) and [validation log](VALIDATION_16.log).

All [26 flagged links](LINK_REVIEW_16.csv) still carry at least one nested limitation on the original inputs. The [field audit](FIELD_REVIEW_16.csv) categorizes 190 occurrences including repeated results. Of these, 110 need observations, 34 reach the source's limits, 20 lack inputs, 20 reflect geometry, four are excluded candidates, one requires a calibration recipe and one asks for an identification outside SS. These counts do not represent distinct numerical failures.

The opt-in SS_SOURCE_REVIEW_V16 review operation accepts a standalone V9 step and optional context. It preserves the original result alongside reasons and supplemental calculations. Supply motion trends or station context, paired appearance evidence, shadow or clock readings, or armillary parameters where applicable. See [supported arguments](../../optimized/ss_accuracy/resolution.py) and [tests](../../tests/test_ss_accuracy16.py). Predicted visibility and colour cannot establish what observers saw. Independent observational certification remains open for all 14 chapters.

## Whish MS 12(1)

[Document references](REFERENCES_15.md) · [Catalogue excerpts](WHISH_READINGS_15.md) · [Verse register](WHISH_VERSES_15.csv) · [Side hashes](SIDES_16.csv) · [Candidate bands](LINES_16.csv)

The verified scan archive yielded 44 candidate sides and 413 estimated horizontal bands. Bands can contain blank regions or fragments. The [44 component probes](GLYPH_PROBES_16.csv) use a [pinned Grantha classifier](https://huggingface.co/mahendra189/grantha-vision-ocr/tree/ba35c77359727df391eebd4d88e2ab1d4e354b61) solely as a technical aid. Its 40 isolated labels cannot transcribe dependent vowels, conjuncts or full lines. No probe was promoted to a reading. Six catalogue parallels and 494 unaligned records leave **0 of 500** independently authenticated against the leaves.

Open whish.html in the generated site. If remote previews fail, select the verified local PNGs over HTTPS or localhost. Enter Grantha, select bands in reading order, mark uncertainty with ? and export before closing the tab. The importer checks band identifiers and hashes and compares transliterated drafts to the working text. A match still requires independent image review. The browser test used a synthetic draft.

## Reproduction

From the repository root with project dependencies, NumPy, SciPy and Pillow installed, choose a fresh trace path. Use the original JP2 archive and scan XML from the [manuscript inventory](CAPTURES_15.csv) and model.safetensors from the pinned revision for the optional probes.

```sh
bash run_ss_only_checks.sh /tmp/ss16-check
python site/build.py --output /tmp/ss16-site
cd research/ss-accuracy
python diagnose.py /tmp/ss16-trace.jsonl
python accuracy16.py
python -c 'from pathlib import Path as P; from accuracy15 import images; images(P("original.tar"),P("scan.xml"),P("sides"))'
OPENBLAS_NUM_THREADS=1 python grantha16.py --sides sides --weights model.safetensors
python grantha16.py --readings whish-readings.csv
```

The final command needs an exported draft and writes COLLATION_16.csv. The review uses the original SS15 trace to detect changes to the flagged set.
