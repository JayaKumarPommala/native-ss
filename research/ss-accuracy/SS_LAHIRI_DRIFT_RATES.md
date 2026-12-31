# SS versus Swiss Lahiri: rates of model drift

**Result: the SS mean lunar pāta drifts relative to the Swiss Lahiri mean node by approximately +0.266° per century over 1800–2026. The Sun–Moon true-phase residual does not have one stable rate over all tested intervals.** These are descriptive differences between two models under specified clock and plane assumptions; they are not measured errors, new SS constants, or independently established physical drifts. No Swiss state initializes SS and no regression coefficient is applied to the engine.

## Method and coverage

The original SS source path starts at its own creation-derived Kali mean phases. `UNVE_R94_DECLARED` jyā is selected for luminary manda, with the original SS revolution counts and `R94_NOMINAL_JD` axis. Swiss Ephemeris is evaluated independently in Lahiri sidereal mode, geocentric apparent longitude, ecliptic of date, without nutation; non-Swiss-file fallback is rejected for Sun and Moon. The source nominal numerical JD is treated as UT-like for comparison. SS and Swiss physical ecliptic planes and node conventions are not independently authenticated as identical.

The program evaluates Sun and Moon at **187,295 points**, spaced every **10 nominal days** from the selected Kali epoch through 2026, and groups the wrapped source−Swiss residuals into **5,128 astronomical-calendar-year rows**, including the partial first year. Node residuals are sampled at July 1 each year. Linear descriptive slopes are calculated from complete calendar-year means only. A separate modern check samples Sun–Moon phase every 5 days from 2000 through 2026. Annual means and source/sample counts are in [SS_LAHIRI_DRIFT_RATES.csv.gz](SS_LAHIRI_DRIFT_RATES.csv.gz); the detailed rate statistics and qualifications are in [SS_LAHIRI_DRIFT_RATES.json](SS_LAHIRI_DRIFT_RATES.json).

Astronomical year 0 means 1 BCE; year −3100 means 3101 BCE. Ten-day sampling can still alias periodic behavior; annual means are correlated model outputs, not independent observations. The fitted slopes are **descriptive only**, are not promoted as corrections, and have no formal observational confidence intervals.

![SS and Swiss Lahiri modeled node and phase drift](SS_LAHIRI_DRIFT_RATES.png)

## Lunar pāta relative to Swiss mean node

Positive means that the SS-minus-Swiss angular residual increases; in these comparisons the SS source node regresses slightly less rapidly than the Swiss modeled mean node. This is conditional on the common plane and node-definition assumptions.

| Interval | Annual-mean residual slope | Same rate |
|---|---:|---:|
| Astronomical years −3100 through 2026 | **+0.3456° / century** | **+12.44″ / year** |
| 1800–1900 | +0.2682° / century | +9.65″ / year |
| 1900–1999 | +0.2647° / century | +9.53″ / year |
| 2000–2026 | **+0.2625° / century** | **+9.45″ / year** |
| 1800–2026 | +0.2660° / century | +9.58″ / year |

The full-interval line is a global descriptive fit to a slightly curved residual, not an exact local rate. Independently, the previous annual unwrapped [node ledger](SS_LAHIRI_NODE_PHASE_LEDGER.md) shows **+17.6695°** of source-minus-Swiss relative node motion from the nominal Kali epoch to the 2022 opposition; dividing that by the nominal elapsed interval gives **+0.3449° per century**. Neither statistic proves the source rate is wrong, because physical-plane, clock and modeled-node equivalence remain open.

The SS source node rate itself is **−0.0529848123° per nominal day**. This is the source's retrograde mean motion, **not** its drift relative to Swiss. The source mean Sun, Moon and Moon−Sun rates are +0.9856026546°, +13.1763521465° and +12.1907494919° per nominal day, respectively. True positions vary due to manda; Swiss instantaneous true motions must not be treated as the same kind of fixed mean rate.

## Sun–Moon phase residual

The following fits use annual means of the sampled **SS true Moon−Sun minus Swiss true Moon−Sun** angle. This relative angle cancels a shared longitude-zero rotation, but not a physical-plane mismatch or an incorrect source time mapping.

| Interval | Annual-mean phase residual slope | Same rate |
|---|---:|---:|
| Astronomical years −3100 through 2026 | **+0.1263° / century** | **+4.55″ / year** |
| 1800–1900 | +0.0111° / century | +0.40″ / year |
| 1900–1999 | −0.0003° / century | −0.01″ / year |
| 2000–2026 | **−0.0120° / century** | **−0.43″ / year** |
| 1800–2026 | +0.0013° / century | +0.05″ / year |

The short-period residuals are much larger than these recent fitted slopes. The estimated 2000–2026 slope is **−0.0172° per century** under the separate 5-day cadence, instead of −0.0120° under the 10-day cadence. As a window-sensitivity illustration, the same 10-day annual means yield **+0.0585° per century for 2000–2021**, which changes sign when 2022–2026 are included. These estimates are not precise physical rates or a basis for extrapolating an eclipse time.

## Clock and eclipse relevance

Using only the two instantaneous phase residuals at nominal Kali 0 and the 2022 Swiss opposition gives **+0.1194° per century** under the UT-like comparison, but that endpoint ratio contains periodic phase and is not a secular-rate measurement. If the same numerical JDs are evaluated as TT on the Swiss side at **both endpoints**, the corresponding ratio becomes **−0.1059° per century**. This is a *clock-interpretation sensitivity*, not an observational error bar or a calibrated clock correction. Swiss's model gives TT−UT of about 21 h 49 min at the ancient nominal epoch, whose physical interpretation is not independently established.

The earlier [four-eclipse clock gate](SS_KALI_CLOCK_PLANE_ECLIPSE_GATE.md) found SS-minus-Swiss opposition errors of +36.69, −103.61, +28.24 and −53.11 minutes. Their sign changes mean the above average annual phase slopes cannot be read as a constant number of minutes of eclipse error per year; instantaneous Moon–Sun phase and the local relative speed matter.

[Raṅganātha II.57](https://indike.org/pramana/in.astro.siddhanta.early.suryasiddhanta!ranganatha.2.57) supports the selected calculation from the lunar node and Moon–node jyā, but it does not establish a Swiss-to-SS reference-plane equivalence or authorize replacing an SS constant with a fitted rate. The 2018 eclipse mismatch remains unresolved.

## Reproduce

Swiss planetary and lunar files spanning the nominal Kali epoch through 2026 are required; the [file provenance and time-scale qualifications](SS_SWISS_LAHIRI_BACKWARD.md) apply. The full 10-day sampling run may take several minutes. Use fresh log and output paths:

```sh
PYTHONPATH=optimized SS_SWISS_EPHE_PATH=/path/to/ephe python benchmarks/ss-swiss-lahiri-drift-rates.py --log /tmp/ss-drift-fresh.jsonl --csv /tmp/ss-drift-annual.csv --chart /tmp/ss-drift.png --output /tmp/ss-drift.json
PYTHONPATH=optimized python -m unittest discover -s tests -p 'test_ss_swiss_lahiri_drift_rates.py'
```

No constants, source epoch or production baseline were modified.
