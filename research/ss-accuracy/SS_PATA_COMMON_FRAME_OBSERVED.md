# Lunar pāta: assumed-frame decomposition and eclipse cases

**Finding: under the declared SS SUBTRACT ayana convention, the recent Sun-relative pāta discrepancy separates into a roughly +2.6° node difference and a −1.4° to −1.8° solar difference. The remaining Moon–node mismatch and eclipse contacts are not resolved.** This is a reference-frame hypothesis, not proof of a physical node error, a newly observed epoch or a correction to SS constants.

## Source and frame assumptions

The received SS [I.29–34](https://indike.org/pramana/in.astro.siddhanta.early.suryasiddhanta.1) count gives 232,238 retrograde lunar-node revolutions per mahāyuga. Existing creation arithmetic gives mean pāta 180° at the declared Kali 0 and −0.0529848123° per civil day. The Julian-day-to-UT relationship remains an assumption; the source model's Kali start is not an independently observed conjunction. [II.56–58 with Raṅganātha's reading](https://indike.org/pramana/in.astro.siddhanta.early.suryasiddhanta!ranganatha.2.57) covers the latitude and node relationship.

This audit applies the pre-existing, explicitly opt-in SS III.9–11 `SUBTRACT` ayana convention for presenting source longitude on a presumed tropical-like axis. Its conditional support from the Parameśvara 4533 example is documented in [SS_UJJAIN_AYANA_OBSERVATIONS.md](SS_UJJAIN_AYANA_OBSERVATIONS.md). **Neither that source comparison nor this numerical audit establishes that the SS and Swiss planes or longitude origins are physically identical.** Swiss apparent ecliptic-of-date positions and analytical mean-node values are model reference quantities, not observed nodes. TT–UT, geometric/apparent and mean/osculating differences remain. Comparing absolute longitudes in this assumed frame is conditional.

## Three eclipse cases

Values are **SS minus Swiss** in degrees; the SS node and Sun each receive the same SS ayana correction before the assumed-frame comparison. The 2019 sample is the timed Seville flash; the 2022 and 2026 instants are Swiss-calculated oppositions, not directly measured contact times.

| Case | Node residual | Sun residual | Node−Sun residual | Moon residual | Moon−node residual | Swiss true−mean node |
|---|---:|---:|---:|---:|---:|---:|
| 21 Jan 2019 flash | +2.607° | −1.538° | +4.145° | −1.918° | −4.525° | +0.282° |
| 8 Nov 2022 opposition | +2.621° | −1.843° | +4.464° | −1.403° | −4.024° | +0.362° |
| 3 Mar 2026 opposition | +2.633° | −1.431° | +4.064° | −1.264° | −3.897° | +0.069° |

The test checks the circular identities `Δ(node−Sun) = Δnode − ΔSun` and `Δ(Moon−node) = ΔMoon − Δnode`. The shared longitude-zero rotation cancels in relative angles even if the trial zero is wrong; a plane tilt and distinct physical definitions do not cancel. Thus the table separates numerical contributions **within the trial convention**; it does not uniquely assign the residual to the SS node epoch, node rate or solar phase. Changing from Swiss mean to true node by itself has the indicated local offsets and does not remove the entire assumed-frame residual.

The same source 270′ jyā rule evaluated with Swiss Moon−mean-node angle yields +18.83′ at the 2019 flash, versus source −2.48′ and Swiss latitude +20.67′. This is a **mixed-model sensitivity**, not a source prediction, observationally measured latitude, or a change of the SS amplitude.

## Descriptive annual comparison, not a fitted fix

At 1 January 12 UT-like each year from 1800 through 1900, a straight line is fitted to the **assumed-frame** node residual. The fitted slope is **+0.3722° per century**. The fit is frozen before evaluating 2000–2026, where its node-residual deviation has RMS **0.0053°**. The 1901–1999 interval is excluded. Dates and sample times are regular, and both the Swiss mean node and the SS mean node are smooth model quantities: this is not an independent observed accuracy interval and does not establish a physical node-regression law. No fitted value is applied to the source model.

At the three eclipse instants, the source node rate plus the rate of this assumed ayana branch is approximately **−0.05294375°/day**, while Swiss reports its mean-node rate near **−0.05295375°/day** in its ecliptic-of-date convention. Their difference is about +0.00365° per year. These derivatives include the respective frame conventions and must not be treated as a standalone error in the SS revolution count.

## Observed-event and eclipse status

The MIDAS team [observed a lunar impact flash](https://arxiv.org/abs/1905.04487) from Seville on 21 January 2019 at 04:41:38.09 UT ± 0.01 s and reports it occurred about 21 seconds after totality began. The uncertainty is for the **flash**, not a separately measured U2 contact. In the unmodified native SS run, the flash precedes the source global totality start by about 28 minutes when nominal source JD is treated as UT-like; Swiss places it about 22 seconds after its calculated U2. Detailed contact residuals and the limits of this event-state comparison are in [SS_OBSERVED_SEVILLE_NODE_TRACE.md](SS_OBSERVED_SEVILLE_NODE_TRACE.md).

The annual assumed-frame comparison does **not** resolve that timing discrepancy, validate an eclipse by itself, identify a historical physical epoch, or change the source U1–U4 calculations. In 2026 the contact-duration residuals remain nonuniform even after subtracting each model's opposition offset, as recorded in [SS_UJJAIN_LUNAR_STAGE_TRACE.md](SS_UJJAIN_LUNAR_STAGE_TRACE.md).

## Reproduce

```sh
PYTHONPATH=optimized SS_SWISS_EPHE_PATH=/path/to/ephe python benchmarks/ss-pata-common-frame-observed.py --log /tmp/ss-pata-observed.jsonl --output /tmp/ss-pata-observed.json
PYTHONPATH=optimized python -m unittest discover -s tests -p 'test_ss_pata_common_frame_observed.py'
```

The [JSON result](SS_PATA_COMMON_FRAME_OBSERVED.json) retains each training/holdout date, branch choice, rate, observed-event case and residual. Structured logs record each stage. Inputs and Swiss ephemeris files are documented in the prior Seville report. No source constants, native baseline, source clock, or production predictions were modified.
