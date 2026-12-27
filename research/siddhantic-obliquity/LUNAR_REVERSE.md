# Why the disk inversion misses 49.02% of lunar evection

The earlier inversion used Swiss apparent diameters in SS IV.2. It produced **0.649490°** against **1.274009°** from Swiss longitude. This measures the error of an inverse diameter proxy. The literal SS longitude calculation does not itself predict 0.649490°. The independent historical values remain unknown.

## 1. What the text and implemented rules contain

- [SS I.68–70](https://vishvasa.github.io/jyotiSham/observation/history/hindu/sUrya-siddhAntaH/sarva-prastutiH/01/) fixes a lunar limiting latitude of 21,600′ / 80 = 270′. The 4.5° latitude scale and a periodic change in orbital inclination are different quantities.
- [SS II.34, 38–39, 43, 47 and 56–57](https://vishvasa.github.io/jyotiSham/observation/history/hindu/sUrya-siddhAntaH/sarva-prastutiH/02/) gives the Moon one manda correction. Lunar latitude uses the node and trijyā. Burgess discusses the absent second inequality in his notes on the lunar equation. [GRETIL Sanskrit text](https://gretil.sub.uni-goettingen.de/gretil/corpustei/transformations/html/sa_sUryasiddhAnta.htm).
- [IV.1–5 with Burgess, Raṅganātha and Kamalākara](https://vishvasa.github.io/jyotiSham/observation/history/hindu/sUrya-siddhAntaH/sarva-prastutiH/04/) supplies disk and shadow constructions. Burgess distinguishes inverse distance from apparent speed. The IV.5 commentaries discuss the shadow triangle and approximations. [VI.6–8 and 14–22](https://vishvasa.github.io/jyotiSham/observation/history/hindu/sUrya-siddhAntaH/sarva-prastutiH/06/) presuppose supplied offsets and contacts.
- The [existing derivation](LUNAR_AXES.md) uses [XII.81–89 and commentary](https://vishvasa.github.io/jyotiSham/observation/history/hindu/sUrya-siddhAntaH/sarva-prastutiH/12/) for uniform motions. Their combinations yield candidate periods of 31.811873 and 173.312309 days. The choice of harmonics is a research hypothesis.

Let L, S, A and Ω be mean Moon, Sun, lunar apogee and node. Set D = L − S and M = L − A − 180°. At fixed M the lunar manda correction is fixed. At fixed lunar position relative to the node, the scale of the latitude sine is fixed. A quarter-turn of S reverses both candidate harmonics, 2D − M and 2(S − Ω), while leaving those rules unchanged. Consequently neither explicit harmonic is present.

**Executable check.** For each of two sine witnesses, start at 96 evenly spaced anomaly phases. At each start evaluate the engine again one and two exact anomalistic months later. Solar phases change. Extract the longitude correction and divide signed latitude by the tabular node sine normalized to radius. Solve three equations y = c + a cos θ + b sin θ at the three phases. This isolates a candidate term if it is the only extra sinusoid. Both maximum recovered coefficients √(a²+b²) are zero for both witnesses. Tests inject known nonzero coefficients to verify the solver. These zeros describe the equations, with no claim of zero physical variation.

## 2. A second reading and an observation search

[Parameśvara, Sūryasiddhāntavivaraṇa, ed. K. S. Shukla, 1957](https://archive.org/details/suryasiddhanta-shukla) · [searchable OCR](https://archive.org/stream/suryasiddhanta-shukla/S%C5%ABryasiddh%C4%81nta%20%28with%20Parame%C5%9Bvara%29%20ED%20Shukla%20%281957%29_djvu.txt). The numbering differs between editions. The [printed-page check](MANDA_KARNA.md) verifies these readings and their variant notes in the scan. Shukla reports omissions of IV.2 and disputed support for IV.7–8.

| Passage in the searchable text | Check |
| --- | --- |
| 5195–5206, 8039–8047 | The observer compares emergence with calculated time, and reverses the sign of lunar latitude for the drawing. No dated measurement accompanies these instructions. |
| 5985–5993 | Lunar departure uses the Moon minus node, the limiting latitude and trijyā. |
| 7237–7251, 7295–7305 | Alongside the motion rule, a reading scales the diameter by trijyā divided by manda hypotenuse K. Inverting it gives K/R = 32′ / d for lunar diameter d. It determines a distance ratio. It leaves transverse motion unspecified. |
| 7340–7344 | A shortcut gives d = 10v / 247 for v in arcminutes per day. At d = 32′ it gives 790.4′ per day. The prior Swiss disk series yields only 0.649341° at the evection frequency. |

The logarithmic K/R component from the disk differs from the Swiss logarithmic range component by about 0.0012% of its magnitude at the prior frequency. This test is expected to agree because the same ephemeris generated the diameters. It does not authenticate a historical distance series.

[Gangooly edition of Burgess with Sengupta introduction, Calcutta 1935](https://classicalastrologer.com/wp-content/uploads/2018/04/surya_siddhanta_english.pdf). The supplied 474-page scan has SHA-256 f765db0ab38947af21e394d2ceac308712d05d571e01b7827128c13656d2d231. The introduction on PDF p. 49 discusses a later second inequality attributed to Mañjula. No later coefficient was imported. The mean disk comparison in the note on IV.1 has no dated sequence. The 1854 comparator is from an 1845 publication, the 1860 calculation uses an almanac comparison, and the editor’s 1933 and 1935 examples are calculations. See [the 13 evidence checks](../../benchmarks/ss-lunar-reverse/evidence.csv) and [the earlier dated review](../ss-accuracy/DATE_REVIEW_14.csv). None supplies independent, phase-resolved lunar observations. This review does not exhaust untranscribed manuscripts.

## 3. Reverse engineering the shortfall

The following elementary coordinate identity is an external diagnostic. No conservation law, gravitational constant or solar torque is assumed. For geocentric Cartesian position and velocity components in the same ecliptic frame, write r for distance, β for latitude, and H for the projected cross product.

    H = x vᵧ − y vₓ
    dλ/dt = H / (x² + y²) = H / (r² cos² β)

One inverse distance describes disk size to first order. Longitude speed has two inverse-distance factors as well as a varying numerator and a projection factor. For a quantitative split, let F denote the same mean-subtracted Hann projection used in the earlier analysis. Write q = d / 32′ and V = longitude speed / SS mean speed. At a nonzero frequency, using fixed units,

    F(log V) = −2 F(log r) − 2 F(log cos β) + F(log H)

Start at F(q), convert to log disk, replace that with inverse log range, add the second range term and the other factors, then convert back to F(V). Each entry below is 100 times the real part of its complex contribution divided by F(V). This preserves phase and makes the contributions additive. It is one explicit accounting convention, not a unique physical attribution.

| 2011–2030, original comparison period 31.811997 days | Percentage points of Swiss speed signal |
| --- | ---: |
| Original linear disk proxy | 50.98021 |
| Convert disk to logarithm | +0.42015 |
| Log disk to negative log range | −0.00056 |
| Second inverse-distance factor | +51.39981 |
| Latitude projection | +0.16560 |
| Variation of H | −8.42338 |
| Log speed to linear speed | +5.45817 |
| Total before rounding | 100.00000 |

The prior shortfall is 100 × (1 − 0.6494900885 / 1.2740085659) = 49.019959%. The speed equivalent is 1.27400438° and the disk phase differs from speed by just −0.00602°. The identity reproduces the Swiss longitude speed to less than 2 × 10⁻¹⁴ degrees/day in these windows.

**Why a square-law patch is unsuitable.** Replacing q by q² without a multiplier produces 1.289862° at the original period. It increases daily mean absolute speed error from 0.523085 to 0.729089 degrees/day. Both earlier windows also worsen. This trial remains in the benchmark only.

## 4. Estimate both components from directions alone

The estimator accepts daily geocentric ecliptic directions. The following operations are our numerical analysis. They are not attributed to a Sanskrit verse.

1. Wrap each longitude increment across zero. Constant drift becomes constant in first differences. The magnitude response to a sinusoid of period P days is 2 sin(π/P), so divide the projected increment amplitude by that factor.
2. Convert the measured longitude and latitude into a unit vector u. Form chords Cⱼ = u(t+j) − u(t−j) for j = 1, 2, 3 days. The combination 45 C₁ − 9 C₂ + C₃ cancels the cubic and fifth-order terms. Its overall scale cancels in the direction of u crossed with that combination. Take the acute angle of this pole to the ecliptic pole. The first and last three days have no centered estimate.
3. Project the inclination series at the solar-node period. The comparison uses Swiss velocities only after estimating both signals from directions. The 20-year windows are synthetic data, with no phase fitting or peak search.

| UT interval | Daily samples | Evection from directions | Swiss speed equivalent | Inclination variation from directions | Swiss velocity pole |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1500–1519 | 7,304 | 1.274022° | 1.274019° | 0.135082° | 0.135082° |
| 1800–1819 | 7,304 | 1.274071° | 1.274069° | 0.135099° | 0.135099° |
| 2011–2030 | 7,305 | 1.274001° | 1.273999° | 0.135067° | 0.135067° |

These are semiamplitudes at the two fixed SS-derived periods. A finite window can mix nearby terms. The input directions and reference channels share [Swiss Ephemeris](https://www.astro.com/swisseph/swephprg.htm) 2.10.03 with the Moshier backend. We use proleptic Gregorian dates at 00 UT, true geocentric positions and speeds in the mean ecliptic of date, and apparent disk diameters from pheno_ut. This verifies reconstruction on the same ephemeris. Independent measurements are still needed for physical certification.

## Reproduction

    export PYTHONPATH=optimized
    python -m ss_accuracy.lunar_reverse examples/ss_lunar_reverse.json
    python -m unittest discover -s tests -p 'test_ss_lunar_reverse.py'
    python benchmarks/ss-lunar-reverse/compare.py

Only the last command needs pyswisseph 2.10.3.2. Optional daily_directions contains rows [day, longitude_deg, latitude_deg] on consecutive days in a common geocentric convention. Use at least 348 rows. Longer series reduce leakage from other lunar terms. The outputs distinguish the literal SS tests, the absent historical series and any user-supplied series.

For the modern replay join geometry.csv to [the previous daily archive](../../benchmarks/ss-lunar-amplitudes/daily.csv) on jd_ut. The geometry columns give latitude in degrees, range in AU and H in AU²/day. The comparison script regenerates all three windows and the archived summary.
