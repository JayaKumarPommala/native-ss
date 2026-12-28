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
| elongation_change_deg | Optional for Mercury and Venus. Signed change in planet minus Sun from half a day before to half a day after the observation, unwrapped across 0°. The direct filter uses the sign. A secondary calculation can use the measured amount. |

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

## Diagnosing Mercury and Venus

Use the [Mercury series example](../../examples/ss_pata_mercury_series.json) to see both solutions for the same measured longitude. The singular observation admits two SS phases. At JD 1115684.7661076868, both have an increasing planet-minus-Sun separation. The branch with the smaller daily motion residual has the larger error across the neighboring longitudes.

```sh
python optimized/solver_v4.py --input examples/ss_pata_mercury_series.json --output branches.json
PYTHONPATH=optimized python -m unittest discover -s tests -p 'test_ss_inner_pata.py'
```

The optional Mercury or Venus argument `neighbor_longitudes` is a list of objects. Each gives a distinct, nonzero `offset_days` from the central instant and the same planet's tropical `longitude_deg`. All measurements should use the same coordinate and time conventions. An observation on each side helps check the branch. There is no need to supply a node, change the reference meridian or adjust an SS rate.

### Read both results

The original `result.status` and `result.candidates` always describe the direct longitude inversion. For an inner planet, `elongation_range` gives the signed limits, target and gap in degrees relative to the inferred SS **mean** Sun. The measured daily change uses the **true** Sun. The two quantities serve different purposes.

If the target lies beyond the numerical extrema, a second check subdivides the entire phase circle. It uses the existing absolute-rate bound with all inputs except śīghrocca fixed. A cell is eliminated only if its distance to the target exceeds the maximum change to either endpoint plus the numerical guard. A true `excluded_by_bounds` records exclusion over the whole circle under the implemented tables and parameters. A false value means the independent check was inconclusive.

When extra measurements permit a second calculation, inspect `result.recovery`. A null `selected_index` means no preferred branch. Otherwise it indexes **recovery.candidates**, separate from the original candidates. Candidate errors have the sign computed minus measured. The node is always the ascending node.

| Recovery status | Interpretation |
| --- | --- |
| SERIES_RANKED | Both longitude branches remain possible. The selected one gives the smaller mean absolute wrapped error on the supplied neighboring observations. |
| MOTION_MATCH | A direct branch also reproduces the supplied one-day change within numerical precision. |
| NEEDS_NEIGHBORS | The measured amount of motion does not match either direct branch exactly. Supply neighboring longitudes to distinguish them. |
| MOTION_ESTIMATE | The measured one-day change was inverted separately. The predicted central longitude can disagree with the observation. Read `longitude_error_deg` before using this estimate. |
| TIED or NO_SOLUTION_FOUND | No selection. The numerical search cannot exclude a tangency between grid samples. |

For motion estimates, the solver advances and retreats the same SS phases by half a civil day and subtracts the two calculated elongations. It searches a full phase circle for the supplied change, retains solutions on the measured side of the Sun and uses II.56–58 with the inferred latitude. When several phases survive, the optional series takes precedence over the central longitude residual. The solver preserves the original rejected observation. It never clips a longitude to the model limit or feeds an inferred node back into the engine.

The search and ranking are numerical inversions of existing procedures. The source does not prescribe this ranking algorithm. The observed one-day difference is a finite interval. It is distinct from the instantaneous approximation in II.47–51. See [II.35–45, II.47–51 and II.56–58 with Burgess's worked stages](https://vishvasa.github.io/jyotiSham/observation/history/hindu/sUrya-siddhAntaH/sarva-prastutiH/02/).

### Reproduce the failure trace

```sh
PYTHONPATH=optimized python benchmarks/ss-pata-inverse/inner_replay.py \
  --ephe /path/to/ephe --log /tmp/inner.jsonl --csv /tmp/inner.csv > /tmp/inner.json
```

Use fresh paths for the log and CSV. The structured log records stage, range gap, exclusion outcome, branch count and ranking residuals. The [event ledger](../../benchmarks/ss-pata-inverse/inner_failures.csv) lists each failed direct inversion once per ayana branch. [Summary and errors](../../benchmarks/ss-pata-inverse/inner_comparison.json) cover this subset only.

For multiple candidates the replay samples daily geocentric longitudes on either side of the event, spanning one SS synodic cycle and excluding the central reading. These are simulated inputs, including times when an observer might not see the planet. The comparator reads the heliocentric node direction only after selection. This is a diagnostic on the original cases, with no claim of independent historical certification.

| Ayana sign | Body | Direct failures | Outside longitude range | Motion conflicts | Two direct branches | Mean absolute node error after secondary calculation |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| +1 | Mercury | 184 | 180 | 2 | 2 | 5.592° |
| +1 | Venus | 16 | 16 | 0 | 0 | 1.986° |
| −1 | Mercury | 166 | 165 | 1 | 0 | 10.972° |
| −1 | Venus | 9 | 9 | 0 | 0 | 1.073° |

The positive and negative runs include overlapping dates. The maximum recovered node error was 17.996° for Mercury on the positive branch and 34.845° on the negative branch. All 370 out-of-range cases across the two runs passed the independent exclusion check. A secondary estimate does not change the direct success count.

## References

- [SS I.59–67](https://vishvasa.github.io/jyotiSham/observation/history/hindu/sUrya-siddhAntaH/sarva-prastutiH/01/) for the meridian and longitude with Burgess's note on Ujjayinī.
- [SS II.28, II.33–45 and II.56–58](https://vishvasa.github.io/jyotiSham/observation/history/hindu/sUrya-siddhAntaH/sarva-prastutiH/02/) for declination, corrections and latitude.
- [SS III.9–16 and III.22–24](https://vishvasa.github.io/jyotiSham/observation/history/hindu/sUrya-siddhAntaH/sarva-prastutiH/03/) for ayana and local geometry, including Raṅganātha's note extending the amplitude rule to planets.
- [SS XIII.5–15 and XIII.19–24](https://vishvasa.github.io/jyotiSham/observation/history/hindu/sUrya-siddhAntaH/sarva-prastutiH/13/) for the sphere, local horizon and time instruments. Simulated observations assume known time.
- [Swiss Ephemeris programmer's reference](https://www.astro.com/swisseph/swephprg.htm) for the optional comparison.
