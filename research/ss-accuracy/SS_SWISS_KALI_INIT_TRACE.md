# Kali initialization: frame, clock and lunar-node trace

**The 2026 eclipse discrepancies are not resolved.** The investigation found an instrumentation gap, a source-provenance error, and a large clock sensitivity. It does not establish a valid historical epoch conversion or identify a source-authorized physical correction. SS revolution constants, the native baseline and the production phase model remain unchanged.

## Verified errors and fixes

1. The previous benchmark called `initialize()` **before** starting structured logging. An exception during the Swiss call or phase inversion therefore escaped its JSONL trace. Initialization now occurs inside `diag.trace`, and the completed inputs and offsets are logged under `swiss_kali_eclipses.initialization`. A failure is recorded through the existing `.error` logger; no exception is suppressed.
2. The preceding report implied that a SWIEPH return flag proves all the lunar mean points came from the checked files. Swiss documents its **mean lunar node and apogee as separate analytical quantities**, with an adjustment interval of roughly 3000 BCE–3000 CE. The chosen 3102 BCE epoch is outside that interval. The flag alone does not authenticate those values at this epoch. The report now distinguishes file-backed Sun/Moon states from this mean-point provenance limitation. [Swiss documentation](https://www.astro.com/swisseph-download/doc/swisseph.pdf#page=20).

Neither fix changes the calculated source positions. The ordinary baseline from the trace reproduces the previous 2026 results within about one minute; a small solar-apsis numerical difference comes from the diagnostic's different speed-flag request.

## Controlled sensitivity experiments

All five scenarios initialize once at the same numerical nominal Kali JD and apply unmodified SS rates. The table shows SS phase root minus Swiss **greatest eclipse**; these are not like-for-like contact or phase errors. The machine-readable trace also compares NASA's rounded 2026 maxima. Swiss-model initialization and reference predictions are not independent observations.

| Kali interpretation | Feb solar | Mar lunar | Aug solar | Aug lunar |
|---|---:|---:|---:|---:|
| Prior Swiss UT interpretation | −793 min | −734 min | −655 min | −884 min |
| Same numerical JD interpreted as TT | +545 min | +603 min | +682 min | +453 min |
| Geometric rather than apparent state | −792 min | −734 min | −655 min | −884 min |
| Osculating rather than mean lunar node | −793 min | −734 min | −655 min | −884 min |

The Swiss ΔT model gives TT−UT **about 21.82 hours** at this nominal epoch. Treating the same number as TT and UT refers to different physical instants, and changes the later phase comparisons by approximately 22 hours. This is a clock-convention sensitivity, not an estimated uncertainty or evidence that either interpretation is historically correct. [NASA's discussion of ΔT](https://eclipse.gsfc.nasa.gov/SEhelp/rotation.html) explains the difficulty of reconstructing ancient Earth rotation. No particular ΔT value has been fitted to an eclipse.

The geometric/apparent substitution changes these phase comparisons by under one minute in this experiment. Replacing the mean node with the instantaneous node changes the paired 2026 source latitudes by roughly 4–5′, but does not change the phase roots: the existing longitude equations do not use the node. All four source instantaneous classifications remain as before in these controls. Neither result proves that other implementations or epochs are unaffected.

## Latitude and reference frame

At the nominal anchor, Swiss gives Moon latitude +66.13′. Initializing the SS 270′ lunar-latitude rule from the Swiss mean node gives +61.95′, a −4.17′ difference before any propagation. Using the Swiss osculating node instead gives +56.58′, a −9.55′ difference. A node and two longitudes therefore do not reproduce the reference latitude automatically, and a mean node is not the same physical quantity as an instantaneous crossing. The observations do not uniquely separate node definition, assumed plane, varying inclination, and source latitude approximation.

The J2000-plane control is deliberately **invalid for inference**: solar latitude is +5.54′ in that plane, and the solar-apsis API yielded the same displayed longitude as in the date-plane call while the luminary longitudes rotated. The script cannot establish a common plane for all inputs in that control; its apparently improved phase times must not be treated as a fix or physical prediction. A common longitude-zero rotation alone does not repair a plane mismatch.

## What remains

The source-supported Kali civil instant and its correspondence to UT or TT must be established with an explicit ancient time model and uncertainty; neither clock branch can be chosen by optimizing the 2026 events. A compatible common ecliptic plane, a source-justified mapping of the two apsides, and a directly supported node/latitude initialization also remain open. Then the full 2000–2026 test, solar shadow intersection, lunar penumbral classification, contact checks, and 2027 holdouts need rerunning. The sensitivity exercises are not permission to alter SS constants or reset other phases.

## Reproduce

```sh
PYTHONPATH=optimized SS_SWISS_EPHE_PATH=/path/to/ephe python benchmarks/ss-swiss-kali-init-trace.py --log /tmp/ss-kali-trace.jsonl --output /tmp/ss-kali-trace.json
PYTHONPATH=optimized python -m unittest discover -s tests -p 'test_ss_swiss_kali*.py'
```

Full per-case state, offsets, source latitude and four-event diagnostics are in [SS_SWISS_KALI_INIT_TRACE.json](SS_SWISS_KALI_INIT_TRACE.json). The diagnostic logger records initialization and event stages, including failures, without logging a fabricated observational uncertainty. The prior all-year result is preserved; its provenance wording was corrected.
