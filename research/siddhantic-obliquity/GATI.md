# Eight motions, orbital inclination and the lunar limit

How much of an apparent change can the Siddhāntic geometry already explain? This experiment separates a rate along the zodiac, a displacement across it and the tilt of the equator. It uses the two existing SS sine witnesses and no modern astronomical constants, fitted parameters or bījas. The comparison texts never override native SS inputs.

## 1. How to distinguish all eight motions

[SS II.12–14, with Kamalākara, Parameśvara and Raṅganātha](https://vishvasa.github.io/jyotiSham/observation/history/hindu/sUrya-siddhAntaH/sarva-prastutiH/02/) gives more than a direction. In Kamalākara’s Sauravāsanā on II.13 the comparison is with the mean rate. Use signed daily motion v, positive mean m₀ and speed |v|.

| State | Speed growing | Speed shrinking |
| --- | --- | --- |
| v < 0 | Ativakrā | Vakrā |
| 0 < v < m₀ | Mandā | Mandatarā |
| v > m₀ | Śīghratarā | Śīghrā |

Vikalā marks zero speed at the direct or retrograde transition. Samā is equality with mean motion. The output adopts śīghratarā from II.12 for the atiśīghrā of the gloss. Parameśvara’s anuvakrā involves returning forward over a previously covered arc. His reading requires path history. Raṅganātha also discusses the alternative terminology. This implementation selects Kamalākara explicitly and preserves the existing general classifier.

The sampling convention is ours. Evaluate traditional bhukti from II.47–51 at t−h, t−h/2, t, t+h/2, t+h. Require a strictly monotone magnitude and consistent direction on each triplet for a trend label. Confirm a zero by opposite flanking directions. Require agreement at both spacings. The sample uses h = one native civil day. No tolerance converts a small value into zero. A null class records unresolved sampling, with both decisions retained. The II.53–54 commutation interval is a separate field.

Six days × five planets give 30 samples. Of these, 26 have a stable label. Mercury, Venus and Jupiter at day 0 and Mars at day 720 remain open. The sample encounters six classes. Exact fixtures separately test the two equality cases. On day 180 Mercury is retrograde and slowing at −44.6428′/day, while Jupiter is retrograde and speeding up at −6.5626′/day. Comparing their absolute speeds alone would miss the distinction.

### Does the rate change measure gravitational pull?

Let u be the constant śīghrocca rate, m the manda-corrected rate, H the final śīghra-karṇa and q = R*/H with the declared II.50–51 radius. Subscripts 1 and 2 denote the two endpoints. Subtract the two native rate laws, changing m first and then q.

    v = u − (u − m) q
    v₂ − v₁ = (m₂ − m₁) q₁ − (u − m₂)(q₂ − q₁)

For Mercury around day 180 the two terms are −0.001940 and +7.485075 arcminutes/day. Their sum gives the change of +7.483134 arcminutes/day before rounding. This finite difference is a change in angular rate over two days. The split depends on the order of substitution. The residual vanishes for all 30 samples by identity, so it cannot serve as an independent observation of gravity. The existing 60-digit square-root approximation in H precedes the rational identity check.

[Bhāskara II, Siddhāntaśiromaṇi, Bhuvanakośa 6](https://indike.org/pramana/in.astro.siddhanta.early.siddhantasiromani*caturvedi1981.26.6) describes inward attraction. [His Vāsanābhāṣya 4.4–6 in the digital numbering](https://indike.org/pramana/in.astro.siddhanta.early.siddhantasiromani!vasana.4.6) distinguishes circles devised to compute nodes and apsides from the planet’s own path. A node is a crossing. Treating its slow revolution as the orbit of a massive object would introduce a spurious source of torque.

[Nīlakaṇṭha’s Āryabhaṭīyabhāṣya, translated excerpt on pp. 513–514](https://www.ms.uky.edu/~sohum/ma330/files/chennai_talks/Tantrasangraha%20%20-%20Ramasubramanian_Sriram%20%282011%29.pdf#page=560) distinguishes Mercury’s own circuit from its annual passage through the zodiac and describes the śīghrocca carrying the manda circles. [Śaṅkara Vāriyar’s Yukti-dīpikā, pp. 39–40](https://www.ms.uky.edu/~sohum/ma330/files/chennai_talks/Tantrasangraha%20%20-%20Ramasubramanian_Sriram%20%282011%29.pdf#page=87) discusses binding toward the terrestrial centre. These are different claims. Multiplying an assumed inward pull by any positive factor leaves the directions and every input of the above rate equation unchanged. These passages supply no calibration of that factor.

## 2. Which angle belongs to which circle?

[SS I.33, 41–44, 53–58, 68–70 and commentaries](https://vishvasa.github.io/jyotiSham/observation/history/hindu/sUrya-siddhAntaH/sarva-prastutiH/01/) give a lunar coefficient of 21600′/80 = 270′. One ninth times 3, 4, 2, 4, 4 gives the five planetary coefficients. [Āryabhaṭīya, Gītikāpāda 8](https://indike.org/pramana/in.astro.siddhanta.early.aryabhatiya*dasagitisutra-aryabhata-i.1.8) independently lists the same numbers and a separate solar limit of 24°. Agreement between texts does not establish independent observations.

| Body | SS and Āryabhaṭa coefficient | SS retrograde node turns | Tantrasaṅgraha node | Siddhāntadarpaṇa epicycle |
| --- | --- | --- | --- | --- |
| Moon | 270′ | 232238 per mahāyuga | Outside five-planet rule | 270′ |
| Mars | 90′ | 214 per kalpa | 40° | 90′ |
| Mercury | 120′ | 488 per kalpa | 20° | 315′ |
| Jupiter | 60′ | 174 per kalpa | 80° | 60′ |
| Venus | 120′ | 903 per kalpa | 60° | 165′ |
| Saturn | 120′ | 662 per kalpa | 100° | 120′ |

The SS mean node period is the source span divided by the absolute count. The lunar period is 4320000/232238 = 18.601607 SS years. The code verifies return to the same native node longitude for all six. An ayana-corrected node need not return at that instant. The Tantrasaṅgraha reference angles in the next column are kept out of the SS phase calculation.

[SS II.56–58 and Parameśvara](https://vishvasa.github.io/jyotiSham/observation/history/hindu/sUrya-siddhAntaH/sarva-prastutiH/02/) use β = B J(argument)/H. For the Moon use H = R and argument λ − Ω. For the others eliminate the corrected node algebraically. Write M for signed third manda correction, S for final śīghra correction, L for mean longitude, C for śīghrocca and Ω for the mean node.

    Mars, Jupiter, Saturn   (L + M + S) − (Ω + S) = L + M − Ω
    Mercury, Venus          C − (Ω − M) = C + M − Ω

The code checks the resulting argument and βH = B J(argument) at each sample. H changes, so B can be smaller than the observed model latitude magnitude. Saturn on day 180 reaches −132.145′ with B = 120′.

### Why Mercury and Venus can have different inclinations

[Nīlakaṇṭha, Tantrasaṅgraha VII.4b–6, pp. 391–394](https://www.ms.uky.edu/~sohum/ma330/files/chennai_talks/Tantrasangraha%20%20-%20Ramasubramanian_Sriram%20%282011%29.pdf#page=438) uses the manda-corrected argument for all five planets in its own scheme. The verse gives 9 × 10′ for Mars, confirmed by the table, despite a conflicting 19 in the digitized explanatory prose. [Siddhāntadarpaṇa 6–10, especially 8b–9a, in Indian Astronomy, A Source-Book, §13.6, pp. 124–125](https://www.wisdomlib.org/hinduism/book/indian-astronomy-a-source-book/d/doc1621553.html) gives 18, 6, 21, 4, 11, 8 quarter-degrees for the epicycles of the higher apses. The latter evidence is a digitized transcription and translation, pending manuscript collation.

Our test uses similar triangles and the texts’ proportional arc convention. For the same transverse displacement, an arc i on radius r occupies an arc B on reference radius R with B R ≈ i r. The exterior construction has matching reference scales. For Mercury and Venus set r/R = k/80. [Tantrasaṅgraha II, Mercury](https://www.ms.uky.edu/~sohum/ma330/files/chennai_talks/Tantrasangraha%20%20-%20Ramasubramanian_Sriram%20%282011%29.pdf#page=172) and [Venus](https://www.ms.uky.edu/~sohum/ma330/files/chennai_talks/Tantrasangraha%20%20-%20Ramasubramanian_Sriram%20%282011%29.pdf#page=175) give the multipliers 31 and 59 diminished by twice a normalized sine. The endpoints agree with the paired Siddhāntadarpaṇa counts. Hold the additional manda distance multiplier at unity for this scale-only comparison.

    i ≈ 80 B / k      B ≈ i k / 80

| Body | k range | Implied i for B = 120′ | Projected B from the separate epicycle angle | k needed for 120′ |
| --- | --- | --- | --- | --- |
| Mercury | 29–31 | 309.677′–331.034′ | 114.1875′–122.0625′ | 640/21 |
| Venus | 57–59 | 162.712′–168.421′ | 117.5625′–121.6875′ | 640/11 |

Both intervals contain 120′. Neither endpoint reproduces it exactly. The required k values are inverse diagnostics only. No value is selected or fed back into the engine. For Venus the upper endpoint 59 gives 2°42′43″ rounded to the nearest second. The explanatory prose on p. 393 rounds to 2°43′ while table 7.1 gives 2°46′. Neither rounded value enters the computation. The projection tests compatibility under an approximation, leaving the author’s choice of representative scale unresolved.

## 3. A varying lunar limit with fixed solar obliquity

Use [SS II.15–33, 56–58](https://vishvasa.github.io/jyotiSham/observation/history/hindu/sUrya-siddhAntaH/sarva-prastutiH/02/) with [III.9–12](https://vishvasa.github.io/jyotiSham/observation/history/hindu/sUrya-siddhAntaH/sarva-prastutiH/03/). Let x = λ + ayana and N = Ω + ayana so the latitude argument stays unchanged. A is the tabular inverse jyā, J the signed jyā and R = 3438.

    δ(x,N) = A[1397 J(x)/R] + 4.5° J(x − N)/R
    [δ(90°,N) + δ(90°,N + 180°)] / 2 = A(1397) = 24°

The second identity follows by reversing the sign of the lunar term. Pair at a common longitude. Averaging two independently maximized declinations generally fails. At N = 90° the true maximum of this tabular function is 190980/7831° ≈ 24.387690° at x = 101.25°, whereas δ(90°,90°) = 24°. Opposite nodes have equal peaks in this example.

At fixed N the interpolated function is linear between successive breakpoints. Include every 3.75° knot of J(x), the same knots shifted by N, and the four quadrant images of A(R Jᵢ /1397) for each inverse-table breakpoint Jᵢ ≤ 1397. Evaluating this finite union finds a global maximum, including flat segments. The minimum is its negative by antipodal symmetry. The engine separately verifies the actual epoch declination at the calculated lunar position. The sweep describes possible longitudes at a frozen node, with no claim that a dated Moon reaches each peak.

## 4. What the pole geometry can determine

Use the [two hypothetical polar samples](DYNAMICS.md) with Earth radius a, source mean geocentric distance r, s = J(δ)/R and north/south lever arms L. For positive pull strengths F, zero net moment requires L_N F_N = L_S F_S. Using the two radii to the body gives

    (F_N/F_S)² at balance = (r² + a² − 2ar s)/(r² + a² + 2ar s)

Above that ratio the north term dominates, below it the south term dominates. Both possibilities preserve the same node, inclination and apparent position. Even the sign of the two-sample moment is undetermined without the actual relative strengths. Scaling both strengths then leaves their ratio unchanged while scaling any nonzero moment. A whole Earth calculation would also require the distribution of material and the directions of both moments.

Consequently three results remain null. Terrestrial force magnitude needs a calibrated strength or timed fall rule. Solar and lunar torque needs external pulls and their distribution. Physical tilt over time needs a rule evolving the equatorial pole relative to the ecliptic or independent dated measurements. The changing lunar limit is calculable within SS. Its fixed 24° solar input cannot independently certify historical obliquity.

## Reproduce

[Request](../../examples/ss_gati.json) · [Calculated JSON](GATI.json) · [Implementation](../../optimized/ss_accuracy/gati.py) · [Tests](../../tests/test_ss_gati.py)

    PYTHONPATH=optimized python -m ss_accuracy.gati examples/ss_gati.json
    PYTHONPATH=optimized python -m unittest discover -s tests -p 'test_ss_gati.py'

Use integers or quoted fractions for days. Choose ADD or SUBTRACT for ayana and TRIJYA or COSINE_FINAL_SIGHRA for the motion radius. All comparisons use rational arithmetic after the existing square-root step. Display values and pole ratios use floating point. Controls cover both witnesses, both signs, both radius choices, and 17,280 direct latitude and declination evaluations on a separate quarter-degree grid.
