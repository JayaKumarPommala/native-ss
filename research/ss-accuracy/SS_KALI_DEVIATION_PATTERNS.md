# Kali 0 to 2026: deviation and recurrence diagnostics

## Scope

This audit **recomputes summaries from the existing stored datasets**. It does
not run Swiss, treat Swiss values as observations, fit a correction, seed SS
from Swiss, or modify the SS baseline, epoch or constants. The modern
recurrence analysis is based on 334 previously calculated full-moon pairs;
it does not establish a cycle over the full historical interval.

The source comparison uses the unchanged R94 source path, original SS
revolution counts, declared jyā witness, and Swiss Lahiri as an independent
**model reference**. The numerical JD is treated as UT-like and a common
physical ecliptic and compatible mean-node definition are assumed. These
conventions are especially uncertain at the ancient starting epoch. Swiss is
a reconstructed ephemeris; none of these points is an individually dated
historical observation. At the ancient start, the previous audit reported that
evaluating the same numeric JD as TT rather than UT changes the phase residual
from −6.373° to +5.182°. This is an assumption sensitivity, not a measured
historical ΔT uncertainty.

The long series contains 187,295 samples at 10-day cadence through 2026.
Ancient time uncertainties and 10-day sampling, which may alias periodic
signals, prevent interpreting its residuals as a measured continuous error.
The most recent covered year is **2026**, not a new 2027 measurement.

## Long-term comparison

Signs are SS minus Swiss. At nominal Kali 0 the table gives the instantaneous
reference residual; for later rows the phase column is the sampled annual
mean and the pāta column is sampled on July 1, so the two columns are not
simultaneous positions.

| Time | Moon–Sun phase difference | SS pāta minus Swiss mean node |
|---|---:|---:|
| Nominal Kali 0, 3102 BCE | −6.37° | −13.73° |
| 2001 BCE | −3.88° | −9.27° |
| 1001 BCE | −2.03° | −5.51° |
| 1 BCE | −0.83° | −2.05° |
| 500 CE | −0.34° | −0.45° |
| 1000 CE | −0.04° | +1.08° |
| 1500 CE | +0.18° | +2.53° |
| 1900 CE | +0.14° | +3.62° |
| 2026 CE | +0.11° | +3.95° |

Astronomical year numbering is used in the source dataset (0 = 1 BCE,
−2000 = 2001 BCE). These are raw residuals, not a reset-to-zero drift. The
node residual changes by +17.67° between nominal Kali and the 2022 reference
opposition, ending near +3.94°; this arithmetic depends on the assumed common
node definition, physical plane and time mapping. It is not independent
evidence of the true 3102 BCE sky or a proof that any one SS rate is wrong.

The previous least-squares summaries estimate node residual slope
+0.3456°/century over astronomical years −3100–2026 and +0.2660°/century in
1800–2026. They are descriptive model-to-model fits, not constants or formal
uncertainties. The long-run mean phase slope was +0.1263°/century, whereas the
recent phase annual slope changes with the sampling window and cadence. An
annual mean is not the phase error of a particular eclipse.

## Recent repeated pattern

The [334-opposition dataset](SS_LAHIRI_PHASE_ANOMALY_HOLDOUT.csv) covers
2000-01-21 to 2026-12-24. Each row is the SS-minus-Swiss **calculated**
opposition-time difference, not an observed eclipse-contact difference.
Within this record:

| Separation | Mean elapsed time | Pairs | Correlation of residuals | Mean absolute difference |
|---|---:|---:|---:|---:|
| 6 full moons | 177.19 days | 328 | −0.779 | 80.22 min |
| 14 full moons | 413.43 days | 320 | +0.899 | 18.69 min |
| 28 full moons | 826.85 days | 306 | +0.917 | 16.05 min |

The +/− signs suggest a roughly alternating six-lunation pattern and
approximate similarities around 14 and 28 lunations. These lags were examined
after inspecting the data; pairs overlap and both models are common across
the dataset, so the correlations are descriptive, not independent statistical
certification. This does not demonstrate the same deviation pattern over
3102 BCE–2000 CE, nor that it repeats exactly.

In the unchanged SS mean-rate implementation, a synodic month is
29.530588 days and an anomalistic month is 27.554600 days. Fourteen synodic
months are 413.428231 days; fifteen anomalistic months are 413.318998 days,
a difference of approximately **157.30 minutes**. Thus the lunar
Moon–mandocca geometry is *nearly*, not exactly, repeated after 14 full moons.
It is consistent with investigating the existing manda path, but it does
not uniquely establish that mandocca or an SS formula is wrong; solar
geometry, node, clock and other terms also vary.

## Observations and corrective use

The 2025 telescope-observed U1/U4 data in
[SS_OBSERVED_DEVIATION_PATTERNS.md](SS_OBSERVED_DEVIATION_PATTERNS.md)
provide a direct measured-versus-source check at one modern eclipse. The
observed clock and visual-edge uncertainties were not supplied. They cannot
independently establish 5,000 years of drift or the 14-lunation reference-model
pattern.

A valid correction investigation should use earlier measured Sun–Moon
positions and clock uncertainties to initialize the separate observation
workflow, then test later independent eclipse times and geometry. Keep
phase/clock, node/latitude and shadow-duration residuals separate. Do not
promote a regression slope, the approximate recurrence, or a matching year
as a correction or evidence of the Kali epoch.

## Reproduce

`PYTHONPATH=optimized python benchmarks/ss_kali_deviation_patterns.py > /tmp/ss-kali-patterns.json`

The [machine-readable summary](SS_KALI_DEVIATION_PATTERNS.json) gives exact
sample counts and assumptions. The input and original calculation are
documented in [long-run drift rates](SS_LAHIRI_DRIFT_RATES.md) and
[phase and anomaly](SS_LAHIRI_PHASE_ANOMALY_HOLDOUT.md). Recomputed checks
verified the Kali endpoint, selected annual rows, 334 roots, gap continuity,
lag statistics and 14/15-cycle arithmetic. No new ephemeris was run.
