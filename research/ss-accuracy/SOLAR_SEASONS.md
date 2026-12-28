# Solar daily motion and seasonal timing, 1400–2026 CE

The daily motion fix removed 38,171 inconsistent solar rates across 229,004 days.
It left every daily solar longitude and all 2,508 seasonal event times unchanged.
The annual and March–September discrepancies remain under the two tested readings.

## What was corrected

The Raṅganātha and GRETIL tables differ at 67.5° and 82.5°. The native daily
motion helper took its adjacent sine differences from the default table even
when the caller selected Raṅganātha. It now uses the same table for those
differences and the epicycle calculation. The default table is unchanged.

[SS II.47–49 and the commentaries](https://vishvasa.github.io/jyotiSham/observation/history/hindu/sUrya-siddhAntaH/sarva-prastutiH/02/)
use a tabular sine difference for daily motion. Kamalākara also describes the
change between successive manda corrections. The tabular approximation and
the finite change of longitude over a full day can differ. The regression
compares the helper with the independent rational implementation of the same
tabular rule for all seven grahas.

The previous revision was `7d0291e5d0c2af3831047b4df2e59d342dc1b90f`.
The maximum rate correction was 4.792 arcseconds per day. For the Sun, the
largest change in the II.46 apparent-time correction was 0.029 arcseconds.
The mean civil-time longitude function does not call the daily motion helper.

## Annual return

[SS I.29–58](https://vishvasa.github.io/jyotiSham/observation/history/hindu/sUrya-siddhAntaH/sarva-prastutiH/01/)
gives 4,320,000 solar revolutions per 1,577,917,828 civil days, with 387
eastward solar apsidal revolutions per kalpa. The entire comparison lies on one
limb of [III.9–12](https://vishvasa.github.io/jyotiSham/observation/history/hindu/sUrya-siddhAntaH/sarva-prastutiH/03/).
With the existing first-quarter subtraction convention, ayana increases by
54 arcseconds per SS sidereal year throughout this interval. Parameśvara's
Kali 4533 value of +14° agrees with this convention to the reported precision.
It gives no independently timed pair of solar positions for measuring drift.

The combined mean rate gives a 365.243538001-day tropical period. Swiss
averages 365.242219220 days across 626 returns each of four seasons. The
difference is 113.943 seconds per year. Comparing the actual corrected SS
crossings with Swiss gives 113.912 seconds on average for Raṅganātha and
113.764 seconds for GRETIL. These are interval averages. Individual returns
vary. A constant longitude offset cannot change the mean rate.

## Why the March–September difference persists

At the two Swiss equinox instants in 2026, the SS mean Sun plus ayana
advances 183.713279°. Ending exactly 180° farther along would require a
3.713279° fall in the manda correction. The two SS anomalies have opposite
sine signs, so the fall equals the sum of the two correction magnitudes.

[II.34, 38 and 39 with Raṅganātha, Parameśvara and Kamalākara](https://vishvasa.github.io/jyotiSham/observation/history/hindu/sUrya-siddhAntaH/sarva-prastutiH/02/)
constrain the solar epicycle circumference to 13°40′ through 14°. At the
existing phases, the inverse jyā is increasing. Evaluating the lower endpoint
at both instants therefore bounds the sum from below. This inequality is
checked separately from prediction. No epicycle or phase was substituted
into the engine.

| Reading | Minimum fall in 2026 | Computed fall in 2026 | Excess interval in 2026 |
| --- | ---: | ---: | ---: |
| Raṅganātha | 4.253319° | 4.255633° | 13.787 h |
| GRETIL | 4.251667° | 4.254020° | 13.684 h |

In every one of the 627 years the minimum exceeded the required fall by at
least 0.45245° for both tables. Thus no interpolation within those limits
at these phases can reproduce both Swiss equinox longitudes simultaneously.
The test does not identify a unique historical cause or exclude other
textual readings. Swiss supplies computed comparisons, not dated observations.

## Reproduce

Use the project dependencies, pyswisseph 2.10.3.2 and Swiss files for
1200–1799 and 1800–2399. Run from the repository root.

```sh
PYTHONPATH=optimized python -m unittest discover -s tests -p test_ss_bhukti_witness.py
PYTHONPATH=optimized python benchmarks/ss-solar-clock/seasonal.py --ephe /path/to/ephe
```

The [comparison](../../benchmarks/ss-solar-clock/seasonal.py) uses Gregorian
dates at 00 UT from 1400-01-01 to 2026-12-28 inclusive, the repository's
nominal Kali civil day axis and independent roots of geocentric geometric
longitude at 0°, 90°, 180° and 270°. Swiss flags are SWIEPH, TRUEPOS and
NONUT. The run rejects fallback ephemerides. The [results](../../benchmarks/ss-solar-clock/seasonal.json)
include both witnesses. No Swiss value enters an SS forecast.
