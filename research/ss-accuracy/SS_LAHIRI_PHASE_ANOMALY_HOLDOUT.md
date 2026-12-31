# Lunar mandocca, pāta and full-moon phase: 2000–2026

**Result: the SS–Swiss full-moon phase residual has a repeatable relationship to the source Moon–mandocca angle, and its shape resembles the existing source formula's apsis sensitivity.** This is a diagnostic association, not proof that the lunar mandocca, its rate or a source formula is wrong. The 2018 eclipse classification remains unresolved. The SS baseline, epoch, rates and constants remain unchanged; no Swiss position initializes SS.

## Scope and method

The script independently locates every Swiss Lahiri **modeled true opposition** from 1 January 2000 through 31 December 2026, including full moons without eclipses: **334 roots**. Swiss also reports **61 lunar eclipses** in the interval, including penumbral events. Each model reference root is paired with the nearest source true-opposition root in a bounded ±2-day search. A phase residual is the source true Moon−Sun angle minus the Swiss true Moon−Sun angle at the **Swiss opposition**; its corresponding time residual is source opposition minus Swiss opposition. These are model differences, not measured eclipse contacts or times of greatest eclipse.

The source is the original `R94_NOMINAL_JD` and `UNVE_R94_DECLARED` jyā path using its own Kali initial phases and rates. SS and Swiss physical ecliptic planes and the source-to-UT clock are assumed comparable for these numerical checks; they are not independently authenticated. The source lunar anomaly used for grouping is **source mean Moon − source lunar mandocca**, reduced to 0°–360°. The dataset is split by date into **2000–2012** and **2013–2026** as a descriptive stability check; the two groups share the same models and are not independent observational experiments. The 2013–2026 group was not used to adjust any source parameter.

SS II.34–39 sets out the received luminary manda procedure, while II.56–58 and [Raṅganātha II.57](https://indike.org/pramana/in.astro.siddhanta.early.suryasiddhanta!ranganatha.2.57) discuss latitude from the Moon and calculated node. [Raṅganātha IV.15](https://indike.org/pramana/in.astro.siddhanta.early.suryasiddhanta!ranganatha.4.15) discusses updating Moon and node at eclipse contact. These readings do not by themselves certify every implementation detail or establish the physical SS–Swiss reference-plane relationship.

## Phase pattern at all full moons

![Full-moon phase residual against source lunar anomaly](SS_LAHIRI_PHASE_ANOMALY_HOLDOUT.png)

| Source lunar anomaly | 2000–2012 mean phase residual | 2013–2026 mean phase residual | 2000–2012 mean timing residual | 2013–2026 mean timing residual |
|---|---:|---:|---:|---:|
| 0°–90° | +0.424° | +0.389° | −54.2 min | −49.6 min |
| 90°–180° | −0.235° | −0.205° | +25.8 min | +22.4 min |
| 180°–270° | −0.084° | −0.120° | +8.7 min | +12.8 min |
| 270°–360° | +0.621° | +0.569° | −78.6 min | −71.7 min |

The direction changes with anomaly in both periods: positive phase residuals generally correspond to earlier source opposition, and negative residuals to later source opposition. Across all 334 roots the phase residual RMS is **0.418°**, and the source-opposition timing residual RMS is **51.76 minutes**. The groups are descriptive and correlated; these are not independent measurement uncertainties or new fitted constants.

A numerical probe evaluates the existing SS lunar manda function at the unchanged source mean Moon and at source mandocca **±0.5°**, without changing the engine state, rates or constants. The resulting phase-sensitivity shape has Pearson correlation **0.930** with the source-minus-Swiss phase residual in 2000–2012 and **0.927** in 2013–2026. Because both the probe and the grouping depend on the same source anomaly, this correlation is a clue for further source verification—not proof of an incorrect mandocca, a missing formula, a numerical correction of a specific amplitude, or an independent accuracy certificate. No Swiss-derived correction is inserted.

## Four eclipse checks

| Swiss total lunar eclipse | Source lunar anomaly at Swiss opposition | SS−Swiss phase | SS opposition − Swiss opposition | SS pāta − Swiss mean node |
|---|---:|---:|---:|---:|
| 31 Jan 2018 | 204.01° | −0.336° | +36.69 min | +3.931° |
| 27 Jul 2018 | 0.26° | +0.796° | −103.61 min | +3.933° |
| 16 May 2022 | 138.74° | −0.257° | +28.24 min | +3.942° |
| 8 Nov 2022 | 281.88° | +0.439° | −53.11 min | +3.944° |

These are Swiss-modeled total eclipses and computed opposition comparisons. The [ESA 2018 image](https://www.esa.int/About_Us/ESAC/Lunar_eclipse_27_July_2018) independently documents a total eclipse, and NASA's [2022 catalog](https://eclipse.gsfc.nasa.gov/OH/OH2022.html) lists the May and November total eclipses. Catalog contacts are model predictions, not individually measured contacts. The [four-eclipse geometry gate](SS_KALI_CLOCK_PLANE_ECLIPSE_GATE.md) reports the source sampled-window classifications and their limitations.

## Pāta sensitivity and drift

A separate fixed **±0.5°** source-node probe, evaluated at the same Moon longitude without altering the source core, gives local lunar-latitude sensitivities of approximately **−4.65′, +4.69′, +4.71′ and −4.71′ per degree of node shift** for the four rows above. The sign depends on which side of the lunar orbit is sampled. At similar geometry, the recently calculated **+0.2625° per century** source-minus-Swiss mean-node residual slope would correspond to roughly **1.2′ per century** of latitude sensitivity **if the Moon longitude and local geometry were held fixed**. In actual propagation they also move, and this is not an eclipse-contact drift rate.

The source node is about +3.93° to +3.94° relative to Swiss's modeled mean node at these oppositions under the assumed common plane. Swiss's mean node and source pāta are not independently proven to be the same physical definition; the node residual alone cannot uniquely attribute the latitude or contact discrepancy. The [drift-rate ledger](SS_LAHIRI_DRIFT_RATES.md) explains the interval and clock dependence.

## Jyā and remaining disposition

The existing `UNVE_R94_DECLARED` and `V4_DECLARED` tables were each used consistently for source manda and latitude in the four eclipse windows. They returned the same opposition times to 0.001 minute and the same source window classifications for these cases: partial candidates in both 2018 events, total candidates in both 2022 events. The continuous-sine numerical control differs from the primary source root times by at most about **0.27 minutes** in the four events and produces the same candidate classifications. It is not itself an SS textual witness; the alternate table is declared but not newly manuscript-authenticated here. These checks rule out these particular table/control choices as the explanation for the large source timing discrepancy; they do not authenticate all jyā readings or rule out every numerical bug.

**No source-backed implementation correction was established.** The residual shape points toward investigating the source lunar manda/mandocca path and associated reference conventions, but cannot distinguish an epoch, apsis, lunar model or clock interpretation. No fitted term, Swiss node, hypothetical probe shift or modified constant has been promoted into the engine. Source-window classifications are not observed contacts or visibility certificates, and the 2018 total-eclipse mismatch remains open.

## Data and reproduction

The [CSV](SS_LAHIRI_PHASE_ANOMALY_HOLDOUT.csv) records all 334 oppositions, source anomaly, phase and timing residual, source relative speed, node/latitude, Swiss eclipse association and fixed diagnostic sensitivities. The [JSON](SS_LAHIRI_PHASE_ANOMALY_HOLDOUT.json) contains group counts, split statistics, 2018/2022 cases and the four-event witness controls. The [image](SS_LAHIRI_PHASE_ANOMALY_HOLDOUT.png) plots the uncorrected values.

```sh
PYTHONPATH=optimized SS_SWISS_EPHE_PATH=/path/to/ephe python benchmarks/ss-lahiri-phase-anomaly-holdout.py --log /tmp/phase-holdout-fresh.jsonl --csv /tmp/phase-holdout.csv --chart /tmp/phase-holdout.png --output /tmp/phase-holdout.json
PYTHONPATH=optimized python -m unittest discover -s tests -p 'test_ss_lahiri_phase_anomaly_holdout.py'
```

Swiss planetary/lunar files covering 2000–2026 are required, and the log path must be fresh. The source epoch and production baseline are unchanged.
