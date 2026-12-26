# SS-BIRTH-WORKFLOW-01 — inverse date and time from partial observations

**Additive update:** Gregorian/Julian input, named and historical clock conversion,
including DST-aware local time constraints, are specified in [SS-BIRTH-WORKFLOW-02](BIRTH_TIME_CONVERSIONS_V1.md). The original fixed-offset workflow remains supported.

This additive workflow joins existing Sūrya Siddhānta calculations to an inverse search.
It does not change the V4 inverse solver, native rates, baseline, source archive or historical
benchmark evidence. No modern ephemeris, bīja adjustment, empirical calibration, external
astronomical system or date prior is used.

## Complete 23-constraint request

[Complete JSON fixture](../../examples/birth_workflow_complete_23_constraints.json)
contains every supported constraint kind (14), ten exact longitude comparisons
(nine grahas plus Lagna), and 13 additional observations, for 23 total.
It requests Gregorian, Julian and SS Ahargaṇa with 16 time representations
and six decimal places. It is synthetic and all constraints are mutually
consistent within the declared model. Replace known observations and remove
unknown ones; delete unused star definitions.

Validated against the existing SS engine: complete search from 5000 BCE
through 2026 CE; one confirmed window at year 1200 BCE, August 19,
approximately 04:36:46–04:37:15 LMT, representative 04:37:00.
All 23 checks match. The approximately 29-second interval is not a
certification of birth-time accuracy. The separate regression test verifies
coverage, search completeness, exact-source replay and output formats.

```sh
python optimized/solver_v4.py --input examples/birth_workflow_complete_23_constraints.json --output /tmp/birth-complete.json
PYTHONPATH=optimized python -m unittest discover -s tests -p 'test_ss_birth_workflow_complete.py' -v
```

## Geometry-first mode

An opt-in [Earth–graha–star geometry workflow](SKY_GEOMETRY_WORKFLOW_V1.md)
establishes observed neighbors, Sun/Moon rays and conditional SS star
projections before the date search. Derived relative-angle constraints only
reject incompatible regions and cannot increase evidence or alter the
original tolerances. Use `"geometry":{"nearest_count":3}` in a birth request,
or run the separate `sky_geometry` mode without date or birthplace.

## Run

```sh
python optimized/solver_v4.py --input examples/birth_workflow_request.json --output /tmp/birth.json
python optimized/solver_v4.py --input examples/birth_workflow_partial.json --output /tmp/partial.json
# Optional request-stage timing, plus diagnostic counts in the result:
python optimized/solver_v4.py --input examples/birth_workflow_request.json --output /tmp/birth.json --telemetry-dir /tmp/birth-telemetry
```

Python integration: `from solver_v4 import run_request` with `PYTHONPATH=optimized`;
call `run_request(request_dict)`. The endpoint is `mode: birth_workflow`,
`profile: SS_BIRTH_WORKFLOW_V1`. The existing CLI and Python request router are reused;
no hosted computation endpoint is added to the static Pages dashboard.

## Inputs

- **Search window:** `start_year`, `end_year` inclusive local proleptic Gregorian years
  in astronomical numbering (0 = 1 BCE; −1199 = 1200 BCE). Or a closed
  `start_native_day`, `end_native_day` interval. A range is required; up to approximately
  10,000 years per request. The calendar interval includes representable native days
  before the following new year; second-rounded labels can round to that boundary.
- **Location:** `latitude_deg` north positive, `longitude_deg` east positive,
  optional `utc_offset_minutes`. Default output clock is local mean solar time (LMT).
  An explicitly supplied fixed offset is a conversion convention, not an inferred time zone.
- **Obliquity:** the default `obliquity_mode: "SS_TABULAR"` derives 24°
  using SS II.28 and the named table. `SS_CONTINUOUS` derives 23.9751819°
  from the same jyā ratio; an existing explicit `obliquity_deg` remains a
  caller-supplied geometry value. Obliquity is fixed, not an epoch-dependent
  tilt. A separate obliquity observation only tests constant compatibility.
  See [geometry and reference-frame audit](GEOMETRY_FRAME_AUDIT_V1.md).
- **Origin:** `coordinate_origin: "GEOCENTRIC"` (legacy omission is
  explicitly marked assumed). Other origins are rejected. Site latitude
  and longitude affect the local horizon/clock, not geocentric longitude
  at a fixed native instant.
- **Witness:** `GRETIL_NUMBER_WORDS` (default) or `RANGANATHA_RECURRENCE`, separate
  declared jyā readings. `ayana_sign` is −1 (default, inherited V4 convention) or +1
  for the alternate literal libration sign. `zodiac` defaults to `nirayana`; explicit
  `tropical` uses the declared SS ayana, not modern precession.
- **Constraints:** 1–64 typed observations; any nonempty subset. Numeric tolerances
  are required; no missing planet or longitude is imputed. Planets are Sun, Moon,
  Mercury, Venus, Mars, Jupiter, Saturn; Rahu and Ketu are phase nodes. Ascendant is
  available within nondegenerate horizon geometry. Text names use roman Sanskrit
  (including normalized IAST) or specified English zodiac signs; sectors may instead
  be numbered from 1. `id` is optional but must be unique when supplied.
- **Stars:** array of named coordinates or explicitly declared SS VIII polar
  catalogue proxies (see below).
- **Solver:** `resolution_seconds` (default 60), `initial_cell_days` (32),
  `max_nodes` (1,000,000), `max_results` (100), `result_offset` (0).
  Resolution bounds uncertain leaf thickness, not physical time accuracy.
  A capped initial grid is coarsened without omitting the input interval.
  Pagination repeats the deterministic search and ranks all discovered components.

### Supported constraint types

| kind | Required fields | Meaning |
|---|---|---|
| longitude | body, longitude_deg, tolerance_deg | Continuous graha or ascendant angle |
| rasi | body, name | 30° sign |
| nakshatra | body, name; optional pada | 27 sectors of 13⅓°, or 108 pādas; nirayana |
| tithi | number (1–30) | Moon minus Sun, 12° |
| karana | number (1–60) | Half-tithi, 6°; chronological index |
| yoga | number (1–27) | Nirayana Sun plus Moon, 13⅓° |
| relative_longitude | first, second, difference_deg, tolerance_deg | Signed first-minus-second angle modulo 360 |
| star_conjunction | body, star, tolerance_deg; optional difference_deg = 0 | Longitude offset, not physical angular separation |
| star_separation | body, star, separation_deg, tolerance_deg | Spherical geocentric separation with explicit ecliptic star latitude |
| ecliptic_latitude | body, latitude_deg, tolerance_deg | SS II.56–57 signed vikṣepa |
| declination | body, basis, declination_deg, tolerance_deg | Explicit SS_ADDITIVE (II.58) or SPHERICAL_GEOCENTRIC |
| obliquity | obliquity_deg, tolerance_deg; optional basis | Date-independent compatibility with SS_TABULAR or SS_CONTINUOUS |
| altitude | body, altitude_deg, tolerance_deg | Geocentric spherical horizon altitude at supplied location |
| star_altitude | star, altitude_deg, tolerance_deg | Same geometry with explicit ecliptic star latitude |
| local_time | hour, tolerance_minutes; optional basis | 24-hour mean local clock; basis LOCAL_MEAN (default) or OUTPUT_CLOCK |
| commutation_motion | body, state (DIRECT/RETROGRADE) | SS II.53–55 literal commutation sector for five star-planets |

`frame` optionally overrides the request zodiac for angular longitude/sector
constraints; nakṣatra and yoga always require nirayana. Tithi and karaṇa are
frame-invariant. Sector ownership is half-open at representative points; numerical
boundary enclosures are retained rather than treated as proven inside.

For a star, explicitly declare one of:

```json
{"name":"EXAMPLE_STAR","coordinate_mode":"FIXED_NIRAYANA_ECLIPTIC","longitude_deg":42.5,"latitude_deg":1.5}
```

or

```json
{"name":"ROHINI","coordinate_mode":"SOURCE_POLAR_LONGITUDE_PROXY"}
```

SS VIII gives polar coordinates, not an ordinary ecliptic catalogue. A named
polar proxy is therefore permitted ONLY for a caller-authorized nirayana
longitude comparison, not physical sky separation or altitude. Explicit user
ecliptic coordinates may be supplied without latitude for longitude comparison;
physical separation and altitude require latitude. These coordinates are static,
not validated star identifications or proper-motion models.

## Workflow

1. Validate input and select witness, frame, local site and native day range.
2. Use SS I–II native phase, manda and śīghra operations to calculate requested
   grahas. Compute nodes and latitude through the same declared source rules.
3. Calculate candidate-dependent ayana (III.9–10), Sun/Moon calendar divisions,
   and optional local spherical geometry at supplied obliquity/site. The inherited
   reference is mean civil midnight at 75.78° E; this is a model convention.
   For zero-offset Julian date, JD = 588466 − 0.5 − 75.78/360 + native day.
4. Subdivide the entire search interval. For midpoint residual magnitude r,
   half-width h and analytic speed bound L, a constraint excludes a whole
   interval only when r − Lh − numerical guard exceeds the tolerance.
   All constraints proven inside give an accepted interval; unresolved intervals
   split until the requested resolution or explicit search budget. Absolute
   shortest-circle distance is used across 0°/360°. Derivative bounds are
   calculated separately for each jyā witness, including epicycle stages and
   local horizon rotation. This is a conservative numerical enclosure of the
   declared continuous model, not a proof that the historical sky agreed with it.
5. Merge adjacent confirmed and unresolved regions, retain both types, and keep
   excluded/unscreened states distinct. Rank by confirmed status and normalized
   representative residual, not probability. A representative is the midpoint of
   the widest confirmed subinterval, not a claim of the true instant.
6. Recalculate every returned representative via the separate existing
   fraction/60-digit radical source path, including the nine grahas, signed
   vikṣepa, ayana and commutation. Reevaluate input predicates on those values.
   Local spherical geometry is then calculated on the replayed source values.
   A confirmed result failing replay raises an error rather than certifying it.
7. Return full results, per-constraint target/predicted/residual/pass, model
   clock labels, candidate intervals, nine grahas, rāśi, nakṣatra/pāda,
   tithi, karaṇa, yoga, and ascendant where nondegenerate. Diagnostic counts
   include interval rejections, confirmations, subdivisions, boundary leaves,
   constraint evaluations, and unscreened coverage. CLI logs report stage
   and disposition; optional telemetry records request stages.

| Status | Interpretation |
|---|---|
| FEASIBLE_UNIQUE_WINDOW | One contiguous candidate region containing a proven interval, all other search regions excluded. Not necessarily one instant. |
| MULTIPLE_CANDIDATE_WINDOWS | More than one candidate region; supply additional independent constraints to narrow. |
| NO_MATCH_WITHIN_MODEL | All intervals rejected in the complete bounded search under declared assumptions. |
| BOUNDARY_UNRESOLVED | Single remaining region without a proven interval; finer resolution may help. |
| SEARCH_BUDGET_EXHAUSTED | Search incomplete; remaining unscreened coverage is reported, never interpreted as a rejection. |

## Validation

The [full synthetic request](../../examples/birth_workflow_request.json) contains
four independently replayed SS positions (Sun, Moon, Jupiter, Saturn), a synthetic
fixed star separation and solar altitude. The date is not supplied as a
seed. Known synthetic local time: 1200 BCE August 19 04:37:00 (proleptic Gregorian,
LMT), latitude 25.3° N, longitude 82.5° E, obliquity 24°. The search covers
5000 BCE through 2026 CE (7,026 calendar years). With a 1 s leaf resolution,
the result is one confirmed candidate region, approximately 04:36:17–04:37:43
LMT, representative 04:37:00, duration 85.69 s (not 1 s birth accuracy).
The interval screen evaluated 80,302 intervals. Source replay maximum
difference was about 2.05e−10 arcsec. The first CLI run took about 0.53 s wall time
in this environment; this is a workflow smoke measurement, not a formal
performance comparison. The 0.53 s includes startup. No physical sky inference
is supported by this synthetic test.

The [partial example](../../examples/birth_workflow_partial.json) includes only
solar sign, lunar nakṣatra, tithi and a local time band, and yields three confirmed
candidate windows over nine years. This is intentionally ambiguous.

Tests exercise both source witnesses, eras and calendar leap cases, the full
blind synthetic recovery, partial multi-window recovery and pagination, angular
wrap and clipped intervals, contradictory inputs, budget safety, threshold
ownership, geometry cardinals, star-coordinate validation, local clock and
the original 14 constraint types, plus sampled derivative checks. The newer geometry audit adds declination and obliquity tests. Run:

```sh
PYTHONPATH=optimized python -m unittest discover -s tests -p test_ss_birth_workflow.py -v
bash run_ss_only_checks.sh /tmp/ss-birth-regression
```

## Source references and evidence limits

- [Sūrya Siddhānta Sanskrit, GRETIL](https://gretil.sub.uni-goettingen.de/gretil/corpustei/transformations/html/sa_sUryasiddhAnta.htm):
  I.29–58 native epoch/revolutions; II.15–22 jyā values; II.29–45 equations;
  II.53–57 commutation/vikṣepa; II.60–69 time and calendar divisions; III.9–10 ayana;
  VIII.1– polar catalogue; XII geometry.
- [Sūrya Siddhānta with Raṅganātha, Hall edition](https://vishvasa.github.io/jyotiSham/observation/history/hindu/sUrya-siddhAntaH/sUrya-siddhAntaH_saTIkaH_BI/)
  and [chapter II commentary comparison](https://vishvasa.github.io/jyotiSham/observation/history/hindu/sUrya-siddhAntaH/sarva-prastutiH/02/):
  declared table witness and literal commutation/latitude procedure.
- [Existing comprehensive bibliography](REFERENCES_15.md),
  [independent source calculations](ACCURACY20_REPORT.md) and
  [Whish review](ACCURACY18_REPORT.md): prior source and accuracy boundaries unchanged.

Spherical coordinate rotation, Gregorian date labels, interval enclosures,
ranking and pagination are workflow mathematics, not additional textual rules.
No refraction, parallax, historical civil time zone, physical precession,
stellar proper motion or delta-T has been inferred. Fixed-obliquity input does
not authenticate the epoch, and no measured independent real-sky observations
or new Whish manuscript collation were introduced. The model predicts candidates
conditional on the supplied evidence; it cannot certify a historical birth.
