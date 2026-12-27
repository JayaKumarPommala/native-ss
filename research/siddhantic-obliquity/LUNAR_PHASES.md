# Can quarter Moons determine both lunar amplitudes?

**The historical estimates remain open.** The [14 source checks](../../benchmarks/ss-lunar-phases/evidence.csv) produced no dated, independent lunar direction at a usable phase. More importantly, even perfect measurements confined to exact mean quadratures would leave both of the models below ambiguous. The new calculation tests what information a set of observations would contain before reporting an amplitude.

## What the sources actually give

The [register](../../benchmarks/ss-lunar-phases/evidence.csv) lists the edition, passage, location, exclusion reason and link for each check. Several entries comment on the same rule. They are not independent observations.

- **Parameśvara.** I read the page images in Shukla’s [1957 edition](https://archive.org/details/suryasiddhanta-shukla) using the [previously identified scan](MANDA_KARNA.md). On printed p. 99 (PDF 90, right), X.10 corresponds to the atlas’s X.9. The gloss restricts this calculation to the first fortnight. Note 4 on this page concerns the preceding verse. VII.23 on p. 85 includes a correction for parallax in latitude. Burgess’s note on [VII.23](https://vishvasa.github.io/jyotiSham/observation/history/hindu/sUrya-siddhAntaH/sarva-prastutiH/07/) reports different textual treatment of that half verse. Neither gives a measured offset. VIII.14–19 on pp. 89–90 supplies a route through star conjunctions. XI.9–11 on p. 104 iterates a calculation of declination equality.
- **Raṅganātha.** The [Hall transcription](https://vishvasa.github.io/jyotiSham/observation/history/hindu/sUrya-siddhAntaH/sUrya-siddhAntaH_saTIkaH_BI/) on X.9, pp. 266–267, deduces the half-bright result at three signs by proportion. The Śaka date in the closing material of the [printed commentary](https://archive.org/details/dli.csl.5298) lacks an accompanying lunar sighting. [Mishra’s edition](https://archive.org/details/FlVG_shri-surya-siddhanta-with-gudhartha-prakash-sanskrit-tika-by-pt.-baladeva-prasad-mishra-1913-kh) likewise discusses drawing the appearance. These are related witnesses.
- **Kapileśvara and Burgess.** [Tattvāmṛta](https://archive.org/details/WaEz_surya-siddhanta-of-pt.-shri-kapileshwar-shastri-144-kashi-sanskrit-series) on X.9–15 discusses evening and morning visibility. [Burgess on X.9 and X.15](https://vishvasa.github.io/jyotiSham/observation/history/hindu/sUrya-siddhAntaH/sarva-prastutiH/10/) explains the bright and dark widths. The readings rely on the printed Burgess reprint and on OCR for the Mishra and Kapileśvara leads. No numerical observation has been accepted on OCR alone.
- **Whish MS 139.** The [Royal Asiatic Society record](https://royalasiaticcollections.org/south-indian-sanskrit-ms-137-whish-ms-139suryasiddhantavivara%E1%B9%87a/) identifies a Parameśvara witness, distinct from Whish MS 12. The [archive OCR](https://archive.org/stream/raswhish137-139/raswhish137-139_djvu.txt) sample around lines 4800–4829 is unusable. No reading or absence of observations can be established from this sample. A folio-level transcription remains open.

For elongation e in degrees on the drawing, the existing SS X.9, 14–15 rule gives bright width 12e/180 up to opposition and dark width 12(e−180)/180 thereafter. At 90° the result is six bright digits. At 270° it is six dark digits. Both follow from the supplied angle. Reversing these calculated widths would only return the input. A measured width would need an independently dated observation and an assessment of the drawing approximation.

Earlier [dated examples](../ss-accuracy/DATE_REVIEW_14.csv) and [eclipse and shadow checks](../../benchmarks/ss-lunar-reverse/evidence.csv) are retained separately. Almanac comparisons, manuscript copying dates and computed contacts supply no additional measured directions.

## Why the phase selection matters

These are diagnostic identities derived from SS angular variables. The harmonic model and numerical estimation are our analysis. No new term is attributed to a Sanskrit verse.

Let L, S, A and N be the mean Moon, Sun, lunar apogee and ascending node. Use the unchanged repository rates and epoch. Define D = L − S, M = L − A − 180°, F = L − N and T = 2(S − N). D is **mean** elongation. These grid times need not coincide with actual dichotomy, an observed quarter Moon, or an eclipse.

| Phase restriction | Longitude | Pole tilt |
| --- | --- | --- |
| Mean new or full Moon | sin(2D − M) = −sin M | 2F = T modulo 360° |
| Mean first or last quarter | sin(2D − M) = sin M | 2F = T + 180° modulo 360° |

A single row of the table makes the paired signals indistinguishable even if T visits every sector. Real observations displaced from the exact phases can break these equalities. The analysis must use their times.

We also tested a less restrictive model. At the four cardinal phases 2D + M and 2D − M have identical cosines and opposite sines. Similarly 2D + T and 2D − T become indistinguishable. Adding 45°, 135°, 225° and 315° breaks these particular coincidences. Other phase selections could work. Eight is a successful test design, without a claim of minimality.

## Reproducible test

1. The [analysis module](../../optimized/ss_accuracy/lunar_phases.py) schedules every 45° of mean elongation with exact rational arithmetic on the existing R94 nominal JD axis. This is a shared schedule for the two models.
2. For each center, use the Moon’s geocentric longitude and a local pole estimate. Take directions three hours before and after the center. Cross the center unit vector with the difference of the two surrounding vectors. The acute angle of the resulting normal to the ecliptic pole estimates the tilt. The time separation is an experimental sampling choice.
3. Analyze longitude minus mean L using an intercept, linear trend, and sine and cosine pairs of M and 2D − M. Analyze the pole angle similarly with 2F and T. The expanded designs also include 2D + M and 2D − T respectively. The trend absorbs slow frame drift within the window. Neither the trend nor any resulting coefficient changes an engine input.
4. Solve each design by reorthogonalized QR. Return the magnitude of the two target coefficients in degrees. Keep a result when the two target columns add two independent dimensions beyond the background terms and at least one residual degree of freedom remains. An ambiguous target, too few samples or a numerically unstable step returns null. A solution can still be sensitive to noise or other omitted harmonics.
5. Run the external control using Swiss Ephemeris 2.10.03 with Moshier, true geocentric directions, mean ecliptic of date, UT and proleptic Gregorian dates. The external control uses the same sampling times and analysis. It supplies no input to the SS prediction. These are synthetic results.

| Years | Mean quarters | Eight-phase centers | SS evection | Swiss evection | SS pole variation | Swiss pole variation |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 1500–1519 | 495 | 1,979 | 0.0000065° | 1.274127° | 0.0000871° | 0.134940° |
| 1800–1819 | 495 | 1,979 | 0.0000059° | 1.274090° | 0.0000763° | 0.135004° |
| 2011–2030 | 494 | 1,979 | 0.0000014° | 1.274964° | 0.0000603° | 0.135142° |

In 2011–2030, every 45° bin of T had at least 61 quarter samples. Both quarter-only estimates were still singular. The simpler four-phase analysis gave 1.221313° for Swiss evection. The expanded four-phase model cannot isolate evection. It can recover inclination variation, which is 0.135237° in this Swiss window. With eight phases the expanded estimates differ from the [earlier daily Swiss check](../../benchmarks/ss-manda-karna/summary.json) by about 0.000965° and 0.000075°. This comparison tests sampling and recovery within one ephemeris. The small SS results are finite-sample projections that include tabular and direction-difference effects. The [fixed-anomaly test](MANDA_KARNA.md) found no explicit solar modulation.

## Diagnosing a fit

The earlier solver stopped at the first dependent column. At the four cardinal phases in the expanded tilt model the background pairs coincide up to sign. Their combined rank, including the intercept and trend, is four. The target pair adds two independent dimensions. The old early return incorrectly suppressed six estimates. For longitude the background already spans all six dimensions, leaving no independent information for evection.

| Four-phase expanded fit | SS inclination variation | Swiss inclination variation | Evection |
| --- | ---: | ---: | --- |
| 1500–1519 | 0.000109° | 0.135057° | Ambiguous |
| 1800–1819 | 0.000057° | 0.135116° | Ambiguous |
| 2011–2030 | 0.000084° | 0.135237° | Ambiguous |

The [decision register](../../benchmarks/ss-lunar-phases/diagnostics.csv) records the window, source, phase set, model and channel. Each row gives sample and column counts, total rank, background rank and number of independent target columns. The run has 36 full-rank estimates, 6 recovered estimates and 54 ambiguous targets. A null estimate differs from zero amplitude.

| Status | Interpretation |
| --- | --- |
| OK | All columns are independent. |
| REDUNDANT_BACKGROUND | The two target components remain identifiable after redundant background columns are dropped. |
| TARGET_ALIASED | Other terms reproduce at least one target component. |
| ILL_CONDITIONED | A QR step falls below the stability threshold but above the roundoff threshold. Reported ranks are partial. |
| INSUFFICIENT_SAMPLES | No residual degrees of freedom remain. |
| NO_SAMPLES | No observations are available for this channel. |

For these bounded design columns the QR threshold is 1e−8 times the square root of the row count. Only columns within 64 machine epsilons times that square root are treated as redundant. These numerical safeguards leave the astronomical constants unchanged.

    PYTHONPATH=optimized python benchmarks/ss-lunar-phases/compare.py --log-level DEBUG --log-file lunar-phases.log

The comparison logs to stderr at INFO by default. Each SS_LUNAR_GRID identifies the window and model for the two SS_LUNAR_FIT entries that follow. DEBUG adds SS_LUNAR_DEPENDENT with the zero-based column and residual norm. SS_LUNAR_INVALID flags input problems. SS_LUNAR_SAMPLE_FAILED gives the simulated center JD, phase, source and zero-based index. The benchmark stages outputs until all windows succeed, then replaces each file individually.

For programmatic access, pass an empty dictionary as `diagnostics` to `estimate`. The library uses the `ss_accuracy.lunar_phases` logger and leaves configuration to the caller. The pole calculation checks both successive eastward steps, including at the 360° boundary. The caller must still supply equally spaced observations.

## What would close the historical question?

Look for a dated lunar position relative to a named star or a measured meridian direction, with time convention, site, signed offset, units and uncertainty. Preserve the original passage and distinguish measured inputs from calculated ones. Multiple independent phases are needed. A longitude series can test evection on its own. Pole recovery also requires signed out-of-plane information and local motion. The three-direction construction above is one way to obtain it. A single measured half disk cannot provide both.

For reduced measurements, call `lunar_phases.estimate` with increasing triples of nominal JD, longitude in degrees and optional local pole tilt in degrees. Use one geocentric frame and an interval with no branch crossing in longitude minus L. Use `pole` on three equally spaced longitude and latitude pairs. This API estimates numerical signals and does not authenticate provenance. The historical field stays null until independently sourced measurements pass review.

    export PYTHONPATH=optimized
    python -m unittest discover -s tests -p 'test_ss_lunar_phases.py'
    python benchmarks/ss-lunar-phases/compare.py

The first command after export uses only standard Python and replays the [5,937 centers](../../benchmarks/ss-lunar-phases/centers.csv). The last regenerates the CSV and [summary](../../benchmarks/ss-lunar-phases/summary.json) and requires pyswisseph 2.10.3.2. The archive preserves exact center times, the two phase coordinates, longitudes and estimated pole angles. Swiss outputs never enter the source register.
