# Which SS operations generate the two lunar rotations?

**Both rotations appear at the ordinary manda period. Neither survives at the evection period in the received lunar calculation.** The four-stage procedure generates mixed terms for the five planets to which SS assigns it. Testing the earlier proposed solar reflection through the two epicycle components separately explains why the positive rotation almost disappears when they are recombined.

[SS calculation](../../benchmarks/ss-lunar-turns/ss_turns.py) · [SS results](../../benchmarks/ss-lunar-turns/ss.json) · [Bound](../../benchmarks/ss-lunar-turns/limits.py) · [Paired comparison](../../benchmarks/ss-lunar-turns/comparison.json) · [Swiss replay](../../benchmarks/ss-lunar-turns/replay.json)

## Sources and scope

Verse numbers below follow [SS II with Raṅganātha, Parameśvara, Kamalākara and Burgess](https://vishvasa.github.io/jyotiSham/observation/history/hindu/sUrya-siddhAntaH/sarva-prastutiH/02/). See also [K. S. Shukla’s 1957 edition with Parameśvara](https://archive.org/details/suryasiddhanta-shukla), Sanskrit pp. 30–32, 36 and 58–60, the [checked page register](../../benchmarks/ss-manda-karna/readings.csv) and [reading notes](MANDA_KARNA.md).

| Passage | Operation used here |
| --- | --- |
| II.12–14 | Eight descriptions of motion. Kamalākara’s Sauravāsanā on II.13 specifies direction, comparison to mean speed and growth or decline. Parameśvara discusses anuvakrā with path history. We retain the existing Kamalākara classifier and keep the readings separate. |
| II.34–39 | Compute the variable circumference, bhujaphala and koṭiphala. The inverse jyā of bhujaphala supplies the manda arc. |
| II.40–45 | The śīghra procedure uses the moving hypotenuse. II.43 gives one manda operation for Sun and Moon. The five planets use śīghra, manda, manda and śīghra in order. Raṅganātha explicitly explains why there is no śīghra equation for the luminaries. |
| II.46–51 | Bhujāntara is a solar time correction. The lunar rate uses the motion of its apsis. The later śīghra rate adjustment requires a śīghra stage. |
| [IV.1–5](https://vishvasa.github.io/jyotiSham/observation/history/hindu/sUrya-siddhAntaH/sarva-prastutiH/04/) and Parameśvara’s IV.2 variant | The ratio R/K scales the apparent disk. We use the previously documented reconstruction of K. The distance and motion readings are alternatives. |

The complex decomposition, uniform phase integrations and size bound are our mathematical analysis. The solar projection is a separate hypothesis. All SS inputs were computed before scoring. No Swiss-derived parameter, planetary epicycle or bīja is inserted into the lunar rules.

## 1. Define the two rotations

Let L, S and A be mean lunar longitude, solar longitude and lunar apogee. Define M = L − A − 180°, D = L − S and E = 2D − M. Write Z = log(K/R) + i δ, with δ the lunar longitude correction in radians. For Swiss, use log geocentric range and the wrapped residual from L. A constant distance unit cancels. At a phase θ, write the scalar coefficients r and l using the convention Re[c exp(iθ)]. The two rotations in Z are

    C₊ = (r + i l)/2             C₋ = conjugate(r − i l)/2
    Z at θ = C₊ exp(iθ) + C₋ exp(−iθ)

The signs refer to directions in this mathematical representation. They are independent of the Moon’s direct or retrograde status. All rotation sizes below are dimensionless. The measured angular semiamplitude in degrees is 180 |l|/π.

## 2. Derive both terms from bhujaphala and koṭiphala

With R = 3438 and α = A − L, the lunar circumference ratio and components are

    ρ = [32° − 20′ |J(α)|/R] / 360°
    B = ρ J(α)                      C = ρ Jc(α)
    K² = (R + C)² + B²              δ = inverse jyā(B)

A continuous-sine check explains the small counter-rotating term. With ρ₀ = 32/360 and q = (20/60)/360, the normalized raw vector becomes

    (C + i B)/R = −[ρ₀ − q |sin M|] exp(−iM)
    C₊ at M = −2q/(3π)              C₋ at M = −ρ₀ + 2q/π

This follows by averaging |sin M| and |sin M| cos(2M) over a circle. A fixed size would give zero positive rotation here. The SS size variation gives a small second rotation even before computing the logarithm and inverse arc. The actual implementation uses tabular jyā. These are signed real parts on a 960-point anomaly grid using the Raṅganātha recurrence.

| Quantity at M | C₊ | C₋ |
| --- | ---: | ---: |
| Raw vector (C + i B)/R | −0.000196407 | −0.088276085 |
| Angular contribution i δ | +0.044072498 | −0.044072498 |
| Range contribution log(K/R) | −0.044237185 | −0.044237185 |
| Joint signal Z | −0.000164687 | −0.088309683 |

**Why this fails at E.** Fix M and vary D through a complete circle. All four quantities in the table stay fixed. Both averages of exp(±i(2D − M)) vanish. The same proof works after restricting M to any speed class, even with a different weight for every class. The code checks 960 anomalies × 96 elongations per sine witness. It also repeats the cancellation with a nonzero solar equation held fixed under II.46. The latter introduces a solar-anomaly clock, without a dependence on D at fixed anomalies.

## 3. Eight motion categories

Following the existing [motion classifier](../../optimized/ss_accuracy/gati.py), we compare speeds at the center and on both sides using one-day and half-day intervals. Both resolutions must agree. Counts measure equal anomaly samples, not days of observation.

| Category | Test | Raṅganātha | GRETIL |
| --- | --- | ---: | ---: |
| Vakrā | Retrograde speed decreasing | 0 | 0 |
| Ativakrā | Retrograde speed increasing | 0 | 0 |
| Vikalā | Zero at a reversal | 0 | 0 |
| Mandā | Below mean and increasing | 223 | 218 |
| Mandatarā | Below mean and decreasing | 222 | 217 |
| Samā | Exactly mean | 0 | 0 |
| Śīghratarā | Above mean and increasing | 222 | 217 |
| Śīghrā | Above mean and decreasing | 223 | 218 |
| Unresolved | No stable label at the two spacings | 70 | 90 |

The II.47–49 table differences cap the correction at (L̇ − Ȧ) × max(ΔJ)/225 × 32/360. The resulting motion stays between 12.0150° and 14.3377° per day. Retrograde and stationary lunar motion are excluded under this rule. Exact equality is never forced by a tolerance. All unresolved samples remain in the calculation. Each nonempty group independently cancels both E rotations to roundoff. Śīghrā describes fast direct motion. Calling it that does not generate the separate śīghra correction.

## 4. Where the four stages do generate both rotations

For each of the five planets, define D relative to its own śīghrocca and M relative to its own apsis. Use the full II.43–45 stages with half corrections in the first two steps. Measure log(H/R) plus i times the total longitude correction, where H is the last śīghra hypotenuse. These are positive controls on an independent 96 × 96 grid. The 48 × 48 rerun checks stability. The frequencies and H differ by planet. These are not lunar predictions or physical range measurements.

| Body | Positive size at 2D − M | Negative size at 2D − M |
| --- | ---: | ---: |
| Mercury | 0.00055614 | 0.00360456 |
| Venus | 0.00128167 | 0.00631922 |
| Mars | 0.00586413 | 0.03087942 |
| Jupiter | 0.00016466 | 0.00114270 |
| Saturn | 0.00007446 | 0.00052542 |

The intermediate śīghra step changes the input to manda. The final śīghra step then acts on the corrected position. This supplies the mixed dependence absent from the lunar branch. The archive records each stage’s angular contribution and the log hypotenuse separately. The implementation checks its outputs against the engine at actual dates.

## 5. Experimental solar projection through B and C

As a sensitivity check, we reused the [earlier reflected apogee](LUNAR_REFLECTION.md) with its previously examined perpendicular direction. This direction was selected in earlier comparisons. It is not a newly authenticated SS operation. With h = −Ȧ/(2Ṡ − Ȧ), add −hρ J(E) to B and hρ Jc(E) to C. Recompute K and the inverse arc. The table gives signed real parts for the change at E, averaged over independent M and E on a 192 × 192 grid.

| Perturbation | C₊ | C₋ |
| --- | ---: | ---: |
| B only | +0.002649298 | −0.002649298 |
| C only | −0.002643766 | −0.002643766 |
| Both before the inverse jyā | +0.000005550 | −0.005293046 |
| Both with the projected arc | +0.000000536 | −0.005288032 |

Recomputing the nonlinear triangle with both components yields near cancellation in C₊ and reinforcement in C₋. Reversing the reflection reverses both signs. The positive magnitude is about 0.089% of the Swiss mean and the negative magnitude about 33.03%. These percentages apply to separate coefficients. They do not measure total accuracy.

## 6. Can any choice of lunar epicycle size close the gap?

Even if we let an arbitrary rule choose ρ within [19/216, 4/45] as a function of M and D, the maximum departure from the interval midpoint is 1/2160. Keep the direction α fixed at each M. For normalized components j and k of the table, both absolute values are at most one. The midpoint response has zero E components. The following derivative bounds apply on the entire interval, including one-sided slopes at interpolation boundaries.

    |d log(K/R)/dρ| ≤ √2 / (1 − 4/45)
    |dδ/dρ| ≤ (π/48) × 3438 / 224

Only the first two inverse-jyā segments are reachable because ρR ≤ 305.6. The smaller increment is 224. Taking the norm of these bounds and multiplying by 1/2160 bounds each complex rotation by **0.000855966**. Both Swiss minima exceed this limit. This proof covers changes of size alone at fixed direction with the received arc and reconstructed K. It does not constrain a separate change of apsidal direction or a new independent motion rule.

## 7. Swiss comparison and reproduction

[Paired observations and conventions](LUNAR_INVERSE.md) · [Swiss Ephemeris interface](https://www.astro.com/swisseph/swephprg.htm) · [Comparison code](../../benchmarks/ss-lunar-turns/compare_turns.py) · [Fresh replay](../../benchmarks/ss-lunar-turns/verify_swiss.py) · [Regression tests](../../tests/test_ss_lunar_turns.py)

| Evection magnitude | Positive rotation | Negative rotation |
| --- | ---: | ---: |
| Received SS, balanced angles | 0 | 0 |
| Reflected B and C, experimental | 0.000005550 | 0.005293046 |
| Swiss minimum across 52 decades | 0.006208189 | 0.016021841 |
| Swiss mean across 52 decades | 0.006209808 | 0.016025853 |

The paired comparison uses the earlier 14,841 SS-selected dates across 1500–1519, 1800–1819 and 2011–2030. Small residuals on finite windows are expected from other frequencies. For example, the 2011–2030 native magnitudes are approximately 0.000000007 and 0.000000632. We separately regenerated 189,926 daily positions over 1500–2009 and 2021–2030 at 00 UT with Swiss 2.10.03 Moshier, true geocentric mean ecliptic of date, without nutation. A direct complex sum with a Hann window reproduced the archived 104 scalar-series complex coefficients within 1.3 × 10⁻¹⁶. This verifies the comparison on one ephemeris. Independent historical measurements remain unavailable.

From the repository root, use the following commands. Only the last requires pyswisseph. The first two scripts never read the Swiss archives.

    export PYTHONPATH=optimized:benchmarks/ss-lunar-inverse
    base=benchmarks/ss-lunar-turns
    python -S "$base/ss_turns.py" > "$base/ss.json"
    python -S "$base/limits.py" > "$base/limits.json"
    python -S "$base/compare_turns.py" > "$base/comparison.json"
    python -S -m unittest discover -s tests -p 'test_ss_lunar_turns.py'
    python "$base/verify_swiss.py" > "$base/replay.json"
