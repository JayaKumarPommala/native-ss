# SS-OBLIQUITY-HISTORY-01 — independent shadow reconstruction and full native epoch audit

## Finding

The received SS gives a **fixed** maximum declination, independently confirmed by a geometrical passage distinct from the jyā table. The text and reviewed commentaries teach how to measure declination and the direction of the solstitial shift, but the inspected passages do not supply an independently authenticated dated series of solstice shadows. This is not evidence that such observations never existed. No physical secular law or date of composition can be inferred from the fixed parameter alone.

Only the SS tradition, the supplied Burgess explanatory edition, and existing SS source registers are used. No external ephemerides, historical tilt tables, other siddhāntas, fitted corrections or assumed observed values enter the calculation.

## 1. Original measurement rules

- **III.1–8**: level platform, standardized twelve-aṅgula staff, meridian construction, shadow and hypotenuse. III.8 gives k² = g² + s². Raṅganātha explains the sides and inverse construction.
- **III.13–14**: the equinoctial shadow determines the site latitude and co-latitude through the two right-triangle ratios, R s/k and R g/k (R = 3438).
- **III.14–16**: the shadow direction is opposite the Sun's signed direction from the zenith; combine the signed zenith distance and declination to obtain latitude. Raṅganātha, Parameśvara and Kamalākara explicitly distinguish the signs.
- **III.17–20**: invert the signed relationship to obtain declination. Only the first step is independent of maximum declination; the subsequent longitude recovery divides by paramāpakrama-jyā and therefore cannot be used as an independent tilt observation.
- **III.11–12**: compare the computed longitude with the shadow-derived position to decide longitudinal displacement. Raṅganātha identifies the turning of the Sun's motion and the equinox east/west line; Kamalākara also discusses observation of the maximum declination. These are procedures, not dated measuring logs.
- **XIV.7–10**: two equinoxes and two solstices, the northern progression beginning at the southern turning point, the southern progression at the northern turning point. Use the ayana-corrected solar reference (III.10); a fixed sidereal rāśi ingress is not independently a measured solstice.

## 2. Independent maximum-declination measurement

Take north latitude and northward shadow as positive. All measurements must use the same units within each triangle; the height need not literally be 12 if the ratio is preserved.

```text
g  = gnomon height
s  = signed noon shadow (+ north, − south)
k  = sqrt(g² + s²)
Jz = 3438 s / k
z  = inverse_jyā(Jz)               [native table]
   = atan2(s, g)                   [continuous geometric check]
δ  = φ − z                         [signed declination]
```

No use of 1397 in this inversion. Solar northward and southward extremes are +ε and −ε respectively. For opposite solstice noon shadows taken at the same site in the same seasonal campaign:

```text
z_N = φ − ε
z_S = φ + ε
ε   = (z_S − z_N) / 2
φ   = (z_N + z_S) / 2
```

The latitude cancels from the first expression. Alternatively φ = z_E at the equinox, so ε = z_E − z_N or ε = z_S − z_E. One solstice alone, with neither an equinox shadow nor independently known latitude, is insufficient. These signed formulae remain valid across the equator and when the Sun crosses the zenith, provided it is above the horizon at each observation. No shadow is possible at/below the horizon.

The workflow also propagates explicit input error intervals through monotone shadow-angle corner bounds and tests consistency among the independent estimates. Interval disagreement is not averaged away. The table gives an approximation (especially poor near the horizon); continuous geometry is distinguished from the table, not a correction to SS constants. Actual observations require level and vertical instrument, documented local apparent noon, center-of-Sun shadow, seasonal-extremum identification, dates and uncertainties (including uncertainty in timing, refraction, shadow edge and site). Caller-reported inputs remain unverified. A single noon recorded on a calendar solstice does not necessarily coincide exactly with the instant of maximum declination; that difference belongs in the observational error budget.

## 3. Three source formulations agreeing on fixed 24°

| Source | Independent arithmetic or geometry | Result |
|---|---|---|
| II.28, II.17–33 | Interpolate 1397 in native jyā table | 24° |
| XII.68 and Raṅganātha | Earth circumference divided by 15; angular arc 360°/15 | 24° |
| XII.60–61, XIII.10–12 and Raṅganātha | Polar threshold 66°; solstitial hoops at 24° on either side of equator | 90° − 66° = 24° |

The continuous interpretation of 1397/3438 remains 23.975181903708638°. These are mutually consistent source constructions (not three independent historical measurements). II.28's declination rule is Jδ = 1397 × J(λ + ayana)/3438. At the corrected longitude 90° or 270°, J(λ + ayana) = ±3438, hence Jδ = ±1397 at **any** epoch. The ayana clock changes the longitude of the turning point, not its amplitude.

## 4. All SS epochs

I.20–21 specifies a kalpa as a day of Brahmā, a night of equal length, and the current kalpa as the first after half his 100-year life. The text does not provide a continuous sky/obliquity observation law through former kalpas or dissolution. Do not extrapolate the current planetary epoch through those nights.

I.15–24, 45–47: the current-kalpa hierarchy is generated in exact native solar years. Of its 1000 mahāyuga-equivalent duration, 994 are actual mahāyugas within 14 manvantaras; 15 intervals of Kṛta length account for the other six equivalents. Included are every inclusive yuga boundary, dawn/main/dusk, every manvantara/sandhi, the creation completion, Kṛta end and Kali origin. Duplicate boundary instants are combined, retaining all labels.

| Anchor | Years from start of current kalpa | Years from completion of creation |
|---|---:|---:|
| Kalpa start | 0 | Not a physical sky epoch |
| Creation completion | 17,064,000 | 0 |
| End of Kṛta, 28th mahāyuga, Vaivasvata | 1,970,784,000 | 1,953,720,000 |
| Current Kali start | 1,972,944,000 | 1,955,880,000 |
| End of current kalpa | 4,320,000,000 | 4,302,936,000 |

- **11,945 distinct boundaries**, 42 before completion of creation. Those 42 have no sky/tilt result.
- 3,976 inclusive yugas and 15 additional manvantara sandhis.
- Ayana period = 7,200 source solar years (III.9–10); 600,000 mathematical cycles or 2,400,000 quarter phases throughout the kalpa length. Since 17,064,000 = 2,370 × 7,200, there are 597,630 cycles from creation completion to kalpa end. All phases are covered analytically; cycles are not represented as independent observations.
- The generated ledger contains the exact signed Kali and creation year/day axes. At each post-creation boundary the same source tilt and both ayana sign interpretations are reported; observed tilt is null. Additional dates can be supplied on Kali civil-day, native solar-year, or the inherited proleptic Gregorian label axis. Historical labels are not independently authenticated observations. The inherited Kali anchor is Julian −3101-02-18 (JDN 588466), not the same date reinterpreted as proleptic Gregorian (which would introduce a 26-day error). The exact conversion is regression-checked against birth_calendar.

### Historical label checks (model only)

| Epoch label (January 1 unless native) | SS tabular obliquity | Ayana, subtract-first | Independently observed tilt |
|---|---:|---:|---|
| Kali year 0 (native) | 24° | +0.000000° | Not established |
| Kali year 4533 (native) | 24° | +13.995000° | Not established |
| 3102 BCE | 24° | +0.000895° | Not established |
| 1000 BCE | 24° | -22.472328° | Not established |
| 1 CE | 24° | -7.472975° | Not established |
| 499 CE | 24° | -0.003298° | Not established |
| 1000 CE | 24° | +7.511347° | Not established |
| 1500 CE | 24° | +15.011003° | Not established |
| 1700 CE | 24° | +18.010890° | Not established |
| 1860 CE | 24° | +20.410750° | Not established |
| 1900 CE | 24° | +21.010736° | Not established |
| 2026 CE | 24° | +22.900670° | Not established |
| 2030 CE | 24° | +22.960669° | Not established |

## 5. Dated evidence — admissibility

The companion evidence register reviews 15 source loci or source bundles. Zero meet the independent measurement gate. In particular:

- Parameśvara's III.11 number words correspond to Kali 4533 and give a calculated positive 14° ayana. No measured shadow or declination is recorded there. Existing AYANA_COMPARISON_13.csv shows the unadjusted matching sign yielding 13.995° (−18 arcseconds); that is a source arithmetic comparison, not obliquity.
- Kamalākara III.10–11 discusses Śālivāhana 421 and a Vikrama-era numeral (556/566 readings in prior extracts). It concerns the sign of ayana, not a measured tilt. The dates are retained as an era argument, not promoted to solstice observations.
- Burgess's III.8–20 (supplied PDF pages 161–176) explains the geometry and a 1 January 1860 ayana calculation. His modern comparisons are not admitted.
- Prior Kapileśvara, Nepal catalogue and Whish reviews remain partial. Missing or unread manuscript folios cannot be taken as negative evidence of the presence of a measurement. The prior source-register records are preserved.

An admitted historical observation needs an independently readable manuscript/print locator, date/era and conversion basis, site (or same-site pair), instrument height and signed shadow or directly measured solar-center meridian altitude, identification of the seasonal turning point, measurement resolution and a statement distinguishing the measurement from a computed value inferred from II.28. A fit of physical tilt versus date requires at least two independent epochs to estimate a finite change; two alone do not identify a general secular law. No authenticated observation currently available in the inspected scope meets this gate.

## 6. API and tests

```sh
python optimized/solver_v4.py --input examples/ss_obliquity_history.json --output /tmp/ss_tilt.json --log-level INFO
PYTHONPATH=optimized python -m unittest discover -s tests -p 'test_ss_obliquity_history.py'
```

The standalone mode accepts explicit epoch axes and optionally all epoch rows, signed north/south shadows, equinox/latitude and errors. The two synthetic campaigns intentionally use different tilt values only to test independent recovery and the finite-difference output. They do not imply physical historical tilt. Source-table inversion and continuous geometry can disagree; neither changes the original birth workflow or fixed constant. Logger events identify conflicts, scope and open evidence gates. Seven test methods cover 42 independent paired-shadow fixtures over two witnesses and seven signed latitudes, equinox/known-latitude recovery, conflict gates, calendar conversion, full epoch accounting and finite differences. In the paired synthetic fixtures the max native-table error was 0.466565° (GRETIL; 60° site with near-horizon Sun), or 0.024889° for |latitude| ≤ 24°; continuous geometry recovered the synthetic input to floating-point precision. These are numerical fixture errors, not estimates of historical observation accuracy.

## Source references

- [SS I and commentaries, §§15–24,45–47](https://vishvasa.github.io/jyotiSham/observation/history/hindu/sUrya-siddhAntaH/sarva-prastutiH/01/)
- [SS II and commentaries, §§17–33](https://vishvasa.github.io/jyotiSham/observation/history/hindu/sUrya-siddhAntaH/sarva-prastutiH/02/)
- [SS III and Raṅganātha, Parameśvara, Kamalākara, §§1–20](https://vishvasa.github.io/jyotiSham/observation/history/hindu/sUrya-siddhAntaH/sarva-prastutiH/03/)
- [SS XII, §§60–69, Raṅganātha](https://vishvasa.github.io/jyotiSham/observation/history/hindu/sUrya-siddhAntaH/sarva-prastutiH/12/)
- [SS XIII, §§5–12,20–24, Raṅganātha and Parameśvara](https://vishvasa.github.io/jyotiSham/observation/history/hindu/sUrya-siddhAntaH/sarva-prastutiH/13/)
- [SS XIV, §§7–10](https://vishvasa.github.io/jyotiSham/observation/history/hindu/sUrya-siddhAntaH/sarva-prastutiH/14/)
- [Burgess, 1860; 1935 reprint, III.8–20](https://classicalastrologer.com/wp-content/uploads/2018/04/surya_siddhanta_english.pdf#page=161); supplied copy SHA-256 in REFERENCES_15.csv. No assertion that the alternate public scan matches that hash.
- [Parameśvara, Vivaraṇa, K. S. Shukla edition](https://archive.org/details/suryasiddhanta-shukla); [Kamalākara, Sauravāsanā print](https://wilbourhall.org/pdfs/SuryaSiddhanta.pdf); exact prior review locators in OBLIQUITY_EVIDENCE_V1.csv, DATE_REVIEW_13.tsv and REFERENCES_15.csv.

**Audit status:** computational and internal textual reconstruction complete within scope; independent historical observations and a time-varying physical obliquity law remain unresolved. Baseline and original constants unchanged.
