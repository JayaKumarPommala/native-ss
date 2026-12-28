# Instantaneous lunar speed and the two rotations

**The II.47–49 rate varies with the lunar anomaly. Its ordinary speed amplitude is 1.155971° per day, 19.39% below Swiss. It supplies no independent evection term.** The source passages fix a daily mean travel scale and a variable longitude rate. They leave instantaneous distance and total three-dimensional speed undetermined.

[Native calculations](../../benchmarks/ss-instant-speed/native.json) · [Swiss comparison](../../benchmarks/ss-instant-speed/comparison.json) · [Table trace](../../benchmarks/ss-instant-speed/speed-trace.csv) · [Native diagnostics](../../benchmarks/ss-instant-speed/native.jsonl) · [External diagnostics](../../benchmarks/ss-instant-speed/comparison.jsonl)

## Reading the specified passages

Only the sections below and their attached commentaries are used to interpret the rule. The run takes the existing mean clocks, epicycle limits and two sine tables as frozen numerical inputs. These extracts alone do not reconstruct those inputs. All integrations, Fourier coefficients and bounds below are our analysis.

| Source | Reading and consequence |
| --- | --- |
| [SS II.1–11, Raṅganātha and Parameśvara](https://vishvasa.github.io/jyotiSham/observation/history/hindu/sUrya-siddhAntaH/sarva-prastutiH/02/) | Forward and backward displacement toward the apex and north–south displacement by the node describe different effects. II.9 contrasts the luminaries. II.10 and Raṅganātha discuss the two apices for the five planets. Parameśvara’s discussion of a smaller disk and longer hypotenuse there concerns Mars and the others. No quantitative lunar response to solar elongation was found here. |
| [II.12–14, Kamalākara and Parameśvara](https://vishvasa.github.io/jyotiSham/observation/history/hindu/sUrya-siddhAntaH/sarva-prastutiH/02/) | The eight names describe regimes. Kamalākara compares direction, growth or decline and mean rate. Parameśvara also refers to motion history around a reversal. Classifying the rate supplies no extra acceleration. |
| [II.47–49, Raṅganātha, Parameśvara, Kamalākara and Burgess](https://vishvasa.github.io/jyotiSham/observation/history/hindu/sUrya-siddhAntaH/sarva-prastutiH/02/) | Subtract the apsidal advance before scaling the correction. Apply the result to the full mean lunar rate. Parameśvara identifies the current sine interval. Kamalākara explains the rate through the change in the correction between today and tomorrow. Burgess’s example exposes sensitivity to the choice of interval. |
| [II.50–51 with Parameśvara](https://vishvasa.github.io/jyotiSham/observation/history/hindu/sUrya-siddhAntaH/sarva-prastutiH/02/) | The śīghra rate operation needs a conjunction rate and the moving hypotenuse from the fourth correction. These passages provide no such lunar stage. Substituting the Sun for a lunar śīghrocca would introduce an extra assumption. |
| [XII.81–85 with Raṅganātha](https://vishvasa.github.io/jyotiSham/observation/history/hindu/sUrya-siddhAntaH/sarva-prastutiH/12/) | The common daily travel follows from a full-cycle distance divided by days. XII.83 converts travel to angular motion. XII.84 converts a circuit to diameter and height. XII.85 gives 324,000 yojanas for the lunar circuit. This supplies no separate time series of instantaneous lunar radius. |

## What varies during a day?

Let L, A and S be the frozen mean longitudes of Moon, lunar apogee and Sun. Use M = L − A − π, u = A − L, n = L̇ and ω = n − Ȧ. With normalized signed sine j = J(u)/R, table difference ΔJ and epicycle fraction ρ, the local interpretation is

    H = 32/360       B = (31 + 40/60)/360       ρ = H − (H − B)|j|
    s = +1 for 90° ≤ u < 270°, otherwise −1
    λ̇ = n + s ω ρ ΔJ/225

The main run uses the Raṅganātha recurrence. At Burgess’s example anomaly of 318°46′15″ the correction rounds to −53′31″ per day and the result to 737′04″ per day, matching the worked example. The code also checks both witnesses against the frozen engine.

- Mean daily travel from XII is 11,858.716932 yojanas. There are 15 yojanas per arcminute on the mean circle.
- The local rate spans 12.015022°–14.337683° per day. Mapping that rate to the fixed circle gives 10,813.52–12,903.91 yojanas per day. This is an angular equivalent. It cannot measure the distance traveled on a changing orbit.
- On 960 anomaly samples the one-day classification gives 223 each in mandā, mandatara, śīghra and śīghratara. The 68 samples around flat or turning speeds remain unclassified. A half-day check gives 231 each and 36 unclassified. All rates remain direct.

**Table discontinuities matter.** The largest one-sided jump is 4.59734′ per day for the recurrence and 7.04878′ per day for the number-word witness. As a conditional test, imposing constant transverse speed and r = n/λ̇ gives a radius jump of up to 0.005951 mean radii. That literal inverse construction cannot describe continuous lunar distance. We did not smooth it or change the source tables.

## Today, tomorrow and the local derivative

Because J is linear within each cell, integrate the signed local rate exactly with the position zero at perigee. The resulting angular residual F is in radians. Separately evaluate the scaled sine as an arcminute correction G following Kamalākara’s explanation on II.49.

    F(M) = π R/10800 × [H j − (H − B) j |j|/2]
    G(M) = π R/10800 × ρ j

Differentiating F gives the II.47–49 rate correction. Differencing G also changes the size factor between dates. These are separate reconstructions. Neither replaces the existing engine longitude.

| Calculation | Ordinary longitude semiamplitude | One-day change semiamplitude |
| --- | ---: | ---: |
| Integrated local rate F | 5.069453° | 1.153468° |
| Scaled sine difference G | 5.046948° | 1.148347° |
| Swiss | 6.288737° | 1.430898° |

A one-day difference is centered half a day after its start. Its first harmonic relative to the derivative has phase ω/2 and magnitude sin(ω/2)/(ω/2) when rates are expressed per day. The predicted lead is 6.532485° and the Swiss mean is 6.532498°. Comparing the integrated one-day change with a local rate at the start gives RMS 5.66009′ per day. Using the midpoint reduces that to 0.98007′ per day. The two daily reconstructions differ by 0.25444′ per day RMS. This timing effect explains a phase offset. It supplies no additional solar term.

## Deriving both rotations

Write Z = log r + i F. For a fixed reference circle r = 1. For each sign σ = +1 or −1 independently, the rotation from the rate and the one from the daily difference are

    Cσ = mean[(λ̇ − n) exp(−iσM)] / (σω)
    Cσ = i mean[(F(M+ω) − F(M)) exp(−iσM)] / (exp(iσω) − 1)

Direct integration of iF supplies a third check. The quadrature splits at every present and shifted table knot. On the finest grid the three methods agree within 10⁻¹⁴ for the primary inputs. The corresponding G calculation uses its own daily difference. Rotation coefficients are dimensionless. SS values below are signed real parts at the ordinary anomaly.

| Construction | C₊ | C₋ |
| --- | ---: | ---: |
| Local rate on mean circle | +0.044239327 | −0.044239327 |
| Scaled sine on mean circle | +0.044042927 | −0.044042927 |
| Local rate with discontinuous inverse-radius trial | +0.000288988 | −0.088189667 |

**The mean-circle pair identifies the angular contribution only.** The full pair needs a distance rule. For D = L − S and E = 2D − M, hold M fixed and average over D. Both angular projections contain mean(exp(±2iD)) = 0. The eight classifications are functions of the same anomaly history, so they preserve the cancellation.

There is a stronger test even if a separate solar-dependent distance is allowed. A real log distance adds a conjugate pair (q, conjugate(q)). With no angular term the residual from any target pair (a,b) has the following minimum, reached at q = (a + conjugate(b))/2.

    minimum pair error = |a − conjugate(b)| / √2

This follows by minimizing |a − q|² + |conjugate(b) − q|² about their midpoint. For the Swiss evection coefficients the smallest such error over all 52 decades is 0.015719. This is a diagnostic lower bound for those target coefficients. No q enters the native model. A distance adjustment alone cannot recover the missing angular signal.

## Swiss comparison

| Clock | SS local speed amplitude | Swiss speed amplitude | Swiss joint abs C₊ | Swiss joint abs C₋ |
| --- | ---: | ---: | ---: | ---: |
| Ordinary anomaly M | 1.155971°/day | 1.434000°/day | 0.027669559 | 0.082089614 |
| Evection E | 0 | 0.251630°/day | 0.006209808 | 0.016025853 |

The Swiss joint columns include distance. For the same angular-only comparison used on the SS mean circle the Swiss magnitudes in both directions are 0.054879586 at M and 0.011117830 at E. The Swiss log path-speed amplitudes computed from the three geocentric velocity components are 0.054235 and 0.008585 respectively. These distinguish total motion from longitude speed.

| Paired UT years | SS sampled speed at E | Swiss sampled speed at E |
| --- | ---: | ---: |
| 1500–1519 | 0.00004780°/day | 0.251633°/day |
| 1800–1819 | 0.00003788°/day | 0.251642°/day |
| 2011–2030 | 0.00002896°/day | 0.251628°/day |

The small SS terms in sampled windows are leakage. The independent phase result is zero. Each window contains 4,947 matched instants. A separate daily comparison covers 189,926 samples in 1500–2009 and 2021–2030, using one additional endpoint per decade for forward differences. The windows overlap. Decade summaries average magnitudes of centered Hann projections. Swiss Ephemeris 2.10.03, Moshier, geocentric true positions and speeds, mean ecliptic of date, UT. These are modeled comparisons only.

## Reproduction

From the repository root, run the native stages before the Swiss replay. No bīja, epoch shift or fitted coefficient is used. The [input manifest](../../benchmarks/ss-mandocca/freeze.json) protects 32 frozen inputs and the external result records the native SHA-256.

    export PYTHONPATH=optimized:benchmarks/ss-mandocca:benchmarks/ss-lunar-turns
    dir=benchmarks/ss-instant-speed
    python -S "$dir/instant_speed.py" > "$dir/native.json.tmp" 2> "$dir/native.jsonl" && mv "$dir/native.json.tmp" "$dir/native.json"
    python -S "$dir/speed_trace.py" > "$dir/speed-trace.csv"
    python "$dir/compare_speed.py" > "$dir/comparison.json.tmp" 2> "$dir/comparison.jsonl" && mv "$dir/comparison.json.tmp" "$dir/comparison.json"
    PYTHONPATH=optimized python -S -m unittest discover -s tests -p 'test_ss_instant_speed.py'
