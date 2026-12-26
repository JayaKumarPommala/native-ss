# SS-ACCURACY-20 — independent source computations and outstanding-evidence gates

## Result and scope

This run extends the separate SS-only reference to **representative calculations in all fourteen chapters**. There are 1,488 arithmetic assertions, 4,746 independent one-sided derivative comparisons (both sides of every sampled point), 370 longitude-sector/conjunction and local Mars station bracket checks, 30 contact-fixture records (28 contact brackets and two window exclusions), and 58 native syzygy/pāta records. All assertions passed. All 125 registered formula groups were reviewed: 52 have representative independent arithmetic or an additive diagnostic documented here; 73 retain prior source fixtures only. This is not exhaustive validation of every formula branch.

No ICRE, modern ephemeris, bīja, fitted constant, historical date conversion, or altered source reading. Existing source profiles, baseline, frozen data and benchmark evidence are preserved. The additive profile **SS_SOURCE_RULES_V20** makes the new operations accessible via the same source-accuracy API and does not silently prefer a witness.

## 1. Planetary motion and the Mars discrepancy

The new chain-rule implementation differentiates the normalized source epicycle stages, including variable circumference, inverse-jyā slopes, reference motions, hypotenuse and sequential half corrections. At exact knots, it exposes left and right derivatives separately. The root's derivative refers to the ideal 60-digit approximation, not the rounding staircase. Independent second-order one-sided secants from the 70-digit reference agree within **1.1033×10⁻¹³ arcmin/day** across 4,746 samples. This is numerical agreement only.

Both source daily-motion interpretations are independently exposed: II.50–51 literal trijyā and Raṅganātha's final equation cosine. Among the 3,390 five-planet samples (339 per planet and witness), their sign disagreements with the longitude derivative are 112 and 16 respectively; the literal commutation rule has 62. Thus the commentary reading substantially improves internal agreement, but does not establish observed accuracy or eliminate all discrepancies. The motion taxonomy has an explicit native-time context operator; Kamalākara trend context and Parameśvara prior-arc context are separate. Unknown ties are not invented.

A 730-day, quarter-day scan across the five planets and two witnesses finds 52 direction transitions, 34 of which cross table-segment boundaries. Each candidate is independently sign-checked with one-sided secants. Same-direction one-to-one matches within 30 days:

| Rule | Matched of 52 | Mean absolute difference, days | Maximum, days | Mean on the 46 common matches |
|---|---:|---:|---:|---:|
| Literal trijyā | 48 | 4.2411 | 20.8329 | 3.5446 |
| Raṅganātha cosine | 50 | 1.3276 | 6.3358 | 1.0951 |
| Commutation threshold | 48 | 2.9356 | 7.6237 | 2.7381 |

The 46 common-match comparison avoids interpreting different match sets as a direct accuracy ratio. None of these offsets is measured from the sky. All station searches remain sampled, so there can be shorter undetected reversals.

### Mars root cause and correction to Accuracy-19's sampling conclusion

| Witness | Smooth change | Inverse-jyā knot sign change | Smooth change |
|---|---:|---:|---:|
| GRETIL | 1872267.349431402 | 1872268.119783883 | 1872269.105703579 |
| Raṅganātha recurrence | 1872267.053674946 | 1872268.141415840 | 1872268.797861886 |

Both witnesses exhibit the extra pair; the previous daily sampling missed it in the recurrence witness. The discontinuity occurs in the fourth śīghra inverse-jyā at equation −30°, ordinate −1719. Both tables share this knot and the neighboring increments 199 and 191. This is not caused solely by their differing 3179/3177 and 3401/3409 entries. Continuous sine sensitivity has a single sampled reversal in this short interval, but is not a source-table substitution or empirical correction. The new event classifications label smooth zero brackets and knot sign changes, rather than conflating both with a physical station. The full derivative curve and source rate variants remain separate.

## 2. Event and eclipse operations

- Native nonlinear crosses for tithi, karaṇa, nakṣatra, yoga, solar signs, conjunction and opposition; return time brackets, signed endpoint residuals, native axis and explicit coverage limits. Longitude conjunction is not apparent disk overlap.
- Daylight, polar cases, source declination, apparent local sunrise/sunset nāḍī and noon shadow with a frozen solar declination. Not civil/UTC timestamps or refraction-aware sunrise.
- Coupled IV/V local contact equation: at each time offset evaluate longitude separation and latitude (with explicit solar lambana/avanati inputs), then intersect disc radii. With frozen source rates, diameters and fixed dṛkkṣepa, every jyā knot splits the search window into affine component cells. Squared separation is quadratic on each. Exact rational splitting at the minimum detects both roots and exact tangencies, including contacts even when a middle seed is absent. Solar uses the constant 60-digit radical midpoint as a declared approximation. Completeness is for this piecewise-rational diagnostic window, not the historical sequential staged pipeline or the physical sky.
- Native syzygy brackets drive source lunar contacts and solar geocentric screenings, retaining the explicit tiny alignment adjustment for the anchored contact input only. 24 native lunar oppositions (four checked temporal contacts), 26 new moons with geocentric screening only, and eight XI pāta equality cases passed the independent reference checks. The 30 synthetic contact fixture records are separate from these native events. Solar observer geometry is not inferred.

## 3. Chapter and group ledger

[Independent assertions by chapter](CHAPTER_REFERENCE_20.csv) and [summary](SUMMARY_20.json) detail the counts and tolerances. Chapter VIII checks the dhruvaka encoding, not actual star identification; IX checks ascensional elongation, not observed visibility; XIII checks source geometry and vessel counts, not the physical drive or actual hole size. All 125 groups are explicitly listed in [formula scope](FORMULA_SCOPE_20.csv). The original 170 chapter-operation fixtures and 40 atomic fixtures remain in the prior test suite.

The [26-link register](LINK_SCOPE_20.csv) preserves the former dispositions and 161 outstanding historical marker occurrences. Five links already complete within source boundary remain complete, five have new additive calculations, ten require independent observation and six require additional source input/text evidence. No legacy markers or missing observer records are silently overwritten. Whish MS 12 direct authentication remains 0/500: the six catalogue comparisons remain indirect. No chapter is manuscript-critically or observationally certified.

## 4. Independent observational accuracy

A native-axis observation holdout scorer accepts caller-declared measured longitudes/latitudes, provenance, site, coordinate mapping and stated uncertainty. It rejects computed ephemeris comparators and never fits offsets. The scorer cannot authenticate the measurements or native epoch/frame alignment itself. No dated independent observations have been admitted in this run; the prior [dated review](DATE_REVIEW_14.csv) labels the historical worked calculations and almanacs as non-independent. No physical sky error or certification percentage can honestly be assigned. Additional measured sky targets and dated independent provenance must be obtained to complete that gate.

## 5. References (SS and its commentaries only as computational authorities)

- [Sūrya Siddhānta Sanskrit, GRETIL](https://gretil.sub.uni-goettingen.de/gretil/corpustei/transformations/html/sa_sUryasiddhAnta.htm): I.29–58 epoch/phase; II.15–22 jyā (II.20–21 GRETIL numbers 3179, 3401), II.28–57 geometry/motion, II.60–69 day and divisions; III.9–10,33–36 corrections/shadow; IV.1–23, V.7–17 contacts; VI.14–22 drawing; VII.2–6 conjunction; VIII.1 polar longitude; IX.2–16 rising; X.2–15 horns/rising; XI.1–2,14–15,19 pāta; XII.42–67 day geometry; XIII.3–23 instrument; XIV.4–11 solar arcs.
- [SS chapter II with Parameśvara, Raṅganātha and Kamalākara](https://vishvasa.github.io/jyotiSham/observation/history/hindu/sUrya-siddhAntaH/sarva-prastutiH/02/): II.15–22 table, II.12–14 motions, II.48–49 approximate daily increment, II.50–51 Raṅganātha's equation cosine (and Parameśvara's last hypotenuse), II.53–55 stations. The commentary alternative improves consistency without changing position.
- [SS with Raṅganātha, Hall edition](https://vishvasa.github.io/jyotiSham/observation/history/hindu/sUrya-siddhAntaH/sUrya-siddhAntaH_saTIkaH_BI/) and [existing full bibliography](REFERENCES_15.md); source witnesses remain distinct. [Accuracy-18](ACCURACY18_REPORT.md) preserves the Whish and earlier independent-observation evidence boundary.

## 6. Reproduction

```sh
PYTHONPATH=optimized python research/ss-accuracy/independent_accuracy20.py
PYTHONPATH=optimized python research/ss-accuracy/station_audit20.py
PYTHONPATH=optimized python research/ss-accuracy/scope20.py
PYTHONPATH=optimized python -m unittest discover -s tests -p test_ss_accuracy20.py -v
bash run_ss_only_checks.sh /tmp/ss20-check
python site/build.py --output /tmp/ss20-site
```

Operations via `mode=source_accuracy`, `profile=SS_SOURCE_RULES_V20`: longitude_motion, motion_class_context, station_crossings, phase_crossings, horizon_day, anchored_contacts, native_eclipse_candidates, observation_holdout. All input coordinates are explicit native rational values.

Full regression: 174 tests pass (33 recovered, 141 SS including seven new tests); 1,572,064 numeric values, 167,680 additional batched chart values, 22 inverse cases and 2,000,000 generated seeds match baseline. The static reader builds all 14 chapter pages. Baseline, data, and benchmark trees are unchanged. Fixture passes do not confer astronomical certification.
