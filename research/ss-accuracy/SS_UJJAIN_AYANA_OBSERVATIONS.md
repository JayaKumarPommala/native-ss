# Ujjain: ayana sign, lunar declination and local eclipse evidence

**Result: an explicit commentary-supported ayana branch resolves an inconsistency in the orientation convention, and improves declination in the two examined cases. It does not resolve lunar latitude, contact times, local visibility or the ancient clock.** The baseline R94 core and all SS constants remain unchanged; the alternative is available only through the new opt-in `CommentarySubtractCore`.

## Source basis and implementation

[SS III.9–11, with the published translation and notes](https://wilbourhall.org/pdfs/suryaEnglish.pdf#page=35), describes a 600-cycle ayana, a folded `bhujā`, an ayana of three-tenths of that arc, and application with a direction-dependent sign. The existing [`ss_only.ayanamsa`](../../optimized/ss_accuracy/ss_only.py) exposes both first-correction conventions. The project's earlier [Parameśvara evidence](ACCURACY13_REPORT.md) records a **calculated**, not observed, +14° at 4,533 elapsed Kali years; under that report's declared zero-phase assumption, `SUBTRACT` gives +13.995°, while the default R94 orientation gives −13.995°.

The current R94 `ayana()` reproduces the `ADD` sign while the prior commentary checkpoint used `SUBTRACT`. This is a **demonstrable inconsistency between declared conventions**; it does not by itself authenticate a universal historical epoch, prove all manuscript readings, or make the SS convention physically equivalent to Swiss's ecliptic. The opt-in core delegates its correction to the existing `ss_only.ayanamsa(..., first_correction='SUBTRACT')`. It changes no revolution counts, sine tables, native baseline, lunar or solar phase root, mandocca or pāta. The alternate sign is never silently selected.

## Ujjain evidence

For **8 November 2022**, a [local news report](https://hindi.oneindia.com/news/ujjain/chandra-grahan-2022-kshipra-river-ujjain-madhya-pradesh-725534.html) describes activity in Ujjain after the eclipse. It does not provide a directly observed contact time, location-specific telescope measurement or uncertainty; it is contextual evidence of a local event, not a contact measurement. India's [Positional Astronomy Centre notice](https://www.pib.gov.in/PressReleaseIframePage.aspx?PRID=1874072&lang=2&reg=48) **predicted**, before the event, Ujjain moonrise at 17:43 IST and umbral end at 18:19 IST. Those are almanac predictions, not independent measurements.

For **3 March 2026**, the prior [Ujjain local comparison](SS_UJJAIN_ECLIPSE_VALIDATION.md) includes Swiss predictions, not a located, independently measured Ujjain contact record. The test site is 23.1764° N, 75.7655° E, elevation assumed 0 m. Neither case was selected as an independent measured contact calibration.

## Same-instant diagnostic

At Swiss's calculated local visible maximum in each case, the models are sampled at the same nominal UT-like JD. Values are **geocentric center** quantities; Swiss is a dynamical reference prediction, not a directly measured position. SS uses its fixed 24° declination rotation; Swiss uses its own equator/ecliptic-of-date, and the equality of the SS physical plane and the Swiss plane remains unverified.

| Local eclipse | Swiss geocentric lunar declination | R94 `ADD` | Opt-in `SUBTRACT` | Swiss geocentric altitude | R94 altitude | `SUBTRACT` altitude |
|---|---:|---:|---:|---:|---:|---:|
| 8 Nov 2022 | +17.104° | −0.206° | +16.766° | +0.577° | −9.077° | +0.216° |
| 3 Mar 2026 | +6.015° | +21.257° | +6.994° | +0.602° | +5.323° | +0.342° |

The two declination comparisons identify a promising orientation-convention problem. They do **not** show that the sign branch is a universally validated physical model. Each local maximum is Swiss-selected, both cases are near moonrise, and the apparent Swiss and source calculations have not been fully standardized for frame, time and observation. Actual visibility remains `UNKNOWN`, and no claim is made that an observer could see an eclipse from a particular horizon.

The lunar-latitude discrepancy remains: at the 2022 comparison instant, the source gives −0.031° against Swiss +0.301°; in 2026 it gives −0.069° against Swiss −0.434°. These are model-to-model comparisons in not-yet-certified equivalent planes, not independent measured errors. Neither change in ayana sign alters these source ecliptic latitudes.

## Eclipse contact check

Both source branches calculate the **same global umbral contact times** because the ayana orientation is not used in the IV mean-phase/opposition and umbral-contact solver. Relative to Swiss global contacts, rounded to minutes:

| Eclipse | U1 | U2 | U3 | U4 |
|---|---:|---:|---:|---:|
| 8 Nov 2022 | −49.60 | −52.83 | −45.01 | −48.23 |
| 3 Mar 2026 | −23.78 | −35.40 | +4.67 | −6.94 |

These are SS minus Swiss minutes for corresponding global umbral contacts. They are not local contact observations. The 2026 nonuniform residuals cannot all be eliminated by one fixed clock offset. The source drawing projection remains `UNKNOWN` in these runs, and no observation-calibrated correction has been introduced.

## Reproduce

```sh
PYTHONPATH=optimized SS_SWISS_EPHE_PATH=/path/to/ephe python benchmarks/ss-ujjain-ayana-observations.py --log /tmp/ss-ayana-observations.jsonl --output /tmp/ss-ayana-observations.json
PYTHONPATH=optimized python -m unittest discover -s tests -p 'test_ss_ujjain_ayana_observations.py'
```

The [JSON trace](SS_UJJAIN_AYANA_OBSERVATIONS.json) preserves both full source streams, reference data and contact comparisons. The case logger was corrected during development to log scalar values rather than non-JSON `Fraction` objects; the final run completed without logging serialization errors. Tests check the 4533 checkpoint, sign continuity at four quadrants, identical underlying source positions and contact equality, evidence labels and the IST offset. Swiss files and model provenance are documented in [the Ujjain validation](SS_UJJAIN_ECLIPSE_VALIDATION.md). The next valid step is an independently reviewed same-plane decomposition of the remaining lunar phase, latitude and shadow-size residuals, plus a dated Ujjain observation with measurable timing uncertainty if one can be located.
