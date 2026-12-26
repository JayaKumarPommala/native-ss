# SS-GEOMETRY-FRAME-01 — obliquity, kakṣā, śīghrocca, vikṣepa and frames

## Scope

Sūrya Siddhānta (SS) and its explanatory commentary tradition only.
No fitted rates, bīja, external ephemerides, physical obliquity series, new
planetary constants or altered baseline/data. Source approximations, exact
rational identities and separate spherical reconstructions remain identified.
The earlier [native epoch audit](NATIVE_EPOCH_AUDIT_V1.md) is the origin
of the existing phase clocks, not a new calibration.

## 1. Obliquity is derived from the SS jyā, not from an epoch

SS II.28:

> paramāpakramajyā tu saptarandhraguṇendavaḥ /
> tadguṇā jyā trijīvāptā taccāpaṃ krāntir ucyate //

The specified maximum-declination jyā (paramāpakrama) is 1397, on
trijyā 3438. SS II.17–22 and II.32–33 give the table and arc recovery.
Both retained tabular witnesses have 1315 at 22°30′ and 1520 at 26°15′.
Interpolating in the actual SS table:

```text
epsilon = 22°30′ + (1397 − 1315)/(1520 − 1315) × 3°45′
        = 22°30′ + 82/205 × 3°45′
        = 24° exactly
```

Burgess's II.28 and II.32–33 notes explicitly recover 1397 by the
same interpolation at 24°. A continuous geometric interpretation of
the *same* stated ratio instead gives arcsin(1397/3438) =
23.975181903708638°, or 23°58′30.654853″. The two differ by
89.345147 arcseconds. The older geometry default used the continuous
interpretation but called it the native obliquity. That conflated two
arithmetic interpretations; it was not a tilt determined from a date.

New public modes:

- `SS_TABULAR`: 24° exactly for both current SS witnesses (default
  when neither an explicit mode nor a caller angle is supplied).
- `SS_CONTINUOUS`: 23.975181903708638° (the previous implicit sky-only
  default; still available explicitly).
- `CALLER_SUPPLIED`: legacy explicit `obliquity_deg` remains unchanged.
  It is a geometric choice, not an endogenous SS date constraint.

The previous optimized `native_model.EPS` and the frozen baseline are
unchanged. Existing explicit birth requests therefore keep their earlier
geometry. Mixed derived mode + caller value is rejected rather than
silently overwriting one of them.

New optional observation:

```json
{"kind":"obliquity","basis":"SS_TABULAR","obliquity_deg":24,"tolerance_deg":0.01}
```

It tests model compatibility for the same constant at *every* epoch.
An incompatible observation rejects the model rather than selecting an
invented year. Compatible observations cannot distinguish years. Use
`SS_CONTINUOUS` for a comparison to that explicitly named interpretation.

SS III.8, 13–16 also provides shadow/hypotenuse and signed zenith-distance
methods. If an authenticated noon solstice shadow, gnomon and site latitude
are supplied, the solar declination's magnitude at that observed solstice
can independently estimate tilt using those rules. No such observations
were supplied here, and no observational tilt estimate is claimed.

## 2. Epoch and ayana remain separate

SS III.9–12 assigns 600 librations in a mahāyuga and the signed folded
bhuja × 3/10. The exact period is 7200 source solar years
(1,577,917,828/600 civil days), with ±27° turning points. The signed
native correction varies with elapsed Ahargaṇa, whereas II.28's
maximum-declination constant does not. Creation elapsed days and
Kali-relative days yield identical ayana because the creation-to-Kali
offset is an integer number of its cycles (271,650). The new trace
actually computes both axes and checks equality, including signed days.

Illustrative model dates, proleptic Gregorian January 1 at the inherited
zero-offset civil time, first correction subtract:

| Calendar year CE | SS tabular tilt | SS ayana |
|---|---:|---:|
| 1500 | 24° | +15.011003° |
| 1700 | 24° | +18.010890° |
| 1900 | 24° | +21.010736° |
| 2030 | 24° | +22.960669° |

The alternate existing sign reverses ayana, not tilt. These calendar
labels are declared model conversions, not ancient observed solstices.
III.11–12 calls for comparing computed and observed equinox/solstice
longitudes to establish the direction. With no independent observation
provenance, both supported signs are retained.

## 3. Graha-kakṣā — distinct mean and conjunction circles

SS XII.81–84 gives the ākāśakakṣā as lunar revolutions per kalpa times
324,000 yojanas, then divides by the corresponding revolutions. The
circumference-to-diameter ratio is sqrt(10), I.59. Thus:

```text
Akasha-kaksa = 324000 × 57753336 × 1000
             = 18712080864000000 yojanas
C(rotor) = Akasha-kaksa / abs(kalpa revolutions)
center radius = C(rotor)/(2 sqrt(10))
height above surface = center radius − 800 yojanas
```

XII.85–89 and Raṅganātha explicitly distinguish Mercury and Venus
śīghrocca circles from the common Sun/Mercury/Venus **mean** circle.
The older `orbit_length('MERCURY')` and Venus counterpart returned
only the conjunction circumference labeled by the body. The numeric
legacy return is maintained, now with explicit rotor/role metadata and
a separate mean circumference. Named mean and śīghrocca rotors appear
separately in the geometry trace. Auxiliary lunar apsis/node circles
are not positions or distances of physical bodies. No distance ratio
is introduced into the longitude corrections.

| Rotor | Derived yojanas | Printed XII.85–89 |
|---|---:|---:|
| Moon | 324,000 | 324,000 |
| Mercury śīghrocca | 1,043,207.797933 | 1,043,209 |
| Venus śīghrocca | 2,664,636.707576 | 2,664,637 |
| Sun/Mercury/Venus mean (each) | 4,331,500.2 | 4,331,500 |
| Mars | 8,146,908.813531 | 8,146,909 |
| Lunar apsis | 38,328,483.979001 | 38,328,484 |
| Jupiter | 51,375,764.274340 | 51,375,764 |
| Lunar node | 80,572,864.320223 | 80,572,864 |
| Saturn | 127,668,255.444572 | 127,668,255 |
| Asterism circle (60 × solar circle) | 259,890,012 | 259,890,012 |

Mercury śīghrocca differs by −1.20206656 yojanas, beyond nearest-integer
rounding, using I.31 and XII.81–82. The logger emits
`KAKSA_PRINTED_DISCREPANCY`. Do not alter either source reading or
revolution count to force agreement. This is a textual-arithmetic
discrepancy, not demonstrated longitude error. All other displayed
circle rows agree after nearest-integer rounding. These are traditional
source circles, not modern heliocentric orbital distances.

## 4. Śīghrocca and geocentric position

SS I.29–32 and II.34–45 specify:

- Mercury/Venus: solar mean rotor and distinct conjunction (śīghrocca).
- Mars/Jupiter/Saturn: their own mean rotor and solar śīghrocca.
- Sun/Moon: single manda; no planetary śīghra stage.

The existing four-stage tabular algorithm is retained. In the last
śīghra triangle the radial side is R + koṭiphala, tangential side is
bhujaphala, and the hypotenuse is their norm (cala karṇa). In the
source fourth correction, the inverse jyā determines the signed
equation and the manda-corrected base is corrected **once**. The trace
reports the side lengths, hypotenuse, equation and exact closure of
the tabular base-plus-equation longitude. The continuous atan2 of the
same triangle is reported separately; its small difference from the
tabular inverse is not a correction to promote. The resulting true
longitude is already geocentric. A second geocentric subtraction
would double-count the fourth correction.

The full trace computes an ecliptic unit vector from the returned
longitude and vikṣepa, then rotates about the equinox axis by the
explicit obliquity to give a spherical right ascension and declination.
This is a geometric reconstruction of the source values; no
heliocentric orbital state is assumed or inferred.

## 5. Vikṣepa and declination

SS I.68–70: lunar mean maximum vikṣepa is 21600/80 = 270′;
one ninth is 30′. Jupiter 2×, Mars 3×, Mercury/Venus/Saturn 4×.
Both witness paths retain these existing constants.

SS II.7–8, 56–57 and Raṅganātha, Parameśvara and Kamalākara:

| Class | Node in latitude calculation | Latitude angle | Divisor |
|---|---|---|---|
| Moon | Uncorrected lunar node | true Moon − node | trijyā |
| Mars/Jupiter/Saturn | mean node + final śīghra equation | true longitude − corrected node | final śīghra hypotenuse |
| Mercury/Venus | mean node − third manda equation | śīghrocca − corrected node | final śīghra hypotenuse |

Multiply the signed jyā of that angle by the appropriate mean latitude
in arcminutes and divide by the indicated radius. The Moon and
Jupiter/Mercury node-argument examples in Burgess II.56–57 were tested
as isolated published inputs, not reinserted as changed model rates.
Jupiter's printed 11°26′ argument is invariant under the common
+3°05′ fourth correction; the Mercury printed 114°14′ follows applying
the opposite signed third manda to its node.

II.58 approximates true declination by the signed sum of II.28's
tabular ecliptic declination and vikṣepa. Raṅganātha explicitly notes
the approximation in the commentary. A spherical projection of the
same ecliptic angles instead uses:

```text
sin(delta) = sin(beta) cos(epsilon)
             + cos(beta) sin(epsilon) sin(lambda_tropical)
```

These are not the same numeric observable. Both have explicit names
and can be independently requested as a new birth constraint:
```json
{"kind":"declination","body":"Moon","basis":"SS_ADDITIVE","declination_deg":8.5,"tolerance_deg":0.05}
```
or basis `SPHERICAL_GEOCENTRIC` with a corresponding spherical
measurement. The example angle is illustrative only. The inverse
solver uses a witness-specific conservative slope bound for the
source tabular formula and a spherical arc-motion bound for the
projection. Candidate replay tests the same named quantity against its
independent rational or direct spherical path. Existing ecliptic
longitude/latitude constraints are not reinterpreted as declination.

SS VIII.1–12,20–21 catalogue dhruvaka and stellar vikṣepa are polar
coordinates along a declination circle, as distinguished in Burgess's
VIII.1 figure and commentary. Existing polar-proxy and spherical
reconstruction paths remain separately labeled. A nakṣatra sector
or candidate star inferred from Sun/Moon is not independent observed
evidence. No stellar identification, date or parallax is invented.

## 6. Explicit longitude reference frames

The SS native relation (III.9–12) is:

```text
tropical = (nirayana + signed ayana) mod 360
nirayana = (tropical − signed ayana) mod 360
```

Longitude means ecliptic longitude, not right ascension, observer
geographic longitude, or apparent topocentric longitude. The API
accepts `coordinate_origin: "GEOCENTRIC"`; older requests lacking
it are explicitly reported as legacy-assumed geocentric. Unsupported
origin is rejected, not guessed. Observer location changes the
local mean-time/horizon calculation, but at a fixed native instant
does not change geocentric ecliptic longitude. SS I.60–67 concerns
the reference-meridian day correction; the birth calendar layer
already applies it when converting the civil coordinates, so it is
not applied again. SS eclipse parallax/dṛkkarma are separate,
event-specific operations, not arbitrary corrections to the supplied
ecliptic longitudes. A house system is not needed for these planetary
coordinates and Placidus is not an SS longitude rule.

## 7. Validation and private inverse rerun

- 70 targeted SS workflow regression tests passed, including ten
  new geometry/obliquity tests.
- Both table witnesses: exact 24° recovery, signed ayana turning
  points and epoch axis equality; separate mean/conjunction circles;
  independent II.56–57 node argument fixtures; seven-body
  longitude/latitude/triangle/vector closure at signed, zero and
  fractional native days; spherical/source declination constraints;
  latitude, longitude and site invariance; polar star reconstruction.
- The standalone seven-body trace produces valid JSON. The updated
  synthetic 24-constraint example (the existing 23 plus a static
  obliquity observation) gives a single confirmed ~28-second
  candidate around its known synthetic target, with source traces.
- The previously supplied four-longitude inverse request was rerun
  over 1500–2030 inclusive using SS_TABULAR obliquity instead of
  the previous continuous interpretation. All eight combinations of
  two SS witnesses, two ayana signs and two inverse strategies
  completed, with zero matches. No tolerance, epoch, rate or
  longitude correction was changed. The Sun–Saturn relative
  longitude rejection is unchanged (minimum residual 5.727298°
  in the remaining negative-sign phase window). Obliquity and
  observer latitude do not affect this longitude-only comparison.
  A common ayana shift cancels in the relative longitude.
- Input provenance/frame and independent measured-sky accuracy
  remain outstanding. The identified metadata/interpretation issues
  are resolved in the API, not by declaring an unsupported birth
  date. The Mercury printed circle discrepancy remains recorded.

## 8. Run

```sh
python optimized/solver_v4.py --input examples/ss_geometry_trace.json \
  --output /tmp/ss_geometry_trace.json --log-level DEBUG --log-file /tmp/ss_geometry_trace.log
python optimized/solver_v4.py --input examples/birth_workflow_source_geometry.json \
  --output /tmp/ss_geometry_birth.json --log-level INFO
PYTHONPATH=optimized python -m unittest discover -s tests -p 'test_ss*.py'
```

Add `"geometry":{"nearest_count":3,"source_trace":true}` to opt in to
the circle audit before search and the source projection of feasible
representatives. Logs include FIXED_OBLIQUITY_CONSTRAINT,
KAKSA_PRINTED_DISCREPANCY, SS_GEOMETRY_TRACE, SS_PROJECTION and
the earlier rejection/phase diagnostic events.

## References — SS only

- [Sūryasiddhānta Sanskrit GRETIL number-word text](https://gretil.sub.uni-goettingen.de/gretil/corpustei/transformations/html/sa_sUryasiddhAnta.htm):
  I.29–32, 59–70; II.7–8, 17–33, 34–45, 56–58; III.8–16;
  VIII.1–12, 20–21; XII.81–90.
- [Chapter I, Madhyamādhikāra, with commentaries](https://vishvasa.github.io/jyotiSham/observation/history/hindu/sUrya-siddhAntaH/sarva-prastutiH/01/):
  native revolution counts and vikṣepa constants.
- [Chapter II, Spaṣṭādhikāra, with commentaries](https://vishvasa.github.io/jyotiSham/observation/history/hindu/sUrya-siddhAntaH/sarva-prastutiH/02/):
  II.28, 32–33, 34–45, 56–58; Burgess's worked interpolation,
  Jupiter/Mercury examples and Raṅganātha, Parameśvara, Kamalākara explanations.
- [Chapter III, Tripraśnādhikāra, with commentaries](https://vishvasa.github.io/jyotiSham/observation/history/hindu/sUrya-siddhAntaH/sarva-prastutiH/03/):
  III.8–16, ayana and shadow-based geometry.
- [Chapter VIII, Bhagrahayutyadhikāra, with commentaries](https://vishvasa.github.io/jyotiSham/observation/history/hindu/sUrya-siddhAntaH/sarva-prastutiH/08/):
  dhruvaka/vikṣepa, Burgess Fig. 30.
- [Chapter XII, Bhūgolādhyāya, with commentaries](https://vishvasa.github.io/jyotiSham/observation/history/hindu/sUrya-siddhAntaH/sarva-prastutiH/12/):
  XII.81–90; Raṅganātha's circumference derivation, mean and śīghrocca
  distinction and 60-times stellar circle.
- [Historical source and commentary reference registry](REFERENCES_15.md).
  Ebenezer Burgess, *Translation of the Sûrya-Siddhânta* (1860):
  only explanatory source arithmetic and geometry, not his modern comparison
  columns or corrected astronomical constants.
