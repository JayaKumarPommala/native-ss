# Why the lunar tilt estimates disagree

**The SS rules used here lack an independently varying lunar latitude scale.** The earlier table measured a small periodic component of the trajectory pole. Its numbers are neither the Moon’s overall inclination nor Earth’s obliquity.

The [original decisions](../../benchmarks/ss-lunar-phases/diagnostics.csv) include 54 cases in which different terms give indistinguishable answers on the sampled dates. The [new ledger](../../benchmarks/ss-lunar-phases/refits.csv) gives each case a separate comparison with additional SS-selected dates. All 54 new fits separate the requested components. The original 54 remain ambiguous on their own. No historical sighting was created by resampling.

## Check the original table first

Take a direction at the center of a three-hour interval on each side. Its cross product with the difference of the bounding directions gives a normal to the local trajectory. The earlier calculation projected that normal’s tilt at twice the Sun–node angle. For an independent computational check at exactly the same instants, take the Swiss geocentric Cartesian position and velocity, form their cross product, then project its tilt with the same phase design.

| UT window | SS from directions | Swiss from directions | Swiss from velocity |
| --- | ---: | ---: | ---: |
| 1500–1519 | 0.00010907° | 0.13505668° | 0.13505446° |
| 1800–1819 | 0.00005727° | 0.13511634° | 0.13511410° |
| 2011–2030 | 0.00008395° | 0.13523674° | 0.13523449° |

The largest difference between the two Swiss methods is 0.000002254° (about 0.0081 arcsecond). This makes an error in the three-direction approximation an implausible explanation for the roughly 0.135° gap. Both methods share the same ephemeris, so this checks internal consistency only. The [previous daily projection](../../benchmarks/ss-manda-karna/summary.json) also sees a component near 0.135° at this frequency.

## What can be derived independently from SS?

Use the mean Moon L, Sun S, lunar apogee A and node N. Write M = L − A − 180°, D = L − S and T = 2(S − N). The candidate evection phase is E = 2D − M. Testing these harmonics is a research choice.

* [SS II.34–43 and Raṅganātha](https://vishvasa.github.io/jyotiSham/observation/history/hindu/sUrya-siddhAntaH/sarva-prastutiH/02/) give a single lunar manda operation. Its tabular correction f(A − L) repeats whenever A − L repeats. Changing S at that fixed argument leaves f unchanged. Thus its explicit sine and cosine coefficients in E both vanish.
* [SS I.68–70](https://vishvasa.github.io/jyotiSham/observation/history/hindu/sUrya-siddhAntaH/sarva-prastutiH/01/) fixes a limiting latitude of 21600′/80 = 270′. II.57 (Shukla II.56) gives β = 270′ J(λ − N)/R for true lunar longitude λ. Away from the nodes, βR/J(λ − N) is identically 270′. Its sine and cosine coefficients in T vanish as well. [Parameśvara print check](MANDA_KARNA.md) documents the lunar divisor and why a disk distance correction cannot furnish either amplitude.

Both sine witnesses return 0° for **explicit evection and latitude-scale modulation** in the matched-anomaly test. This conclusion applies to the equations. It says nothing about a zero physical variation. A pole inferred from neighboring directions uses a moving node, tabular latitude and finite differences. Its projection on a finite time window can be small and nonzero while the underlying latitude scale stays fixed. No independently measured nonzero amplitude follows from the [reviewed observation sources](../../benchmarks/ss-lunar-phases/evidence.csv). The historical result remains null.

## Resolve the sampling ambiguity with SS angles

The [original analysis](LUNAR_PHASES.md) found, per time window and per source, four ambiguous quarter-only cases, four new/full-only cases and one four-phase evection case. Three windows and two sources give 54 decisions. These are related experiments, not 54 separate physical quantities.

[SS II.64, 66 and 69 with notes](https://vishvasa.github.io/jyotiSham/observation/history/hindu/sUrya-siddhAntaH/sarva-prastutiH/02/) and [XIV.12](https://vishvasa.github.io/jyotiSham/observation/history/hindu/sUrya-siddhAntaH/sarva-prastutiH/14/) give a tithi of 720′ = 12° and a half tithi of 6°. We use these angular units on the existing **mean** phase clock. These instants are not true tithi boundaries or observed quarters. The sampling design below is our derivation.

1. At D = 0°, 90°, 180° or 270°, twice D is a multiple of 180°. Consequently the two terms with arguments 2D + M and 2D − M share a cosine and have opposite sines. The corresponding latitude pair has the same problem. At only new/full or only quarters even the main terms coincide with the targets.
2. Within each family sample at offsets of 0, ±3 and ±6 tithi units from its cardinal directions. This makes five equally spaced values of 2D modulo 360°, since 2 × 3 × 12° = 72°. The sums of the sine and cosine over these five phases vanish for both 2D and 4D. That breaks the original phase coincidences. M and T also advance between dates, so actual rank is checked separately.
3. New/full dates and additions land at D = 0° modulo 36°. Quarter dates and additions land at 18° modulo 36°. Each family has ten elongations per month. Their union uses twenty elongations at 18° intervals. This preserves all original cardinal dates in each affected family. The old eight-phase results are separate controls.
4. For each window the same exact SS schedule drives both sources. SS inputs never include Swiss positions, phases or amplitudes. Each new fit uses only its own source and retains its original background terms. Intercepts, trends and harmonic coefficients are measurement outputs only. No fitted value feeds the engine.

There are 2,969 distinct original cardinal dates and 11,872 additional dates across the windows. All 54 reruns gain two independent target columns. A separate SVD solution of each fit using the archived directions agrees within 1 × 10⁻¹³° and finds a maximum condition number below 4.4. This confirms numerical separation within the tested models. It does not bound omitted harmonics or observational errors.

## Expanded model on the combined twenty-phase grid

| UT window | SS evection | Swiss evection | SS pole variation | Swiss pole variation |
| --- | ---: | ---: | ---: | ---: |
| 1500–1519 | 0.00000304° | 1.274077° | 0.00003224° | 0.134950° |
| 1800–1819 | 0.00000436° | 1.274114° | 0.00002809° | 0.135007° |
| 2011–2030 | 0.00000366° | 1.275015° | 0.00003351° | 0.135158° |

Values are fitted semiamplitudes in degrees. Differences from the original table reflect the changed sampling. The [summary](../../benchmarks/ss-lunar-phases/resampling.json) gives both pole methods. The comparison uses [Swiss Ephemeris](https://www.astro.com/swisseph/swephprg.htm) 2.10.03 with Moshier, true geocentric coordinates in the mean ecliptic of date, proleptic Gregorian UT labels and the repository’s R94 nominal JD mapping. The SS trajectory and its matched-anomaly tests use unchanged counts, phases and jyā witnesses. No bīja was added.

## Reproduce

    export PYTHONPATH=optimized
    python -S benchmarks/ss-lunar-phases/resample.py --ss-only
    python -S -m unittest discover -s tests -p 'test_ss_lunar_resampling.py'
    python benchmarks/ss-lunar-phases/resample.py
    python benchmarks/ss-lunar-phases/verify_resampling.py

The first command after export computes all 27 native results without site packages. It uses the earlier decision list solely to identify the experiments. The second replays the archive offline. The third generates the full comparison with pyswisseph 2.10.3.2, checking each original cardinal sample before publishing. The fourth uses NumPy for the independent numerical check. Each CSV records exact dates and angles in degrees for [1500](../../benchmarks/ss-lunar-phases/resampled-1500.csv), [1800](../../benchmarks/ss-lunar-phases/resampled-1800.csv) and [2011](../../benchmarks/ss-lunar-phases/resampled-2011.csv) start years.
