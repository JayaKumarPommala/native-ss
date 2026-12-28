# Recovering an ascending node from an observation

The [example](../../examples/ss_pata_inverse.json) uses an idealized Venus observation near 1660 BCE. The SS inverse accepts one measured position at a time. It never replaces a revolution count or saves an inferred node as a new starting position.

## Running the workflow

From the repository root, with the normal project dependencies installed, run

```sh
python optimized/solver_v4.py --input examples/ss_pata_inverse.json --output pata.json
PYTHONPATH=optimized python -m unittest discover -s tests -p 'test_ss_pata_inverse.py'
```

Use mode `source_accuracy`, profile `SS_PATA_INVERSE_V1` and operation `recover_pata`. Check **result.status** before using any candidate. The outer status describes successful dispatch.

| Argument | Meaning |
| --- | --- |
| body | Moon, Mercury, Venus, Mars, Jupiter or Saturn |
| witness | RANGANATHA_RECURRENCE or GRETIL_NUMBER_WORDS |
| ayana_sign | +1 or −1 for the first quarter of III.9–10. JSON uses 1 for positive. No automatic sign selection. |
| time | One of `{"jd_ut":1115108.5}` or `{"local_mean_jd":1115108.7105092593}`. The latter example is for 75°47′ E. |
| site | Geographic latitude in degrees north and longitude in degrees east. Local mean JD minus east longitude divided by 360 yields JD UT. An already universal time receives no second longitude correction. |
| longitude_deg | Measured geocentric tropical ecliptic longitude, in degrees from 0 to 360 |
| sun_longitude_deg | Simultaneous tropical solar longitude, required for the five planets |
| direction | ASCENDING or DESCENDING selects the half of the latitude argument near the corresponding crossing. Establish this from adjacent readings. |
| reading | Exactly one of the three input forms below |
| elongation_change_deg | Optional for Mercury and Venus. Signed change in planet minus Sun from half a day before to half a day after the observation, unwrapped across 0°. Only the sign is used. Zero leaves both branches available. |

Reading forms are `{"latitude_deg":0}` for ecliptic latitude, `{"declination_deg":-19.07}` for equatorial declination, or `{"altitude_deg":30.23,"azimuth_south_west_deg":48.69}` for a horizon measurement. Azimuth starts at south and increases toward west. Use geometric readings with refraction and observer parallax already removed. The horizon test projects geocentric rays onto a local horizon. It does not test daylight, extinction, terrain or visibility to the naked eye.

The example gives a tropical node near 44.791°. Remove the change in elongation to see both solutions.

| result.status | Interpretation |
| --- | --- |
| UNIQUE | One candidate under the stated model and branch |
| AMBIGUOUS | Several candidates remain. Keep all until additional information is available. |
| MOTION_CONFLICT | Neither retained geometric solution satisfies the motion sign. Candidates are diagnostic only. |
| LONGITUDE_OUT_OF_RANGE | The observed elongation falls outside the model's attainable range. |
| LATITUDE_OUT_OF_RANGE | No phase supports the inferred latitude at the computed karṇa. |
| BELOW_HORIZON | The supplied altitude is zero or negative. |

The returned node is ascending even for a descending observation. The sidereal field uses the requested SS ayana convention. The tropical field restores that rotation. The phase field denotes the mean Moon or outer planet longitude, or Mercury's or Venus's śīghrocca. The candidate includes signed corrections and the final karṇa divided by the radius. The Moon has a single manda stage and no śīghra stage. Existing opt-in JSON diagnostics record the body, outcome and count without logging readings.

## What was inverted

1. Use the repository's nominal R94 JD origin for the elapsed day. The origin uses 75°46′ E. The example site uses Burgess's 75°47′ E. These have different roles. No historical time correction is inferred.
2. For a local sight, reverse the signed north–south base and amplitude construction in III.22–24, using the 12-digit equinoctial shadow from III.13–16. The first measurement is the altitude and bearing on the local sphere. The calculation does not require a planet to cast a visible shadow.
3. Compute the ecliptic declination from the measured tropical longitude and the tabular maximum sine 1397 at radius 3438. Subtract it from the measured declination under II.58. This additive rule is approximate. A directly measured latitude bypasses this step.
4. Undo the selected ayana once. Numerically invert the solar manda stage and then the existing planetary longitude stages. For Mercury and Venus, bracket both sides of greatest elongation before applying the motion sign. The time-dependent apsides and daily motions remain those of SS. This search is numerical and does not prove uniqueness for noisy data.
5. Invert II.57 at the computed karṇa using the declared half-orbit. Subtract this argument from true lunar longitude, from śīghrocca plus signed third manda for Mercury and Venus, or from true longitude minus the last śīghra for the outer planets.

## Reproduction and interpretation

```sh
PYTHONPATH=optimized python benchmarks/ss-pata-inverse/roundtrip.py
# Optional comparator with pyswisseph 2.10.3.2 and Swiss planet and Moon files
PYTHONPATH=optimized python benchmarks/ss-pata-inverse/replay.py --ephe /path/to/ephe
```

The [round trip](../../benchmarks/ss-pata-inverse/roundtrip.json) checks the original node against the candidate set at 8,060 off-node SS samples. The 2,346 inner-planet samples intentionally omit the extra motion reading and retain both branches. Calendar bounds use 2,511 SS mean lunations centred on JD 1115108.5 UT, 1 January 1660 BCE on the Julian calendar.

The optional [comparison](../../benchmarks/ss-pata-inverse/comparison.json) finds Swiss latitude zeros independently and brackets them with opposite signs. It needs the Swiss files covering that interval, including semom18.se1 and seplm18.se1. A fallback to a different ephemeris raises an error. Swiss supplies simulated measurements and reference directions only. The operation itself has no Swiss dependency.

Of 8,060 events, 4,025 are above Ujjain's geometric horizon. The positive ayana branch gives 3,825 unique inversions and the negative branch gives 3,850. These are different subsets. Compare their mean errors cautiously. Mercury has 180 unreachable positive-branch observations, two motion conflicts and two ambiguous results. Venus has 16 unreachable observations.

The reported error is the mean absolute wrapped difference from the crossing direction, geocentric for the Moon and heliocentric for the planets. Descending events are shifted by 180°. The central median transports each accepted estimate using unchanged SS node motion, taking the median of wrapped offsets from the native node before returning to tropical longitude. It is a diagnostic of simulated measurements. It cannot date the original observations or certify historical accuracy.

## References

- [SS I.59–67](https://vishvasa.github.io/jyotiSham/observation/history/hindu/sUrya-siddhAntaH/sarva-prastutiH/01/) for the meridian and longitude with Burgess's note on Ujjayinī.
- [SS II.28, II.33–45 and II.56–58](https://vishvasa.github.io/jyotiSham/observation/history/hindu/sUrya-siddhAntaH/sarva-prastutiH/02/) for declination, corrections and latitude.
- [SS III.9–16 and III.22–24](https://vishvasa.github.io/jyotiSham/observation/history/hindu/sUrya-siddhAntaH/sarva-prastutiH/03/) for ayana and local geometry, including Raṅganātha's note extending the amplitude rule to planets.
- [SS XIII.5–15 and XIII.19–24](https://vishvasa.github.io/jyotiSham/observation/history/hindu/sUrya-siddhAntaH/sarva-prastutiH/13/) for the sphere, local horizon and time instruments. Simulated observations assume known time.
- [Swiss Ephemeris programmer's reference](https://www.astro.com/swisseph/swephprg.htm) for the optional comparison.
