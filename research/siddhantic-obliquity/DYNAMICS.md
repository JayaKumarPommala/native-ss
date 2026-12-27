# Earth, Sun and Moon · What the Siddhāntic numbers determine

The native rules determine a maximum solar declination of **24° throughout the modeled span**. They give mean circles, directions and time-dependent declinations. The reviewed passages leave terrestrial pull strength and the external torque on Earth undetermined. This calculation uses no external ephemeris, fitted rate, mass estimate or modern gravity constant.

## 1. From orbital travel to a test of gravitational magnitude

[SS I.29–33 and I.59](https://vishvasa.github.io/jyotiSham/observation/history/hindu/sUrya-siddhAntaH/sarva-prastutiH/01/) and [XII.81–85 with Raṅganātha](https://vishvasa.github.io/jyotiSham/observation/history/hindu/sUrya-siddhAntaH/sarva-prastutiH/12/) supply the revolution counts, day count and circumference construction. Write N for revolutions in D civil days and Nₘ for the Moon's count. Keep the unrounded circle from XII.82. XII.84 gives height above the surface after subtracting Earth's radius. For a geocentric construction we retain the full centre distance.

    C = 324000 Nₘ / N
    r = C / (2 √10) = (C / 20) √10
    n = 360 N / D degrees per civil day

The following test is our geometric deduction. It is absent as a gravity prescription in the verses. Take equal time steps h on either side of a point on the mean circle. The transverse components cancel. The inward second difference divided by h² is twice the sagitta divided by h². With angle x = n h, radius R = 3438, jyā J and u = J(x)/R, three equivalent exact circle constructions can be evaluated using the native table.

    Complement    2r [1 − J(90° − x)/R] / h²
    Half-chord    4r [J(x/2)/R]² / h²
    Triangle      2r (u/h)² / [1 + √(1 − u²)]

The triangle follows by completing the perpendicular side as in [SS III.8](https://vishvasa.github.io/jyotiSham/observation/history/hindu/sUrya-siddhAntaH/sarva-prastutiH/03/). The half-chord follows by similar right triangles. The table and interpolation are from [SS II.15–33](https://vishvasa.github.io/jyotiSham/observation/history/hindu/sUrya-siddhAntaH/sarva-prastutiH/02/). Direct interpolation of the complementary sine and completing a right triangle from one sine entail different rounding assumptions.

Near zero both witnesses have J(x) = 60x and J(90° − x) = 3438 − 7x/3.75 for x in degrees up to 3.75°. The complement estimate grows as 1/h. Thus merely taking smaller steps cannot recover a unique curvature from the interpolated table. For the half-chord and triangle reconstructions the common limit is

    B = r (60 n / 3438)²
    B_Moon / B_Sun = N_Moon / N_Sun = 2406389 / 180000

Both reconstructions share the same first segment. Their agreement is algebraic. The derived values are **202.629573** and **2708.919858** yojanas per civil day squared respectively for the solar and lunar mean circles. The ratio is a consequence of equal daily arc travel and the chosen circle geometry. No statement about the ratio of gravitational forces follows. The values are sensitive to the geometric convention and cannot be used as surface gravity.

[Bhāskara II, Bhuvanakośa 6](https://indike.org/pramana/in.astro.siddhanta.early.siddhantasiromani*caturvedi1981.26.6) gives an inward direction for heavy objects. [Śaṅkara Vāriyar, Yukti-dīpikā, excerpt on pp. 39–40](https://www.ms.uky.edu/~sohum/ma330/files/chennai_talks/Tantrasangraha%20%20-%20Ramasubramanian_Sriram%20%282011%29.pdf#page=87) describes binding toward the centre from every side. Multiplying any proposed inward pull by an arbitrary positive factor preserves both descriptions. The orbital counts remain unchanged since their rules do not take that factor as input. [SS XIII.17–23 and commentary](https://vishvasa.github.io/jyotiSham/observation/history/hindu/sUrya-siddhAntaH/sarva-prastutiH/13/) describe instruments, including a sinking water vessel. Its calibrated interval supplies no equation linking filling time to a force on a known test body. No timed free-fall relation or independent mass scale for the luminaries was identified in these passages.

## 2. Solar and lunar moments

Our conditional construction combines the XII.84 mean radius r with the SS II.28, 56–58 declination δ at each requested day. For a hypothetical pull along a line from each terrestrial pole to that body, the perpendicular distances from Earth's centre to those lines follow from the two expressions for triangle area. Use a = 800 yojanas, s = J(δ)/3438. Use one signed projection and its geometric complement to close the triangle.

    L_N = a r √(1 − s²) / √(r² + a² − 2ar s)
    L_S = a r √(1 − s²) / √(r² + a² + 2ar s)
    Signed moment of the two sample points = L_N F_N − L_S F_S

The sign convention counts the north sample positively. These two points illustrate the geometry and do not represent all terrestrial material. Solar and lunar axes also need not coincide. Neither the two unknown pulls nor the distribution of the remaining pulls can be recovered from these lengths. The direction of terrestrial attraction alone does not establish a reciprocal solar or lunar law.

A separate symmetry check works for any radial dependence. In a plane through the Earth-to-body line, place the body at (r,0) and matched terrestrial elements at (x,±y). Their distances to the body are equal. Cross products with the unnormalized rays give ∓yr. For equal magnitudes along the two rays, division by the common length and multiplication by the common strength cancel exactly. Pairing every element this way gives zero net moment under full reflection symmetry for each body and hence for both together. Unequal weights can break the cancellation. [SS XII.32, 53](https://vishvasa.github.io/jyotiSham/observation/history/hindu/sUrya-siddhAntaH/sarva-prastutiH/12/) and the Yukti-dīpikā motivate considering a globe. The equal external pulls and material symmetry are explicit hypotheses. A spherical outline by itself cannot establish them. The physical output therefore remains null, separate from the conditional zero.

## 3. What varies with the epoch

Raṅganātha on [II.28](https://vishvasa.github.io/jyotiSham/observation/history/hindu/sUrya-siddhAntaH/sarva-prastutiH/02/) interprets 1397 as the jyā of 24°. Parameśvara uses longitude corrected by ayana. Kamalākara explains the proportional rule at maximum jyā. [III.9–12](https://vishvasa.github.io/jyotiSham/observation/history/hindu/sUrya-siddhAntaH/sarva-prastutiH/03/) moves the angular origin. For any allowed day t and either sign, let a(t) denote this correction. A denotes the native inverse jyā.

    δ(λ,t) = A[1397 J(λ + a(t)) / 3438]
    λ_N(t) = 90° − a(t) modulo 360°
    λ_S(t) = 270° − a(t) modulo 360°
    ε_SS(t) = [δ(λ_N,t) − δ(λ_S,t)] / 2 = A(1397)
            = 22.5° + 3.75° (1397 − 1315)/(1520 − 1315) = 24°

Algebraically independent of the table, [XII.59–61 and 68](https://vishvasa.github.io/jyotiSham/observation/history/hindu/sUrya-siddhAntaH/sarva-prastutiH/12/) give 360°/15 = 24° and polar boundary 90° − 24° = 66°. Raṅganātha actually explains the fifteenth using 24°, so the agreement cannot count as two observations. The longitude envelope does not require the Sun to reach a solstice on the queried day. Actual sampled solar and lunar declinations are returned separately.

The resulting **zero change per SS century** belongs to the native parameter. A real variable tilt would require an evolution rule for the pole relative to the ecliptic or independent, dated measurements establishing its change. A central pull, the ayana clock and lunar node phase leave that response unspecified. The code keeps physical tilt separate from the constant envelope. No historical table values or synthetic campaign slopes enter this calculation.

## Reproduction and scope

[Input](../../examples/ss_dynamics.json) · [Executed result](DYNAMICS.json) · [Implementation](../../optimized/ss_accuracy/dynamics.py) · [Tests](../../tests/test_ss_dynamics.py)

    PYTHONPATH=optimized python -m ss_accuracy.dynamics examples/ss_dynamics.json
    PYTHONPATH=optimized python -m unittest discover -s tests -p 'test_ss_dynamics.py'

The first four samples are Kali days 0, 90, 180 and 270. The other four mark 1800, 3600, 5400 and 7200 SS years. Input days and steps use integers or quoted fractions or decimals. The step measures mean-circle geometry and is independent of the epoch samples. Each reported boundary audit checks both ayana signs for one witness. The tests run both witnesses over 11,903 eligible boundaries each and exclude 42 before completion of creation. These are repeated arithmetic checks of the same parameter. Algebraic lengths retain the exact rational factor of √10 where possible. Square roots in the lever and triangle displays use 50-decimal-digit working precision before conversion to a display number.
