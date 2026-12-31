# Kali-forward Sun–Moon drift: historical experiment and modern holdout

This is a **model-to-model diagnostic**, not an independent measurement of Kali 0 or a certified future-date predictor. The received SS model is initialized at its existing Kali source epoch, and no NASA position, fitted coefficient, bīja or observational phase is used to modify its state. NASA/JPL DE441 is an external reference fitted to observations; its output vectors are computed ephemerides, not direct dated measurements.

## Source and epoch

SS [I.29–44, 45–58](https://vishvasa.github.io/jyotiSham/observation/history/hindu/sUrya-siddhAntaH/sarva-prastutiH/01/) provides the revolution counts, elapsed-day approach and mean positions; I.57–58 identifies the end-of-Kṛta boundary, which must not be conflated with an assertion that all apsides and nodes are zero at Kali 0. I.60–67 addresses location and time corrections, and II.57 with [Raṅganātha's commentary](https://indike.org/pramana/in.astro.siddhanta.early.suryasiddhanta!ranganatha.2.57) concerns latitude. The software's creation-based source arithmetic gives Kali mean Sun 0°, Moon 0°, solar mandocca 77.13°, lunar mandocca 90° and lunar pāta 180°. Its chosen R94 nominal JD is 6355425127/10800; its relation to historical UT is assumed, not established here. The computational Kali origin is **an input**, not a demonstrated observation or an independent proof of 3102 BCE.

[Burgess's commentary](https://upload.wikimedia.org/wikipedia/commons/2/2b/Translation_of_the_S%C3%BBrya-Siddh%C3%A2nta%2C_A_Text-Book_of_Hindu_Astronomy%3B_With_Notes%2C_and_an_Appendix_%28IA_jstor-592174%29.pdf) discusses later bīja revisions as historical practices, but those altered values were not used. Its historical account does not establish a unique observational epoch for this experiment.

## Design and reference provenance

* Training period: 1400, 1500, 1600, 1700, 1800 and 1900 CE, 16 samples spaced 24 days per year, 96 in total. This is sparse sampling, not all years before 1901. A straight trend is fitted to the six yearly mean residuals; samples within a year are not treated as 96 independent centuries. No 1901–1999 data are fitted.
* Validation: 2000–2026 CE, 16 samples per year plus one 31 December 2026 sample, 433 total. Fits are frozen before calculating this set. NASA DE441 is itself fitted to modern observations; this is a time holdout, not a measurement-independent or ephemeris-independent test.
* Input is the retained NASA/JPL Horizons cache in [NASA_KALI_DRIFT_SPLIT_INPUT.json](NASA_KALI_DRIFT_SPLIT_INPUT.json), containing geocentric Sun and Moon Cartesian positions and velocities, J2000 ecliptic, ICRF, geometric and labelled JDUT. The source cache, query hashes and restrictions are recorded there. Cache rows were previously retrieved for another study, but no other tradition's engine or constants are used. [JPL documentation](https://ssd.jpl.nasa.gov/doc/de440_de441.html) describes DE441 as a dynamical solution fitted to observations. Original per-query raw responses were not available here for revalidation against their hashes.
* R94 source calculations use explicit `UNVE_R94_DECLARED` jyā for the Sun and Moon manda and lunar latitude. The NASA osculating ascending node is calculated from the cached position and velocity. Each model forms Moon−Sun, node−Sun and Moon−node before subtraction. The longitude-zero rotation cancels, but differing ecliptic planes, mean versus osculating nodes, geometric versus apparent positions and the nominal-UT clock remain caveats. A crossing-angle comparison with an instantaneous node does not measure the physical drift of the SS mean node alone.

## Results

All signed residuals mean **SS minus JPL**. A linear trend describes the historical sample and is not installed into the SS engine.

| Diagnostic | Trend, 1400–1900 | 2000–2026 mean residual | Holdout raw RMS | Holdout RMS about training trend |
| --- | ---: | ---: | ---: | ---: |
| Moon−Sun | +0.03096°/century | +0.1606° | 1.4389° | 1.4330° |
| Mean SS pāta−Sun versus osculating JPL node−Sun | +0.5263°/century | +4.2402° | 4.3740° | 1.0734° |
| Moon−SS pāta versus Moon−JPL osculating node | −0.4954°/century | −4.0795° | 4.4520° | 1.7826° |

For the Moon−Sun phase, the historical trend converts to roughly 3.7 minutes per century using the nominal mean synodic rate. That is only a local rate-equivalent illustration: it is not an actual eclipse contact error, nor a reliable future timing uncertainty. On the holdout, individual phase errors range from −3.245° to +3.094°, much larger than the slope. Training-trend subtraction barely changes the phase RMS overall and worsens it for the 2026 samples (1.548° to 1.571°); fitting a secular clock alone is not a demonstrated fix.

At 2026-12-31 12:00 UTC-like the relative phase residual is −2.3367°, the node−Sun residual is +5.6965°, and the Moon−node residual is −8.0332°. Source latitude is −203.07 arcminutes and J2000 reference latitude is −259.66 arcminutes. Those two latitudes use not-yet-certified equivalent planes, so their 56.60-arcminute difference is diagnostic rather than an independently established SS physical error.

The difference in the node comparison is large and its historical trend extrapolates better than the phase trend in this narrow sample, but mixing mean and osculating definitions prevents attributing the trend to pāta count, epoch or a missing SS correction. The model-to-model phase spread points to periodic/state-dependent differences or unverified frame/clock effects that a simple secular drift does not resolve. The experiment does not determine which specific SS rule is wrong.

## Reproduce

```sh
PYTHONPATH=optimized python benchmarks/ss-kali-drift-holdout.py --log /tmp/ss-kali-drift.jsonl --output /tmp/ss-kali-drift.json
PYTHONPATH=optimized python -m unittest discover -s tests -p 'test_ss_kali_drift_holdout.py'
```

The [full output](SS_KALI_DRIFT_HOLDOUT.json) includes every sample, source phase, manda, apsis and pāta, annual validation summaries, residuals and frozen fits. Logging captures each calculation and guard failure. No source constants, epoch mapping, production forecasts or baseline files were changed.
