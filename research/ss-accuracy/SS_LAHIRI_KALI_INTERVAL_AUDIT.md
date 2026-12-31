# Lahiri-initialized Kali model: interval and eclipse trace

**Finding: the Kali-initialized experiment has two simultaneous problems in these tests: a Sun–Moon phase offset and a much larger Moon–node/latitude offset than the unmodified SS baseline.** Restoring only the node or only one phase does not fix both the 2018 and 2022 event checks. These are controlled computational diagnostics, not a uniquely established historical root cause or a source-backed correction. The SS constants and production baseline remain unchanged.

## Coverage, inputs and charts

The experiment starts with the previously documented [Swiss Lahiri Kali-zero UT hypothesis](SS_2018_LAHIRI_KALI_INITIALIZATION.md), propagates it with the original SS rates and `UNVE_R94_DECLARED` jyā, and compares it with the untouched SS baseline and Swiss Lahiri. The regular series contains **892 samples**, quarterly at 12:00 numeric UT from **1800-01-01 through 2022-10-01**. The 2018 ESA and 2022 NASA/USGS image times are additional exact-time samples, not merely the nearest quarterly points.

The [compressed CSV](SS_LAHIRI_KALI_INTERVALS.csv.gz) contains every quarterly record: Swiss Sun, Moon, mean node and mean lunar/solar apsides, latitude, true motion, Lahiri ayanāṃśa and Swiss ΔT, plus source mean/true longitudes, apsides, jyā manda corrections, mean node, latitude, numerical motions and residuals for both SS paths. The [JSON](SS_LAHIRI_KALI_INTERVALS.json) retains the initialization, every intervention, the image-time stages and **48 SS-only century checkpoints** from astronomical year −3000 through 1700.

![Six residual charts from 1800 to 2022](SS_LAHIRI_KALI_INTERVALS.png)

![Sun and Moon motion, solar longitude and clock charts](SS_LAHIRI_KALI_MOTION_CLOCK.png)

The local Swiss planetary and lunar files available for this run cover the Kali vicinity and 1800 onward; **the intervening centuries are not independently compared with Swiss**. SS-only checkpoints are not observations, and the images must not be read as a continuous Kali-to-1800 residual trace. Quarterly sampling aliases lunar-frequency variation: the plotted oscillations and extrema are samples, not continuous maxima or reliable reconstructed short-period cycles.

Swiss data are model outputs; their node and lunar apogee are analytical mean points. The SS nodal and apsidal frames, the equivalence of SS mandocca to Swiss mean apogee, and the R94 source-JD-to-UT mapping have not been independently authenticated. Absolute longitudes and apsis/node residuals are conditional on a common Lahiri physical plane and origin. Moon–Sun and Moon–node differences cancel a *common longitude-zero rotation*, but not a mismatch of physical planes. Numerical source speeds use central differences; Swiss speeds come from its ephemeris.

## What changes from the baseline

At each observed-image time, below is source minus Swiss, with the same assumed numerical UT and Lahiri comparison:

| Residual | 2018 baseline | 2018 Kali-seeded | 2022 baseline | 2022 Kali-seeded |
|---|---:|---:|---:|---:|
| Moon−Sun phase | +0.803° | +7.831° | −0.261° | +5.813° |
| Mean lunar node | +3.933° | +17.660° | +3.942° | +17.670° |
| Moon−mean node | −3.644° | −21.383° | −4.365° | −23.031° |
| Lunar latitude | +16.488′ | +97.445′ | +22.250′ | +108.239′ |
| Lunar mandocca − Swiss mean apogee | +5.836° | +7.414° | +6.003° | +7.581° |
| Solar mandocca − Swiss mean apogee | −1.860° | −15.971° | −2.000° | −16.112° |

The seed changes the SS mean node at Kali by **+13.727°** relative to the baseline. Because both models use the *same SS node rate*, their node separation remains +13.727° throughout the forward run; at 2018 this adds to the baseline’s +3.933° model-to-model residual to yield +17.660°. The node agreement at the anchor is imposed by the experimental input and is not an independent historical check.

The 892 quarterly samples produce phase-residual RMS **1.42° baseline vs 6.73° seeded**, and latitude-residual RMS **31.43′ vs 82.55′**. These are descriptive errors against the Swiss model at sampled instants, not observational uncertainties, contact errors or full-engine certification. The series is not independent identically distributed observational data.

## One-at-a-time source-epoch interventions

Each intervention restores an original SS Kali phase or apsis while leaving the other seeded inputs intact. They are counterfactuals relative to this particular combined seed, not text-prescribed corrections. Full numerical results, all nine interventions for each image and fixed-diameter source windows are in the JSON.

| Event and scenario | Source opposition − Swiss | Source latitude at image | Source window candidate |
|---|---:|---:|---|
| 2018, all five inputs seeded | −1016.22 min | +101.84′ | No umbra |
| 2018, restore baseline node only | −1016.22 min | +39.67′ | No umbra |
| 2018, restore baseline Sun mean only | +358.84 min | +101.84′ | No umbra |
| 2018, restore baseline Moon mean only | −1556.36 min | +83.50′ | No umbra |
| 2022, all five inputs seeded | −646.84 min | +92.35′ | No umbra |
| 2022, restore baseline node only | −646.84 min | +29.58′ | Partial candidate |
| 2022, restore baseline Sun mean only | +529.89 min | +92.35′ | No umbra |
| 2022, restore baseline Moon mean only | −1182.14 min | +70.70′ | No umbra |

Restoring just the node cannot affect the source opposition root because the phase root uses Sun and Moon longitude, not node. It reduces the modeled image-time latitude in these two cases but does not repair the phase timing. Restoring either mean phase changes timing substantially, with coupled changes to the source manda and/or lunar latitude. Restoring the solar or lunar apsis alone changes the phase-root timing less in these two particular single-variable tests; this is not a general ranking of their physical importance.

Restoring all three baseline mean positions (Sun, Moon and node), while retaining the seeded apsides, changes the window to a **partial candidate in 2018** and a **total candidate in 2022**. The source baseline is also partial in 2018 and total in 2022. This does not validate the 2018 result, because ESA photographed totality, and it does not establish that those three initial positions are historically correct. The [ESA image](https://www.esa.int/About_Us/ESAC/Lunar_eclipse_27_July_2018) and [NASA/USGS Landsat image](https://ntrs.nasa.gov/api/citations/20230010150/downloads/montanaro_TIRS_eclipse_SPIE_12686.pdf) are observational event evidence; their printed image times are not measured U1–U4 contact times.

The image-window diagnostics use the source Moon and node positions during the search, source opposition diameters held fixed, a local linear relative longitude speed, and a ±6-hour sampled window. They do not certify observed contact timing or global visibility.

## Clock, commentary and disposition

The model clock at the Kali anchor is assumed UT for this main experiment. The separate prior TT-anchor sensitivity yields materially different phase timing; Swiss's modeled ancient TT−UT is roughly 21.8 hours, **not** a historical measurement or a confidence bound. The clock chart shows Swiss modeled TT−UT in 1800–2022; it is not an SS clock conversion and does not prove either model's time mapping.

SS I.29–58 supplies the mean revolutions and epochs used by this implementation; II.34–58 governs its manda and lunar latitude. [Raṅganātha II.57](https://indike.org/pramana/in.astro.siddhanta.early.suryasiddhanta!ranganatha.2.57) describes the calculated lunar node and the jyā argument for latitude. [Raṅganātha IV.15](https://indike.org/pramana/in.astro.siddhanta.early.suryasiddhanta!ranganatha.4.15) discusses iterating Moon/node corrections for eclipse contacts. None of these references, as assessed here, justifies replacing source epoch values with the Swiss-inferred inputs as a production SS correction.

**The 2018 mismatch remains unresolved.** No verified production error or source-backed correction was established in this interval audit. A reproducible historical worked example or multiple independently timed, frame-qualified observations would be needed to distinguish epoch, rate, reference-plane and clock interpretations without fitting the result.

## Reproduce

Available Swiss ephemeris files must cover the Kali vicinity and 1800–2022; fallback is rejected for `calc_ut` bodies. `matplotlib` is required for charts. Choose a fresh log path:

```sh
PYTHONPATH=optimized SS_SWISS_EPHE_PATH=/path/to/ephe python benchmarks/ss-lahiri-kali-interval-audit.py \
  --log /tmp/lahiri-interval-fresh.jsonl \
  --csv-gz /tmp/lahiri-intervals.csv.gz \
  --chart /tmp/lahiri-intervals.png --clock-chart /tmp/lahiri-motion-clock.png \
  --output /tmp/lahiri-intervals.json
PYTHONPATH=optimized python -m unittest discover -s tests -p 'test_ss_lahiri_kali_interval_audit.py'
```

The detailed JSONL logger records every quarterly sample and each intervention; its log is locally generated and not required to be committed to reproduce the published CSV and summary.
