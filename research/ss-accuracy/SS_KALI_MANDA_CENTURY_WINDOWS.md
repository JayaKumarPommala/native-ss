# Kali-to-2026 lunar manda and 14-lunation comparison

Status: descriptive comparison, not an epoch verification or a calibrated correction. The SS engine, constants and nominal Kali epoch are unchanged. Swiss positions are reference outputs and are never passed into the SS state.

## Method and evidence

The source calculations use the repository's `R94_NOMINAL_JD` clock, `UNVE_R94_DECLARED` mean motions, and its selected jyā-based manda witness. The nominal Kali-0 JD is 588465.289537037; treating that value as a modern UT clock is an assumption, not evidence that Kali 0 was an observed event. An SS full-moon root and a Swiss full-moon root are found independently for each opposition; the reported timing residual is SS minus Swiss. A root is a modelled opposition, not automatically an eclipse.

Swiss Ephemeris **2.10.03**, Lahiri sidereal mode, `SWIEPH|NONUT|SIDEREAL` (65602), supplies geocentric Sun and Moon longitudes. Solar/lunar longitude differences are independent of a shared sidereal-zero rotation, subject to common-plane and date conventions. Sun and Moon must be backed by the separately obtained `.se1` files; the hashes and provenance are in the JSON. Swiss mean node and mean apogee are analytical model quantities, not independently measured instantaneous nodes or apogees. Comparison with SS pāta/mandocca assumes a common reference plane and comparable definitions, which is not yet established.

The run samples 53 windows: six years starting at nominal Kali 0; six years at each 100-year boundary from astronomical year −3000 to +2000; and 2020 through 2026. It evaluates 3,944 full moons, **not** every full moon over the entire interval. Astronomical year 0 means 1 BCE. The legacy 10-day long-range data offers broader but coarser temporal coverage. Ancient Earth rotation and ΔT make the time comparison particularly uncertain; the exact ancient timing residuals must not be interpreted as observed contact times.

Relevant textual material is SS II.29–33 for mean anomaly and jyā, II.34–39 and II.43 for manda correction, and II.47–49 for true daily motion. See the [Sūryasiddhānta and commentaries, chapter II](https://vishvasa.github.io/jyotiSham/observation/history/hindu/sUrya-siddhAntaH/sarva-prastutiH/02/) and [Burgess translation](https://www.wilbourhall.org/pdfs/suryaenglish.pdf). The computational recurrence is inferred from the model; it is not claimed as an explicit 14-lunation rule in the text. This run has not independently collated every commentary or certified all chapters.

## Findings

The existing rates imply a mean synodic period of 29.5305879461 days and a mean anomalistic period of 27.5545998994 days. Fourteen synodic periods are 413.428231245 days; fifteen anomalistic periods are 413.318998491 days: a mismatch of about 157.3 minutes. The Moon therefore returns close to the same anomaly after 14 full moons, not exactly to the same geometry. Changes in solar anomaly, the node, and timing/reference conventions remain.

Correlations describe the opposition-time residual at each full moon against that at a later full moon in the same window. Pairs overlap; these are exploratory correlations, not independent trials, a significance test, or an absolute prediction accuracy measurement.

| Lag (full moons) | Median window correlation | Median window mean absolute paired difference |
|---:|---:|---:|
| 1 | +0.885 | 28.85 minutes |
| 6 | −0.833 | 120.64 minutes |
| 13 | +0.883 | 28.99 minutes |
| 14 | +0.956 | 19.12 minutes |
| 15 | +0.828 | 32.48 minutes |
| 28 | +0.962 | 16.24 minutes |

The 14-lunation correlation is positive in 52 of 53 windows; in the six-year window beginning 1200 CE it is about −0.091. The 2020–2026 value is +0.902, and the mean absolute paired difference there is 17.32 minutes. Strong autocorrelation at a one-lunation lag shows why a high 14-lag correlation alone is not a unique fingerprint of an error in manda. The 14-lunation recurrence is useful for diagnosis, not a demonstrated replacement correction.

At 2027-01-01 00:00 UT, under the stated clock and plane assumptions, SS minus Swiss gives instantaneous Sun–Moon elongation −2.083°, mean node +3.955°, and lunar mandocca minus Swiss mean apogee +5.804°. These are signed wrapped-angle comparisons at one instant; they are not independent observations, annual rates, or values to insert into SS. The existing annual long-range archive and the per-window means show longer-term changes; the instantaneous phase also oscillates strongly.

## Eclipse observations and shadow check

* On 2025-03-14 at 06:59 UT, a time inside [Hays's independently reported totality](https://alpo-astronomy.org/content/Eclipse/Reports/2026-08-28/ALPO_Lunar_Eclipse_Report_Robert_H_Hays_Jr_2025-03-14.pdf), the unanchored SS shadow geometry gives centre separation 48.62′ and inner-totality threshold 22.70′, thus a partial/contained intersection rather than totality. The observer's timing uncertainty and systematic uncertainty are not quantified in the report.
* Around 2026-08-28 04:00 UT, an [Orwell Astronomical Society observation](https://www.oasi.org.uk/archive/observations/20260828_LE/20260828_LE.php) reports partiality. At exactly 04:00 UT the SS geometry gives 18.76′ separation and 24.28′ inner threshold, hence totality. The reported photograph time is approximate: the comparison is conditional, and its uncertainty must be bounded before treating it as a precise contact comparison.
* For the 2025 model opposition, the existing source shadow-window audit sampled ±15 ghaṭikās in five-minute steps: minimum separation 36.64′ and inner threshold 22.70′, with no detected internal contacts. The sampling can miss tangencies or other minima. This rules out only the tested short-cut as an explanation, not every possible search or geometry bug.

No verified engine implementation error was identified by these tests. They do not prove that the remaining discrepancies are inherent in SS, and do not justify changing constants, adding fitted corrections, or claiming that all eclipse formulas have been validated. The next decisive test is time-stamped, independently measured solar and lunar positions and eclipse contacts with uncertainty, reconstructed through the documented SS observation procedures and evaluated on separate later events.

## Reproduction

Obtain and compile the official [Swiss Ephemeris v2.10.03 source](https://github.com/aloistr/swisseph/tree/v2.10.03); obtain the lunar and planetary segment files at [data commit 7311318f](https://github.com/aloistr/swisseph/tree/7311318f62f59e7b91d2021415d80cbcd86579e0/ephe) and verify the SHA-256 values in the JSON. These files are external dependencies and are not included. With SciPy installed:

```sh
PYTHONPATH=optimized python benchmarks/ss-kali-manda-windows.py \
  --library /path/to/libswisseph-2.10.03.so --ephe-dir /path/to/ephe \
  --output-csv /tmp/ss-windows.csv --output-json /tmp/ss-windows.json \
  --log /tmp/ss-windows.log --debug
```

The CSV contains root-level values; the JSON contains definitions, per-window lags, reference-file hashes, and shadow checks. Logs are optional debugging outputs, not a substitute for source authentication or uncertainty propagation.
