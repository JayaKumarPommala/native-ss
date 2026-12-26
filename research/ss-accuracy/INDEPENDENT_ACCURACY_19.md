# SS-ACCURACY-19 — our independent astronomical reference

## Scope and evidence boundary

The separate reference implements the declared Sūrya Siddhānta (SS) chapter I–II planetary position rules from scratch, with no native-ss imports, shared implementation functions, fitted parameters, bījas, external ephemerides or observations. Its constants and interpretation are those of the declared source profiles, so shared textual or model errors are possible. This establishes independent computational agreement, not independent empirical astronomical accuracy. No remaining manuscript authentication or all-chapter observational certification is promoted by this experiment.

The reference uses exact rational modular phases, 70-decimal-digit calculations, a 96-cell explicitly extended circular jyā table, an independent inverse, normalized epicycle triangles, the four-stage corrections, and latitude formulas. The harness selects the existing TRIJYA traditional daily-motion branch. The optional continuous-sine comparison changes only the trig evaluation, not the astronomical model or constants; it is a mathematical sensitivity test, not an observational reference or a proposed replacement for the text.

## Position reproducibility

1,371 distinct native Kali civil-day coordinates (0 to 1,873,000): 512 broad-grid samples, 731 consecutive days, and 128 deterministic fractional-day samples. The two declared table variants and seven position-bearing grahas produce 19,194 states, 57,582 position-field comparisons (42 aggregate rows). All sampled mean longitudes, true longitudes and latitudes agree within the research threshold of 10⁻⁴⁰ arcseconds. Maximum arithmetic disagreement: 7.762443540105044 × 10⁻⁵⁵ arcseconds. This is a numerical precision result only; it does not establish physical accuracy at that scale.

Maximum longitude difference from the continuous-sine mathematical sensitivity variant, arcseconds:

| Graha | V4 declared | UNVE R94 declared |
|---|---:|---:|
| Sun | 18.1061 | 5.0001 |
| Moon | 41.3106 | 14.8992 |
| Mercury | 137.6765 | 88.9394 |
| Venus | 325.1240 | 171.0388 |
| Mars | 391.1532 | 142.0735 |
| Jupiter | 119.6374 | 43.5067 |
| Saturn | 115.7900 | 44.3849 |

These maxima are sampled, not rigorous global bounds. Both table variants are retained; neither has been authenticated as a unique original reading.

## Motion consistency

Compare the traditional daily-motion result (II.47–51) and the literal retrograde commutation rule (II.52–55) against the symmetric derivative of the separately calculated true longitude, at h=1/10,000 native day. The tabular curve is piecewise smooth; locally a derivative may jump at a knot. A sign transition is not necessarily a continuous zero. The 731-day dense interval is 1,872,000–1,872,730; daily sign changes are bisected, so brief reversals contained inside one daily interval may be missed. Each transition can be matched to at most one same-direction transition within 30 days. Differences are internal model discrepancies, not observed station errors.

| Graha | V4 traditional motion sign mismatches / 1,371 | R94 traditional motion sign mismatches / 1,371 | V4 commutation mismatches / 1,371 | R94 commutation mismatches / 1,371 |
|---|---:|---:|---:|---:|
| Sun | 0 | 0 | n/a | n/a |
| Moon | 0 | 0 | n/a | n/a |
| Mercury | 46 | 46 | 12 | 12 |
| Venus | 35 | 35 | 30 | 30 |
| Mars | 69 | 71 | 21 | 20 |
| Jupiter | 27 | 27 | 49 | 49 |
| Saturn | 10 | 12 | 24 | 22 |

Across the two variants, 50 daily-bracketed derivative transitions emerged. Each of the two source-based station methods matches 48 transitions under the one-to-one rule. For matched transitions, mean absolute differences are 4.2774 days (bhukti) and 2.9355 days (commutation); maxima are 22.1583 and 7.6237 days respectively. The unmatched events are concentrated in the V4 Mars case.

The V4 Mars longitude derivative exhibits an extra brief reversal near native days 1,872,268–1,872,269, confirmed by direct quarter-day sampling. R94 does not have those extra daily sign transitions in this interval. Both the original rules and the independently derived motion must remain distinguishable; this is a reason to investigate the table and motion commentary, not silently alter either.

## Sources

- [Sūrya Siddhānta, Sanskrit (GRETIL)](https://gretil.sub.uni-goettingen.de/gretil/corpustei/transformations/html/sa_sUryasiddhAnta.htm): I.29–44 revolution counts and time base; I.45–58 elapsed time and epoch; I.68–70 apsidal and nodal revolutions; II.15–22 jyā and epicycle rules; II.29–45 planetary stages; II.47–55 traditional motion and station rules; II.56–57 latitude.
- [Sūrya Siddhānta with Raṅganātha commentary, Hall edition transcription](https://vishvasa.github.io/jyotiSham/observation/history/hindu/sUrya-siddhAntaH/sUrya-siddhAntaH_saTIkaH_BI/) — same verse loci, commentary context.
- [Existing source catalogue](REFERENCES_15.md) and [prior certification boundaries](ACCURACY18_REPORT.md).

## Reproduce

From root, install requirements, then:

```sh
PYTHONPATH=optimized python research/ss-accuracy/independent_accuracy19.py
PYTHONPATH=optimized python -m unittest discover -s tests -p test_ss_accuracy19.py -v
bash run_ss_only_checks.sh /tmp/ss19-check
```

See [numerical comparisons](INDEPENDENT_ACCURACY_19.csv), [motion signs](MOTION_CONSISTENCY_19.csv), [station comparisons](STATION_CONSISTENCY_19.csv) and [summary](INDEPENDENT_SUMMARY_19.json).

## Regression

All 167 tests passed (33 recovered, 134 SS including three new independent-reference tests). The frozen baseline and optimized engine agree in 1,572,064 numeric comparisons, 167,680 additional batched chart values and 22 inverse cases. Baseline, data and benchmark trees are unchanged.

## What remains

- Independently derive and cross-check chapter III–XIV calculations, including observationally meaningful event and instrument outputs, with distinct source profiles.
- Empirical accuracy requires independent, time-stamped measured sky quantities, with place, time scale, reference frame, uncertainties, and no parameter tuning on the validation set. SS/commentaries can continue to be the only computational authorities; measured sky evidence must remain a separate validation input. Without that evidence, report observational accuracy as unmeasured.
- Whish manuscript adjudication and outstanding operation prerequisites from SS-ACCURACY-18 remain separate work.
