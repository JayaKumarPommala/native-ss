# Continuous eclipse-reference drift, 1500–2026

## Scope and method

This supersedes using six-year full-moon windows to answer a continuous eclipse question. Starting with the unmodified nominal Kali epoch and unanchored SS core, we track **all reference-catalog events** in the proleptic Gregorian interval 1500-01-01 through 2026-12-31: 1,277 lunar and 1,255 solar eclipses. Swiss Ephemeris 2.10.03 is the reference, not an observation or an SS initializer. No SS constants or baseline files change. `UNVE_R94_DECLARED` is selected for the source jyā manda and latitude witnesses. Refer to [SS Chapter II and commentaries](https://vishvasa.github.io/jyotiSham/observation/history/hindu/sUrya-siddhAntaH/sarva-prastutiH/02/) for manda, apsis, sine interpolation and lunar motion, and Chapter IV for the lunar shadow geometry. This run does not certify all SS readings or demonstrate a corrected engine.

Swiss `swe_lun_eclipse_when` / `swe_sol_eclipse_when_glob` enumerate its catalog in time order. For every event, independent Swiss and SS roots of geocentric longitude opposition or conjunction are found. Timing residual = SS phase root minus Swiss phase root, in minutes. **A phase root is not an eclipse maximum or contact**; the catalog maximum time is also included in the CSV. At the same Swiss phase instant, compare signed lunar latitude, mean node and mean apogee. The latter are model comparisons: SS pāta versus Swiss mean node and SS mandocca versus Swiss mean apogee, subject to plane and definitional equivalence. Mean-node and mean-apogee reference values are analytical Swiss quantities, not measurements. Treating SS nominal JD as UT is an explicit, unverified clock assumption.

For lunar events only, the script minimizes the source planar Sun–Moon/shadow-axis separation over ±0.3 day of the SS opposition and applies the existing source disk geometry and umbral thresholds. This is a geocentric screening comparison, not a validated observer-specific or observational-contact pipeline; it cannot classify penumbral-only overlap. The optimizer and window do not exclude all possible extrema. For solar events, only geocentric conjunction and lunar latitude are assessed; there is no SS global eclipse-type or observer-visibility claim.

Reference-selected events are continuous throughout the interval, but **this is not a complete false-positive scan**: dates that Swiss does not classify as eclipses are not enumerated. NASA's catalog is a reconstructed prediction, not a continuous series of historical observations. Modern observation checks and historical records are identified separately below.

## Results by century

Angles are SS minus Swiss, in degrees. Phase mean and mean absolute difference are minutes. Latitude columns show mean absolute SS–Swiss lunar latitude difference at the Swiss phase root, in arcminutes. Lunar and solar eclipse sets contain different events, so their averages need not agree exactly.

| Period | Lunar n | Solar n | Lunar phase mean | Lunar phase mean abs | Solar phase mean abs | Lunar mean abs latitude | Node mean | Mandocca vs mean apogee mean |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
|1500–1599|232|228|−14.89|18.66|18.81|8.28′|+2.667°|+3.066°|
|1600–1699|250|247|−15.89|22.88|23.03|10.78′|+2.943°|+3.621°|
|1700–1799|256|252|−17.08|27.56|28.36|13.00′|+3.215°|+4.198°|
|1800–1899|249|242|−17.52|32.38|32.88|15.06′|+3.485°|+4.802°|
|1900–1999|229|226|−17.51|36.41|39.45|17.63′|+3.751°|+5.424°|
|2000–2026|61|60|−19.90|42.63|40.21|19.33′|+3.918°|+5.828°|

A descriptive ordinary linear fit to the lunar-event differences gives +0.271°/century for the node and +0.594°/century for mandocca versus mean apogee, **under the stated clock, frame and reference assumptions**. This fit is a diagnostic summary, not a physical law and was not applied to the engine. The phase average changes much less regularly and is influenced by cancellation: the absolute difference is more informative about eclipse-to-eclipse scatter. The node and apsis trends do not by themselves identify a faulty SS constant, establish causation of latitude residuals, or authenticate Kali 0.

Among 812 Swiss-classified umbral lunar eclipses in this set, the SS source screen detects an umbral overlap for 742. Among 365 Swiss total eclipses, it classifies 263 as total; among 447 Swiss partial eclipses, it classifies 115 as total. Verify counts against CSV rather than interpreting this reference-selected confusion table as global precision or recall. The SS geometry and Swiss shadow sizes are different models; no uncertainty intervals have been established. Penumbral events are excluded from these totals.

## Checks against recorded events and published catalogs

* NASA's historical register identifies the 1504 eclipse witnessed during Columbus's voyage and Tycho Brahe's 1573 observation ([NASA historical register](https://eclipse.gsfc.nasa.gov/LEhistory/LEhistory.html)). NASA presents those historic dates in the Julian calendar; this study's proleptic Gregorian dates are 1504-03-11 and 1573-12-18 respectively. The 1504 reference eclipse is total but the SS source screen is partial, while the 1573 reference eclipse and source screen are both total. These narrative records support occurrence, not measured SS timing residuals. NASA's computed [1504](https://eclipse.gsfc.nasa.gov/LEhistory/LEplot/LE1504Mar01T.pdf) and [1573](https://eclipse.gsfc.nasa.gov/LEhistory/LEplot/LE1573Dec08T.pdf) diagrams give modern reconstructed times.
* For 2026, Swiss's two lunar and two solar reference dates and types agree with [NASA's 2026 eclipse listing](https://eclipse.gsfc.nasa.gov/OH/OH2026.html). The SS screen classifies the Swiss 3 March total lunar eclipse as total and 28 August partial lunar eclipse as total. SS opposition minus Swiss opposition is −19.64 and −55.40 minutes respectively; these are not differences between observed contacts.
* Independent modern records provide further qualitative holdout: [Hays 2025 visual totality report](https://alpo-astronomy.org/content/Eclipse/Reports/2026-08-28/ALPO_Lunar_Eclipse_Report_Robert_H_Hays_Jr_2025-03-14.pdf) and the [2026 Orwell Astronomical Society partial-eclipse report](https://www.oasi.org.uk/archive/observations/20260828_LE/20260828_LE.php). Timing/visual uncertainty and topocentric circumstances must be considered before asserting contact precision.
* [NASA's 1501–1600 lunar catalog](https://eclipse.gsfc.nasa.gov/LEcat5/LE1501-1600.html) uses Julian dates before 1582-10-15, Gregorian thereafter, and prints greatest-eclipse dynamical time (TD), with ΔT. Our CSV dates are proleptic Gregorian and UT; direct date or clock comparison without conversion is invalid.

## Reproduction

See the companion `SS_KALI_MANDA_CENTURY_WINDOWS.md` for the external Swiss v2.10.03 library, data-file provenance and checksums. Install SciPy and run both scripts from the repository root:

```sh
PYTHONPATH=optimized python benchmarks/eclipse_drift_1500.py --library /path/libswisseph.so --ephe-dir /path/ephe --csv /tmp/lunar.csv --json /tmp/lunar.json --log /tmp/lunar.log --debug
PYTHONPATH=optimized python benchmarks/solar_eclipse_drift_1500.py --library /path/libswisseph.so --ephe-dir /path/ephe --csv /tmp/solar.csv --json /tmp/solar.json --log /tmp/solar.log --debug
```

The companion CSVs include every enumerated event and its individual residuals; the JSON files contain period summaries and explicit limits. The reference 2026 classes were checked against NASA, dates are strictly increasing and lunar results were reproduced in a separate complete run. Existing 14 observation/intersection tests passed in the preceding change; no implementation errors were promoted as fixes in this study.
