# Where the lunar calculation stops

**The benchmark now selects the right interval at sine-table boundaries. The evection discrepancy remains.** Holding the Moon’s position relative to its apogee fixed gave zero longitude response from every source-based variant in the screen. The Swiss reference changed with the Sun–Moon angle.

[Native report](../../benchmarks/ss-lunar-loop/native.json) · [Swiss report](../../benchmarks/ss-lunar-loop/comparison.json) · [Native log](../../benchmarks/ss-lunar-loop/native.jsonl) · [Swiss log](../../benchmarks/ss-lunar-loop/comparison.jsonl)

## Why the earlier tests kept returning zero

Let L, A and S be mean Moon, lunar apogee and mean Sun. The anomaly M = L − A − 180° measures position from perigee. The elongation D = L − S locates the Moon relative to the Sun. Evection is measured at E = 2D − M.

If the longitude correction is a function of M alone, it has to repeat when M repeats. Changing the interpolation, converting speed to a daily increment, reclassifying the speed or changing distance alone cannot change that fact. A date sample can still have a small projection at E. The paired test removes the repeated part before measuring the residual.

[SS II.1–14 and II.47–51 with commentaries](https://vishvasa.github.io/jyotiSham/observation/history/hindu/sUrya-siddhAntaH/sarva-prastutiH/02/) describes apex attraction, motion classes and the lunar rate calculation. The rule subtracts apsidal motion and uses a sine difference. The following conjunction correction requires inputs the reviewed passages do not give for the Moon. [XII.81–85 with commentary](https://vishvasa.github.io/jyotiSham/observation/history/hindu/sUrya-siddhAntaH/sarva-prastutiH/12/) gives the daily travel scale. See the [source and calculation notes](INSTANT_SPEED.md). This result is limited to the implemented readings. It does not establish that no other commentary could supply a rule.

Earlier [experimental displacements](JOINT_APSIS.md) explicitly introduced the solar angle. They generated a response but failed the amplitude, distance and phase comparisons. They are separate from the source-based screen. The previous 82.68% reduction concerned the difference between a daily average and a local rate when the time label moved to the midpoint. It did not measure improved lunar longitude against Swiss.

## Where the Sun enters the calculation

The Sun is available on every date. The decisive step is the choice of arguments in the lunar correction.

1. [Epoch rules](../../optimized/ss_accuracy/epoch_rules.py) compute the mean Sun, mean Moon, lunar apsis and node. The Moon has no śīghrocca input in this branch.
2. [The planet calculation](../../optimized/ss_accuracy/planet_rules.py) selects `single_manda` for the Moon under [SS II.38–45](https://vishvasa.github.io/jyotiSham/observation/history/hindu/sUrya-siddhAntaH/sarva-prastutiH/02/). The sine, epicycle size and arc use the apsis relative to the mean Moon. II.47–49 uses the Moon’s rate relative to its apsis. The five planets have a separate sequence of corrections.
3. [The benchmark](../../optimized/ss_accuracy/manda_karna.py) likewise calls `geometry(A-L,witness)`. It records the solar phase for analysis after evaluating longitude. The [orbit trace](../../optimized/ss_accuracy/lunar_orbit.py) uses both true positions and rates for elongation and tithi (II.66). Those values depend on the two longitudes and are calculated afterwards.
4. [Bhujāntara](../../optimized/ss_accuracy/source_rules.py) uses the solar equation and lunar daily motion to convert time conventions. The commentary on [II.46](https://vishvasa.github.io/jyotiSham/observation/history/hindu/sUrya-siddhAntaH/sarva-prastutiH/02/) explains its apparent-time purpose. The [earlier control](../../benchmarks/ss-lunar-turns/ss_turns.py) fixed the solar equation. The dated replay varies it and measures the correction alone with the same phase detector. Adding it to a UT prediction would mix time conventions.

For example, in the 2011 group at anomaly 61.365609°, true elongation changes from 322.340752° to 297.241297°. The lunar correction stays at 4.431220°. The time adjustment changes from −0.092872′ to +2.217956′. The report retains exact Julian dates in `solar_path.2011.example`.

The [logger](../../benchmarks/ss-lunar-loop/check.py) compares each of the other 264 dates with the first date of its group using exact rational values before detrending. It checks the orbit and benchmark longitudes for equality at each date under the repository count and Raṅganātha sine table.

| Years | Matched pairs | Elongation changed | Lunar correction changed | Peak time adjustment | Time adjustment at evection frequency |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1500–1519 | 12,672 | 12,672 | 0 | 5.19718′ | 0.00002989° |
| 1800–1819 | 12,672 | 12,672 | 0 | 5.19757′ | 0.00004959° |
| 2011–2030 | 12,672 | 12,672 | 0 | 5.19740′ | 0.00005516° |

The two lunar calculations agreed at all 38,160 dates. Across 38,016 pairs the relative speed and the solar-time adjustment changed every time. The lunar rate and the longitude correction each changed zero times. The small projection in the last column measures a finite sample of the time adjustment alone. It supplies no orbital correction.

## Table boundary corrections

In [the previous revision](https://github.com/JayaKumarPommala/native-ss/tree/ab4d371425bb008bd982d7accf6e520b8c38be93) converting exact multiples of 3.75° into radians and subtracting from π sometimes placed the value just below an integer table index. The instantaneous rate then used an adjacent difference. Of the 96 anomalies evaluated as radians of exact degree multiples, 31 differed from the rational rate oracle in each sine table. The largest such differences were 4.5973′ per day in the recurrence and 6.7435′ per day in the number-word reading.

The [shared index calculation](../../benchmarks/ss-mandocca/jya_cells.py) measures the four-spacing rounding allowance before discarding whole turns, with a minimum scale of one turn (96 cells). The earlier fixed allowance still selected a different rate at 20 of 96 knots after adding ten turns. The velocity calculation takes both component derivatives from the same side at a knot. The original table still has genuine slope changes. No smoothing, astronomical constant change or production engine edit was made.

The [inverse lookup](../../benchmarks/ss-lunar-velocity/velocity.py) also had a boundary error. At the four anomaly angles where the absolute scaled sine reaches 225, roundoff sometimes selected the next interval. Equality now uses the lower interval as in [the exact inverse](../../optimized/ss_accuracy/exact.py). Tests check both sine tables, the two neighboring slopes and equivalent angles through ±1,000 turns.

The loop checks every knot, points 10⁻⁸ degrees on both sides, and three whole-turn representations. Both sine readings and both apsidal counts give 3,456 rate comparisons. A separate one-sided test verifies 192 complex derivatives against the rational position calculation. Regenerating the speed and velocity reports after the fix reproduced their original bytes because those samples did not hit the defect.

## How the loop decides

1. Verify the 32 frozen inputs and reject numerical failures. A failed check raises an error with its location.
2. Test five calculations with two sine tables and two apsidal counts. The five are the received arc, projected arc, integrated rate, scaled sine and inverse-speed trial. Each combination compares 48 fixed anomalies across 16 anomalistic cycles. The 20 combinations are related diagnostic variants.
3. Reject any combination with no angular change above the numerical tolerance of 10⁻¹² radians. A response triggers review. A response by itself does not establish accuracy.
4. Test the detector with two known synthetic complex rotations plus an anomaly-dependent offset and drift. A separate unit test ensures that a distance-only change cannot pass the angular screen.
5. Verify that the dated Sun, elongation and clock control vary. Check the received model against Swiss on matched dates. A change in the lunar correction or lunar rate triggers review. End the run with `SOURCE_RULE_REQUIRED` when the screen and orbit replay both show no response. A new independent angular rule or new source evidence would change the question. Repeating the unchanged candidates cannot.

## Same anomaly, different Sun–Moon angles

The test uses exact rational dates. For each 20-year window, start at January 1 at 00 UT. Choose 48 evenly spaced offsets within one anomalistic cycle and repeat each after exactly 360° of mean anomaly advance, 265 times in total. The same SS clocks define both sets of dates. The Swiss physical anomaly is free to differ from the SS clock.

Within each group, subtract a fitted constant and linear trend from both the complex signal and the sine and cosine predictors. This removes the repeating value and slow drift. Fit log distance plus the imaginary longitude residual in radians to the residualized cosine and sine of E. If the complex coefficients are b and d, the two independent rotations are (b − i d)/2 and (b + i d)/2. The intercept and trend are diagnostic nuisance terms and never enter the engine.

| Years | Dates | SS evection | Swiss evection | Swiss positive magnitude | Swiss negative magnitude |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1500–1519 | 12,720 | 0° | 1.273999° | 0.00620910 | 0.01602639 |
| 1800–1819 | 12,720 | 0° | 1.273946° | 0.00620982 | 0.01602473 |
| 2011–2030 | 12,720 | 0° | 1.274509° | 0.00621252 | 0.01603187 |

The native rotation magnitudes were zero in every window. Swiss Ephemeris 2.10.03 via pyswisseph, Moshier backend, geocentric true positions, mean ecliptic of date, UT. These are modeled comparisons. They do not certify historical observations or supply SS coefficients.

## Run from the repository root

    python benchmarks/ss-lunar-loop/run.py

Use `--offline` to run the native checks without Swiss. The default runs both stages without writing the repository. Use `--save` to refresh the report and logs after both stages succeed. The native process runs with site packages disabled. The external report identifies the native result by SHA-256. CI runs the targeted regression tests, including a deliberate reproduction of the old boundary defect.


## Trace a calculation

    python benchmarks/ss-lunar-loop/run.py --trace 2> lunar-trace.jsonl

Add `--offline` to omit Swiss. The normal summary stays on standard output. Standard error streams JSON Lines as each stage runs. The redirection keeps the trace even on failure.

* `FORMULA_TRACE` records the first date of each fixed-anomaly group during screening (192 records). It includes exact fractional Julian day UT, mean longitude, anomaly, evection phase, sine witness and count profile. Intermediate values include bhujaphala, koṭiphala, karṇa, the two manda angles, integrated arc, local rate correction and scaled arc.
* `SOLAR_PATH` counts exact changes by field in each window. `--trace` adds a `SOLAR_PAIR` for each window. `SOLAR_PHASE_MISMATCH`, `ORBIT_REPLAY_MISMATCH` and `SOLAR_CONTROL_INACTIVE` stop the run if the epochs, longitude calculations or solar controls fail.
* Every screened row must have five channels. Both components of each channel and the values used in the matched replay must be finite. `CHANNEL_COUNT` or `NONFINITE_SAMPLE` stops the run. A missing output can no longer be mistaken for zero response.
* `SAMPLE_FAILED` gives the failing date, phase inputs, available channel and original exception even without `--trace`. `FAILED` identifies the stage. The runner preserves child diagnostics and exits with a failure code. Invalid numbers are displayed as strings in logs only. Numeric results still reject non-finite values.
* `STOP` with `SOURCE_RULE_REQUIRED` reports the outcome of a completed screen. It does not indicate a program crash.
