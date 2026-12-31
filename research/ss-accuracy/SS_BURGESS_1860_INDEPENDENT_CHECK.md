# Burgess 1860: calendar boundary, inner durations and observed eclipse

**Result:** The printed day can be selected operationally for the worked example because it is the source-model midnight preceding that model's full Moon. The literal 14-tithi computation gives the following midnight, after the modeled full Moon. This resolves **which candidate satisfies the example's stated midnight requirement**, but not why the text's 14-tithi input and printed day differ. The inner-duration mismatch is explained in the examined reprint by a printed arithmetic discrepancy. No SS constant, epoch, original algorithm or baseline was changed.

## 1. Calendar boundary

The 1935 reprint scan (PDF pp. 392–393, printed pp. 339–340; SHA-256 `f765db0ab38947af21e394d2ceac308712d05d571e01b7827128c13656d2d231`) was re-examined. The example asks for **mean midnight next preceding full Moon**, identifies 4,960 years, 10 months and 14 days, and prints Kali day 1,811,981. The original 1860 journal impression was not collated; this is a check of the reprint.

The existing SS I.48–50 mean-count arithmetic returns 1,811,982 for those elapsed inputs. Using the printed day and Burgess's `.42453` sidereal-day meridian correction, versus the literal-count day and the **same** correction, gives:

| Candidate local mean midnight | Source full Moon relative to it | Satisfies “midnight next preceding”? |
|---|---:|---|
| Printed Kali day 1,811,981 | +21.962 hours | **Yes**, for this source-model full Moon |
| Literal 14-tithi result 1,811,982 | −2.038 hours | **No**, for that same source-model full Moon |

This is a conditional, model-internal selection of the relevant preceding midnight; it is not independent proof of Kali 0, a universal rule to subtract one day, or proof that Burgess made a typographical error. Strict calendar replay correctly continues to report the literal conflict. The [earlier calendar audit](SS_CALENDAR_AUGUST_2026_AUDIT.md) separately traces mean and true tithis at Ujjain and Washington: the source-model true 14th-tithi boundary is about 10.89 nominal minutes after the printed Washington midnight, whereas the mean boundary occurs earlier. This is a plausible reason the civil date label and elapsed true tithis could diverge; the text does not establish that this is Burgess's actual reasoning, and a local true tithi must not be inserted into the mean-count algorithm without additional support.

## 2. Inner-duration arithmetic

The reprint (PDF p. 401, printed p. 348) displays the inner half-difference as **27′55″** and its square as **724**. Direct arithmetic gives `(27 + 55/60)² = 779.3403 arcmin²`. Using Burgess's printed 724 with his contact latitudes approximately reproduces the printed inner half-durations; using the correct square and repeating the contact-latitude calculation gives:

| Inner contact | Printed half-duration | Corrected, iterated source result |
|---|---:|---:|
| Immersion | 1.7083 sidereal ghaṭī | 1.8088 sidereal ghaṭī |
| Emergence | 1.4944 sidereal ghaṭī | 1.6002 sidereal ghaṭī |

The existing source rule already computes the square and repeats the latitude-dependent calculation. [Raṅganātha's commentary on IV.15](https://indike.org/pramana/in.astro.siddhanta.early.suryasiddhanta!ranganatha.4.15) describes updating the Moon and node and repeating the contact calculation. The corrected values above are **conditional source-model results**, not observed contacts. The scan establishes a wrong number in the checked reprint; it does not establish who introduced it or how it appeared in an uncollated original printing.

## 3. Independent 1860 observation and Swiss reference

Norman Pogson's [contemporary Hartwell Observatory report](https://academic.oup.com/mnras/article-pdf/20/5/218/2967393/mnras20-0218.pdf) records lunar crater shadow-edge observations for the same eclipse. Its table gives February 6 G.M.T. times of 13–15 hours. The following labels interpret those as **noon-based astronomical GMT**, so 15:14:14 on the astronomical February 6 is February 7 at 03:14:14 mean GMT. This is a transparent historical-time interpretation, not a claim that 1860 GMT was modern UTC. The [US Naval Observatory](https://aa.usno.navy.mil/faq/UT) documents noon-start astronomical GMT before 1925. Pogson says the edge was indefinite and he could not observe whole-Moon first or last contact. The table's seconds are not a quantified uncertainty.

| Event | Mean-GMT civil-date label or nominal model label | Evidence |
|---|---|---|
| Aristarchus ingress bisected | Feb 7 01:09:55 | Pogson observed crater edge |
| Grimaldi cleared | Feb 7 02:55:17 | Pogson observed crater edge |
| Aristarchus egress bisected | Feb 7 03:14:14 | Pogson observed crater edge |
| Picard egress bisected | Feb 7 03:47:44 | Pogson observed crater edge |
| SS corrected-model total interval | Feb 7 02:21:02–03:42:38 | Conditional nominal UT-like model |
| Swiss eclipse | Partial; greatest Feb 7 02:29:36 UT | Computed reference, not an observation |

The Grimaldi and Aristarchus retreating-edge readings occur inside the **source's predicted totality interval** if its nominal axis is treated as GMT-like. A shadow edge moving across a lunar crater during that interval is inconsistent with the model's whole-Moon-total classification under the stated comparison conventions. They are not U1/U2/U3/U4 observations, and the report supplies no measured shadow-edge error interval. Swiss classifies the event partial, consistent with Burgess's own published description; its calculated opposition is approximately **28.84 minutes before the source opposition** under the nominal-time hypothesis. This is a model comparison, not an independently observed opposition.

The [2025 independent U1–U4 comparison](SS_INDEPENDENT_ECLIPSE_READINGS.md) remains a separate modern test: its clock and visual-edge uncertainties are also not stated. Neither event uniquely identifies a faulty node count, phase, frame or shadow constant. The historic observations do, however, provide direct evidence that the reported 1860 shadow behavior is inconsistent with the conditional source totality interval.

## Disposition

- **Operational calendar choice:** printed day is the preceding source-model midnight; the historical origin of the one-day arithmetic mismatch remains unresolved.
- **Inner-duration discrepancy:** the checked reprint's 724 is inconsistent with its own 27′55″ and explains the duration difference; corrected source iterations are reported above.
- **Independent observational and Swiss check:** the 1860 crater-edge report and Swiss partial classification disagree with the conditional source totality. The physical cause remains unresolved and must not be fitted by changing constants.

## Reproduce

```sh
PYTHONPATH=optimized SS_SWISS_EPHE_PATH=/path/to/ephe python benchmarks/ss-burgess-1860-independent-check.py --log /tmp/ss-1860-check-new.jsonl --output /tmp/ss-1860-check-new.json
PYTHONPATH=optimized python -m unittest discover -s tests -p 'test_ss_burgess_1860_independent_check.py'
```

The log filename must be new. The [JSON trace](SS_BURGESS_1860_INDEPENDENT_CHECK.json) retains both candidate midnights, source and Swiss results, printed/corrected arithmetic and the observed-feature time conversions. No observational or Swiss values initialize the source.
