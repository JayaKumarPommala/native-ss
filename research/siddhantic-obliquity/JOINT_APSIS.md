# Can a change in mandocca direction and length explain both lunar rotations?

**The combined shift falls short.** Preserving the SS epicycle interval gives 0.15044° of longitude variation at evection in the Moon-based trial. Carrying the full displaced vector gives 0.30117°, but violates the interval at 139,200 of 147,456 phase pairs. Swiss gives 1.27401°. At lunar distance maxima the full trial also gets the sign of the distance change wrong in every window.

[Input manifest](../../benchmarks/ss-mandocca/freeze.json) · [SS calculations](../../benchmarks/ss-joint-apsis/native.json) · [Distance maxima](../../benchmarks/ss-joint-apsis/peaks.json) · [External comparison](../../benchmarks/ss-joint-apsis/comparison.json)

## What the sources permit

- [SS I.29–34 and commentary](https://vishvasa.github.io/jyotiSham/observation/history/hindu/sUrya-siddhAntaH/sarva-prastutiH/01/) supplies the mean rates. The primary run retains 488,203 lunar apsidal turns. The separate 488,211 reading follows [Parameśvara, ed. K. S. Shukla, 1957](https://archive.org/details/suryasiddhanta-shukla), Sanskrit p. 9. See the [reading register](../../benchmarks/ss-manda-karna/readings.csv).
- [SS II.1–8, 34–39, 43 and 47 with commentary](https://vishvasa.github.io/jyotiSham/observation/history/hindu/sUrya-siddhAntaH/sarva-prastutiH/02/) gives a variable lunar manda circumference between 31°40′ and 32°, two components from that size and one lunar manda correction. It ties size to the anomaly. The interval alone is a weaker condition.
- [SS IV.1–5](https://vishvasa.github.io/jyotiSham/observation/history/hindu/sUrya-siddhAntaH/sarva-prastutiH/04/), [Parameśvara on IV.2](MANDA_KARNA.md) and Raṅganātha on II.39 motivate the distance diagnostic. Shukla pp. 30–32 and 58–60 cover the relevant commentary readings. The signed triangle below is the repository reconstruction. The apparent diameter relation by itself does not determine an extra displacement.
- [SS XII.81–89 and commentary](https://vishvasa.github.io/jyotiSham/observation/history/hindu/sUrya-siddhAntaH/sarva-prastutiH/12/) gives the lunar and solar circuits used for the mean distance ratio. The trial assumes coplanar motion and a mean Sun.

I found no independent rule in these passages for a solar perturbation of both the length and direction of mandocca. Here radial displacement means a change in the magnitude of the vector that drives the manda triangle. It is distinct from the resulting geocentric distance of the Moon. The received rule has no extra solar term. All displaced cases are research hypotheses. No historical amplitude has been assigned.

## Independent construction before comparison

Let L, S and A be mean Moon, mean Sun and mean lunar apogee. All angular arguments below are in radians. Keep the original evection clock even when the triangle changes.

    M = L − A − π       x = S − A       D = L − S
    E = 2D − M = M − 2x  (mod 2π)

Use the [reflected-vector construction](LUNAR_REFLECTION.md). Reflection of the direction A in the solar axis has direction 2S − A. Its rate is 2Ṡ − Ȧ. Taking the same transverse speed for that rotating component gives the following trial ratio of lengths. The equal-speed assumption is experimental.

    h = Ȧ / (2Ṡ − Ȧ) = 0.059889003615
    W = 1 − σ h exp(2iξ)
    f = arg W        t = |W| = √(1 + h² − 2σh cos 2ξ)

For the Earth-based trial ξ = x. Take σ = +1 along the solar line. The perpendicular control uses σ = −1. For an angle-only control set t = 1. For a length-only control set f = 0. For received SS set both controls. Compute the two components anew after every displacement using the signed, linearly interpolated jyā J and its tabular inverse.

    α = π − M + f        R = 3438
    j = J(α)/R           k = J(α + π/2)/R
    ρ₀ = 32/360 − |j|/1080       ρ = t ρ₀
    b = ρ j              c = ρ k
    K/R = √((1+c)² + b²)          δ = J⁻¹(R b)
    Z = log(K/R) + i δ

The Moon-based cases replace the Earth–Sun direction by the Moon–Sun direction. Subtract the modeled lunar vector from the solar vector in the solar frame and recompute the entire triangle. Start at ξ = x and stop below 10⁻¹³ radians of change. Every grid converged within five evaluations. One trial retains the SS size rule with t = 1. The other retains the full length without clipping.

    η = 324000 / 4331500
    ξ = x + arg(1 − η exp(Z + iD))

Compute the two complex rotations separately by averaging over independent M and x. Neither coefficient is inferred from the other. Their magnitudes combine log distance and radians. Only the final longitude column is in degrees.

    C₊ = mean(Z exp(−iE))        C₋ = mean(Z exp(+iE))
    longitude = |C₊ − conjugate(C₋)| × 180/π
    log-distance amplitude = |C₊ + conjugate(C₋)|

| Calculation | abs C₊ | abs C₋ | Longitude | Outside SS size |
| --- | ---: | ---: | ---: | ---: |
| Received SS at E | 0 | 0 | 0° | 0 |
| Earth axis, angle only | 0.000004934 | 0.002645567 | 0.151297° | 0 |
| Earth axis, length only | 0.000001264 | 0.002647032 | 0.151591° | 139,160 |
| Earth axis, both | 0.000006195 | 0.005292541 | 0.302885° | 139,168 |
| Moon axis, SS size rule | 0.000004964 | 0.002630705 | 0.150444° | 0 |
| Moon axis, both | 0.000006282 | 0.005262776 | 0.301175° | 139,200 |
| Swiss, 52 decade means | 0.006209808 | 0.016025853 | 1.274010° | — |

The primary grid uses 384 × 384 phases and the Raṅganātha recurrence. The 96 and 192 grids also check GRETIL number words and both apsidal counts separately. The perpendicular control reverses the signs of the dominant real components and leaves the magnitude shortfall essentially intact. The full Moon-axis trial spans 29.7704° to 33.9164°. Its negative rotation differs in phase by 173.6° to 177.9° from Swiss on the same dates. Even the magnitude ratio of 32.84% overstates agreement.

## How far can an allowed size change go?

These limits apply to the stated triangle and uniform independent phases. They compare intrinsic harmonic sizes with the range of Swiss estimates. They do not bound leakage in finite date windows or exclude a different distance rule.

Let H and B be the upper and lower ρ values. Let s be the largest absolute slope of normalized jyā per radian and u the largest inverse slope reached at |b| ≤ H. Since K/R ≥ 1 − H, the change in log distance per unit ρ is bounded by √2/(1 − H). The change in δ is bounded by u. The component derivatives with angle at fixed size are bounded by Hs. These bounds hold across the piecewise linear joins.

    P = hypot(√2/(1 − H), u)
    ε = P (H − B)/2 = 0.00085597
    Q = H s P = 0.16433327

1. For any direction shift f(x), compare with the [angle-only proof](MANDOCCA.md). Replacing its prescribed size by any size in the interval, even one depending on both phases, changes Z by at most 2ε. Consequently abs C₊ ≤ 0.000293273 + 2ε ≈ 0.00200520. The smallest Swiss decade gives 0.00620819.
2. For a shift f(M,x), compare with the fixed midpoint size and zero shift. This reference is independent of x and has zero projections at ±E. The pointwise change is at most ε + Q |f|. Orthogonality of exp(±iE) and the triangle inequality for RMS give the pair bound below.

    √(|C₊|² + |C₋|²) ≤ ε + Q RMS(f)

The reflected vector has peak shift asin(h) = 3.4334°. Even allowing that peak everywhere gives a pair norm of at most 0.010704 inside the SS interval. The smallest Swiss decade gives 0.017183. Reaching that target would require at least 5.692° RMS in this family. This is a necessary condition derived after comparison. It provides no new SS constant and is never supplied to the model.

## Check at actual distance maxima

Search a full anomalistic cycle in 48 steps, refine the strongest bracket and check both neighboring distances. Independently locate Swiss maxima from daily brackets. Fit an intercept, cosine and sine at 2x for each series using its own maximum times. Angular offsets are lunar longitude relative to the corresponding mean apogee. Log distance is independent of distance units after removing the intercept.

| UT years | Maxima per series | Trial angle sine | Swiss angle sine | Trial log-distance cosine | Swiss log-distance cosine |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1500–1519 | 265 | −3.4085° | −4.5186° | −0.004851 | +0.002812 |
| 1800–1819 | 265 | −3.4095° | −4.4726° | −0.004848 | +0.002784 |
| 2011–2030 | 265 | −3.4077° | −4.4257° | −0.004854 | +0.002753 |

For the full Moon-axis trial, alignment of Sun and apsidal line lowers the dominant distance term. Swiss raises it. The size-preserving case gives essentially constant distance at the peaks. The trial's displaced direction and computed maximum differ by less than 0.000001° in the full Moon-axis run. These are modeled extrema, not independent observations.

## Reproduction

From the repository root, run the native stages with the standard library. Preserve the outputs before running the comparator. The two native scripts and the comparator each verify 32 frozen inputs at entry and exit.

    export PYTHONPATH=optimized:benchmarks/ss-mandocca:benchmarks/ss-lunar-inverse:benchmarks/ss-lunar-turns
    base=benchmarks/ss-joint-apsis
    python -S "$base/joint_apsis.py" > "$base/native.json" 2> "$base/native.jsonl"
    python -S "$base/apsis_events.py" > "$base/peaks.json" 2> "$base/peaks.jsonl"
    sha256sum "$base/native.json" "$base/peaks.json" > /tmp/ss-joint.sha
    python "$base/joint_score.py" > "$base/comparison.json" 2> "$base/comparison.jsonl"
    sha256sum -c /tmp/ss-joint.sha
    PYTHONPATH=optimized python -S -m unittest discover -s tests -p 'test_ss_joint_apsis.py'

Swiss Ephemeris 2.10.03 via pyswisseph, Moshier, geocentric geometric positions, mean ecliptic of date, UT. The daily replay covers 189,926 samples across 1500–2009 and 2021–2030. The paired calculation uses 14,841 shared dates in the three windows above and a separate search for 795 Swiss maxima. These samples overlap. See [daily projection](../../benchmarks/ss-lunar-turns/verify_swiss.py), [paired projection](../../benchmarks/ss-mandocca/score.py), [native log](../../benchmarks/ss-joint-apsis/native.jsonl), [maximum log](../../benchmarks/ss-joint-apsis/peaks.jsonl) and [comparison log](../../benchmarks/ss-joint-apsis/comparison.jsonl). Warnings identify size violations, amplitude limits and reversed distance signs. Failures stop the run.
