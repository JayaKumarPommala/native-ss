# SS-NATIVE-EPOCH-AUDIT-01 — source-based epoch and planetary trace

## Scope and evidence

Only the Sūrya Siddhānta, its commentaries and the uncorrected SS arithmetic
in Burgess's explanatory notes are used. Neither modern ephemerides nor
fitted offsets, bīja adjustments, revolution changes, alternate chronology
fits or expanded observational tolerances enter the model. The frozen
baseline and input data are untouched.

This audit answers whether the implemented epoch, phase clocks and
manda/śīghra stages are consistent with the cited SS source rules. It does
not authenticate the entire manuscript tradition, independently certify
observed sky accuracy or guarantee that a particular longitude constraint
set describes an instant in this model.

## 1. Native epoch (Chapter I)

I.22–24, 45–47: six completed manvantaras, seven sandhis, 27 mahāyugas
and the first Kṛta of the current mahāyuga, minus the creation interval
(47,400 divine years × 360), yield:

```text
elapsed solar years at end of Kṛta = 1,953,720,000
elapsed solar years at Kali start  = 1,955,880,000
mahāyuga solar years              = 4,320,000
mahāyuga sidereal rotations       = 1,582,237,828
mahāyuga civil days               = 1,577,917,828
creation-to-end-Kṛta civil days   = 713,613,337,713
creation-to-Kali civil days       = 714,402,296,627
```

I.53–58 and I.67: for signed elapsed civil days t from the Kali origin,
a revolution count R over P civil days gives:

```text
lambda(t) = (360 × R × elapsed_years_at_Kali / period_years
             + 360 × R × t / P) mod 360
P = 1,577,917,828 for mahāyuga revolutions
P = 1,577,917,828,000 for kalpa revolutions
```

The exact origin follows from the creation calculation; it must not be
replaced by an arbitrary all-zero initialization. I.57–58 explicitly
distinguish lunar apsis and node from mean conjunction at the end of Kṛta.
Burgess's I.57–58 notes derive the corresponding Kali conjunction.
The Kṛta-to-Kali interval is half a mahāyuga; hence the mean lunar apsis
shifts from 270° (Capricorn) to 90° (Cancer), while the descending motion
of the ascending lunar node leaves it at 180° (Libra).

### Independent source revolution fixtures (I.29–44)

| Rotor | Revolutions per mahāyuga | Kṛta phase | Kali phase |
|---|---:|---:|---:|
| Sun | 4,320,000 | 0° | 0° |
| Moon | 57,753,336 | 0° | 0° |
| Mars | 2,296,832 | 0° | 0° |
| Mercury mean | 4,320,000 | 0° | 0° |
| Mercury śīghrocca | 17,937,060 | 0° | 0° |
| Jupiter | 364,220 | 0° | 0° |
| Venus mean | 4,320,000 | 0° | 0° |
| Venus śīghrocca | 7,022,376 | 0° | 0° |
| Saturn | 146,568 | 0° | 0° |
| Lunar apsis | 488,203 | 270° | 90° |
| Rāhu (retrograde) | −232,238 | 180° | 180° |

Ketu is the opposite of Rāhu, not an independently fitted clock.

| Kalpa rotor | Signed revolutions | Kṛta phase | Kali phase |
|---|---:|---:|---:|
| Solar apsis | 387 | 7.47° | 77.13° |
| Mars apsis | 204 | 93.24° | 129.96° |
| Mercury apsis | 368 | 154.08° | 220.32° |
| Jupiter apsis | 900 | 9° | 171° |
| Venus apsis | 535 | 343.35° | 79.65° |
| Saturn apsis | 39 | 229.59° | 236.61° |
| Mars node | −214 | 78.66° | 40.14° |
| Mercury node | −488 | 108.72° | 20.88° |
| Jupiter node | −174 | 111.06° | 79.74° |
| Venus node | −903 | 222.57° | 60.03° |
| Saturn node | −662 | 219.78° | 100.62° |

The declared birth calendar reference (75.78°) and the separately
declared R94 nominal reference (75°46′) differ by 3.2 seconds. The audit
logs both coordinates without merging them or shifting the native epoch.

## 2. Real implementation defect fixed

The older optimized `native_model.mean_exact(a,k)` helper used
`int(a)`, silently dropping signed fractional civil days, and assigned
an initial 180° only to Rāhu while omitting the native 90° lunar apsis.
A signed fractional day is not an integer date label (I.67), and the
apsis is not a mean planet.

The fix computes the exact creation-derived origin for every supported
rotor and retains the rational signed civil-day input before reducing
modulo 360. This preserves the public float return type, existing
integer-day results other than the misinitialized lunar apsis, and all
astronomical constants. In particular:

| Input | Before | After |
|---|---:|---:|
| Moon apsis, native day 0 | 0° | 90° |
| Moon, native day +¼ | 0° | ~3.294° |
| Moon, native day −½ | 0° | ~353.412° |

The current vector forward model, rational source replay and sector
rotors already retain the correct phases and fractions. Accordingly the
helper bug is **not established as the cause of the inverse no-match**.
No unsupported astronomical change is promoted.

## 3. Manda and śīghra trace (Chapter II)

I.29–44 supplies rates and initial phase clocks. II.34–42 supplies
manda/śīghra epicycle endpoints, contraction and sine-based geometry.
The audit checks the scalar/vector endpoints independently against the
literal readings, retaining the existing witness-specific jya tables.

II.43–45 and the corresponding Raṅganātha, Parameśvara and Kamalākara
commentaries give the sequence:

1. first **half** śīghra, applied to mean longitude;
2. first **half** manda, applied to that intermediate longitude;
3. recompute **full** manda from the half-corrected state and apply it
   to the *original* mean longitude;
4. compute and apply **full** śīghra to the manda-corrected longitude.

The Sun and Moon use one manda calculation. Mercury and Venus keep
their separate mean and śīghrocca rotors. The audit also compares
intermediate longitudes, not just final positions. II.46's apparent
solar-time operation is distinct from the civil-day time argument and
is not applied again to the mean civil-time coordinate.

## 4. Independent worked arithmetic in the SS tradition

Burgess's I.53 notes list Ujjayinī midnight on 1860-01-01 as 1,811,945
elapsed Kali civil days. Using the original, uncorrected SS column:

| Mean rotor | Calculated minus printed (arcsec) |
|---|---:|
| Sun | +0.089 |
| Mercury śīghrocca | −0.176 |
| Venus śīghrocca | +0.967 |
| Mars | −0.156 |
| Jupiter | +0.194 |
| Saturn | −0.067 |
| Moon | +0.454 |
| Lunar apsis | +1.079 |
| Lunar node | −0.845 |

I.67's printed fractional day 0.42453 and II.39, 43–45's uncorrected
worked positions give the following final comparison. These are printed
SS arithmetic, not independent observed positions.

| Body | GRETIL table error (arcmin) | Raṅganātha table error (arcmin) |
|---|---:|---:|
| Sun | +0.393 | +0.393 |
| Moon | −0.009 | −0.009 |
| Mercury | +0.089 | +0.089 |
| Venus | −0.534 | −0.534 |
| Mars | −0.223 | −0.317 |
| Jupiter | −1.792 | −1.087 |
| Saturn | +0.237 | +0.237 |

The 20 printed stage equations are also logged, without tuning the
algorithm to the rounded or internally inconsistent worked arithmetic.
E.g. the printed Mars first śīghra equation is +31°01′; the GRETIL
model gives +30.85785°. The print lists jya 3416, koṭijyā 225 and
hypotenuse 4274, while the corresponding table interpolation/geometry
gives approximately 3410.637, 243.008 and 4287.409. These differences
must remain observable rather than be absorbed in new constants.
The audit's 2″ (means) and 3′ (true longitude) checks are explicit
worked-example comparison bounds, not observational claim tolerances.

## 5. Validation and inverse-search finding

* All 60 targeted SS workflow tests passed (including four new regressions).
* Each witness passed 593/593 audit assertions with one additional native-day
  diagnostic sample; the standard seven-point audit passes 532/532.
* A separately supplied four-longitude inverse request for the full
  1500–2030 CE range was rerun without tolerance changes (both witnesses,
  both supported ayana signs and both the sector-clock and independent
  interval-screen search). All eight runs completed with zero candidates.
  The supplied observations are not published in this repository.
* Thus the fixed helper does not resolve that inverse incompatibility.
  No demonstrated error in the active epoch or correction chain can
  explain it. The provenance/frame of the supplied angles and independent
  observational accuracy remain unresolved. Absence of a fit is not
  permission to modify the constants or report a fabricated birth date.

## 6. Reproduce

```sh
PYTHONPATH=optimized python -m ss_accuracy.native_epoch_audit \
  --witness GRETIL_NUMBER_WORDS --output /tmp/native_epoch_gretil.json
PYTHONPATH=optimized python -m ss_accuracy.native_epoch_audit \
  --witness RANGANATHA_RECURRENCE --output /tmp/native_epoch_ranganatha.json
PYTHONPATH=optimized python -m ss_accuracy.native_epoch_audit \
  --native-day 1811945.42453 --native-day=-1/2 --output /tmp/native_epoch_trace.json
PYTHONPATH=optimized python -m unittest discover -s tests -p 'test_ss*.py'
```

Each run emits the complete exact phase anchors, count and endpoint
checks, signed-day samples, scalar/vector stage trace, printed stage
residuals and the distinct birth/nominal epoch coordinates. A failed
assertion logs `SOURCE_AUDIT_FAIL` with its check identifier and exits
nonzero. Added native-day samples are diagnostics only. The audit
compares the two computational paths at the same representable instant;
exact rational phase checks also cover non-binary fractions.

## 7. References (SS and its commentaries only)

* Sūryasiddhānta, Sanskrit GRETIL number-word electronic text:
  [Chapter I, 22–24, 29–34, 41–58, 67; Chapter II, 34–46](https://gretil.sub.uni-goettingen.de/gretil/corpustei/transformations/html/sa_sUryasiddhAnta.htm).
* Raṅganātha, *Gūḍhārthaprakāśaka*, Parameśvara's *Sūryasiddhāntavivaraṇa* and
  Kamalākara commentary/explanation transcriptions accompanying SS:
  [Chapter I, especially 57–58](https://vishvasa.github.io/jyotiSham/observation/history/hindu/sUrya-siddhAntaH/sarva-prastutiH/01/);
  [Chapter II, especially 34–46](https://vishvasa.github.io/jyotiSham/observation/history/hindu/sUrya-siddhAntaH/sarva-prastutiH/02/).
* Ebenezer Burgess, *Translation of the Sûrya-Siddhânta, a Text-book
  of Hindu Astronomy*, Journal of the American Oriental Society 6
  (1860), pp. 141–498: explanatory notes at I.53, 57–58, 67;
  II.39, 43–45. Only the uncorrected SS arithmetic column is used.
  [Repository source registry](REFERENCES_15.md).
* Existing epoch and source evidence: [SS-ACCURACY-15](ACCURACY15_REPORT.md)
  and [SS-ACCURACY-20](ACCURACY20_REPORT.md).

No non-SS astronomical authority is used for this audit.
