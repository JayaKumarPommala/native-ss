# Swiss-initialized Kali-forward lunar pilot

**Pilot only, not full-engine certification.** This experiment initializes the SS lunar mean phase and node from a Swiss model state at the existing nominal Kali epoch and propagates the unchanged SS rates. SS solar and lunar mandocca and the solar phase remain native; thus this is not a full Swiss initialization of all Sun–Moon state variables. It does not independently validate the traditional epoch. No constants or baseline files were changed.

At JD 6355425127/10800, nominally treated as UT, Swiss Ephemeris 2.10.03 reports ecliptic-of-date Moon−Sun +9.29843°, Moon latitude +66.126′ and descending latitude direction. The existing SS inverse maps these onto an SS mean-Moon offset +6.40620° and mean-pāta offset +25.59748°; these are experimental initial conditions, not revised revolution constants. The inverse retains SS 270′ latitude amplitude, source apsides and source solar phase. A passing initial latitude does not imply matching node definitions or rates. Swiss date-frame solar latitude is +0.0825′; the physical ecliptic and SS frame equivalence is assumed and not certified. Swiss apparent coordinates are compared against SS corrected positions; time, plane and apparent/geometric differences remain.

## Sampling

Source routines evaluate directly forward from Kali 0; no integration time-stepping is used. Sixteen samples per year, spaced 24 days apart, were taken in 1800 and 1900 and in every year 2000–2026. Years 1901–1999 were not used. 1800 and 1900 alone are sparse historical checkpoints, not a comprehensive 3102 BCE–1900 training survey or a well-determined drift rate. There is no fit. The modern years are a temporal comparison, not independent measured data: Swiss ephemerides are model calculations.

| Period | SS minus Swiss mean Moon−Sun | Phase RMS | Lunar latitude difference RMS |
|---|---:|---:|---:|
| 1800 | +6.554° | 6.659° | 83.19′ |
| 1900 | +6.628° | 6.745° | 84.55′ |
| 2000–2026 | +6.568° | 6.707° | 87.23′ |

The approximately +0.074° difference between the two historical means is not a reliable secular rate: only two yearly samples were taken, periodic terms are large, and frame/clock effects remain. A single Swiss initialization did not make the later source phases accurate. This cannot identify a unique faulty SS rule or establish future eclipse timing uncertainty.

## 2027 output

The [full pilot output](SS_SWISS_KALI_PILOT.txt) contains all source new/full moon roots for 2027 and source lunar latitude at each root. For example, the model returns new moons on 6 February 02:18 UT-like (latitude −149.43′) and 1 August 22:05 UT-like (+143.96′), and a full moon on 20 February 11:10 UT-like (+84.68′). These are source phase roots, **not solar or lunar eclipse predictions, contact times, or visibility claims**. In particular the phase-latitude values do not constitute a solar shadow-intersection test. NASA's independent published 2027 catalog lists solar eclipses on 6 February and 2 August and lunar penumbral events on 20 February, 18 July and 17 August: https://eclipse.gsfc.nasa.gov/OH/OH2027.html. Its future events are predictions, not observations.

## Reproduction and missing work

Requires `pyswisseph` 2.10.3.2 and Swiss ephemeris files in `SS_SWISS_EPHE_PATH`; the script rejects fallback results unless the Swiss file flag is returned. Files obtained from the public `aloistr/swisseph` repository:

* `semom36.se1`: SHA-256 `950dbc6bd68137376872b2c684a5bf01c4556e323c2fa6a8c693610e4c777638`
* `seplm36.se1`: `c1cd46b32bc43322a4e7723bd9399edbd3f982fc929c9356f1035b0a1d09f05d`
* `semo_18.se1`: `1ca07bd67c24374d77226180c20a4f9996cba013697894810518e7eb582ca4f7`
* `sepl_18.se1`: `9f057b316b1890a7f9340d0bf92db96edbab4939dbcc54762b62f6a70a059eb0`

Run `PYTHONPATH=optimized SS_SWISS_EPHE_PATH=/path/to/ephe python benchmarks/ss-swiss-kali-pilot.py`. A complete test still requires source-compatible initialization of solar and lunar apsides, explicit frame and clock treatment, dense historical checkpoints, held-out 2000–2026 eclipse contact/visibility comparisons, a full 2027 eclipse search, uncertainty propagation, and regression tests. No other planetary revolution counts or stars enter this pilot.
