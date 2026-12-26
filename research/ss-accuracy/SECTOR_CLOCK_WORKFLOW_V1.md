# SS-SECTOR-CLOCK-01 — coupled three-shell celestial clock

## Purpose and model boundary

The Earth shell supplies the observer, native civil-day rotation, local mean time
and horizon. The middle shell contains the nine SS graha directions (including
the two lunar nodes, not physical discs). The outer shell contains the twelve
rāśi sectors, 27 nakṣatra sectors, 108 pādas and SS Chapter VIII stellar
references. The shells visualize common angular directions, not literal
physical distances. The planetary and stellar rays, nearest angular neighbors
and candidate stars are returned by the existing geometry workflow.

All needles are driven by **one** signed native civil-day variable, not nine
independently adjustable angles. No new astronomical rates, empirical
corrections, epoch offsets or modern ephemerides are used. The native mean
rotors can turn at signed rates; the true needles are nonlinear (including
retrograde intervals). Mercury and Venus geocentric mean rotors use the solar
mean, with their own śīghrocca rotors; Ketu is opposite Rāhu, not an independent
clock. Native apsidal and nodal auxiliary phases are returned separately.

## Opt-in request

Use the existing birth workflow profile with an explicit search domain,
observer, obliquity, ayana sign and the available observations. E.g.:

```json
{
  "solver": {
    "strategy": "SECTOR_CLOCK",
    "max_clock_windows": 200000,
    "resolution_seconds": 1,
    "initial_cell_days": 32,
    "max_nodes": 3000000,
    "max_results": 20
  },
  "geometry": true
}
```

This is a fragment of [the full 23-constraint request](../../examples/birth_workflow_sector_clock.json).
The default strategy `INTERVAL_SCREEN` is unchanged.
`max_clock_windows` caps analytic phase-band work (1–250,000);
when exhausted the entire prior family set is retained for the ordinary
true-position solver. This cap never silently drops an unprocessed band.

## Algorithm: solve rotations rather than sweep uniform date cells

Let t be the shared signed native civil day, D the unchanged civil-day count
in a Mahāyuga, r_i the corresponding signed revolution count, and o_i the
unchanged native epoch phase derived by the existing engine.

```text
mean_i(t) = (o_i + v_i * t) mod 360
v_i = 360 * r_i / D
true_i(t) = (mean_i(t) + correction_i(t)) mod 360
```

An observed angle or sector has center c and half-width w. Let E be a
conservative global upper bound on the selected witness's true correction.
A necessary mean-phase condition for a true match is

```text
c - w - E + 360*k <= o_i + v_i*t <= c + w + E + 360*k
k ∈ Z.
```

For each intersecting integer k, divide by the signed rate (reverse
endpoints for a negative rate) and intersect with the current t intervals.
Zero-rate relative hands test a constant angular residual. Closed bands are
used for this necessary screen, including tangent points; the original
half-open sector ownership rule remains in the final evaluator.

For a relative angle use the difference of the two rotors, and the sum
for nirayaṇa yoga. Bound combined corrections by summing the individual
bounds. The manda bound is inverse-jyā of the maximum normalized
epicycle radius. For the śīghra triangle, with normalized radius
rho, absolute numerator is at most rho and denominator at least 1-rho,
so the inverse-jyā argument is at most rho/hypot(rho,1-rho).
The final native true longitude is the mean plus the full manda and
full śīghra corrections; half-corrections only set the intermediate
arguments. These witness-specific bounds are rounded outward with a
small numerical guard.

For tropical observations the unchanged triangular SS ayana law is
split at its 90° and 270° turns. The mean-plus-ayana hand is linear on
each segment. Same-frame relative longitude and fixed nirayaṇa star
longitude plus ayana cancel the shared offset. The algorithm uses
exact rational endpoints for the phase-band intersection and rounds
them outward when handing them back to the binary64 solver. This is
a conservative necessary test; the correction envelope is not an
approximation substituted for the true position.

Process the slow phase families first, then fast lunisolar, lunar phase
and civil-clock constraints. Geometry-derived relative-angle bands
can participate since they are necessary conditions implied by the
original observations. Latitude, altitude, ascendant, true spherical
star separation and named-zone clock transitions are deferred to the
original true-position solver. Commutation motion is screened using
the mean śīghrocca minus mean graha, bounded by the full manda term;
the original native commutation definition decides the result.
A full-circle envelope is a no-op.

Within the remaining phase windows use the established analytic
Lipschitz interval logic and independent rational source-path replay.
All original constraints, tolerances, selected witness and geometry
are retained. No prior year or independent rotation of individual
needles is introduced. The domain is a caller-supplied search bound,
not an epoch assumption. Every feasible component, including unresolved
boundaries, is counted; output can be paginated. A search budget limit
is explicitly identified if encountered.

## Candidate output

In addition to existing times in the requested calendars and zones,
graha positions, observed and candidate ray geometry, each result includes
`sector_clock`:

- Shared native day and ayana; Earth rotation cycle, reference/local
  mean clock angles, local sidereal angle, observer latitude/longitude
  and fixed obliquity.
- Nirayaṇa sector ring sizes and every graha's mean phase, signed
  rotation count, nominal mean rate and period, sphuṭa longitude in the
  requested frame and nirayaṇa rāśi/nakṣatra/pāda.
- Auxiliary mean śīghrocca, lunar apsis, planetary mandocca and node phases.

The returned `diagnostics.phase_clock` includes each gate's mean rate,
exact phase origin/rate, observation width, necessary correction envelope,
work/status, before/after counts, deferred constraints and total surviving
days. The `ss.birth_workflow.phase_clock` logger emits a debug line per
gate and a summary at INFO. Use `geometry:true` to also return all
Sun/Moon rays, adjacent grahas and conditional Chapter VIII star directions.

## Validation on the existing synthetic fixture

Both strategies used the same 23 observations, same geometry, witness,
observer, tolerances, 5000 BCE–2026 CE inclusive Gregorian search domain
(2,566,194 days) and requested one-second refinement resolution.

| Metric | Original interval screen | Sector clock |
|---|---:|---:|
| Initial cells | 80,194 | 1 |
| True interval evaluations | 80,276 | 55 |
| Analytic gate work units | n/a | 681 |
| Phase days prior to true screen | 2,566,194 | 0.006944445 |
| Completed search | yes | yes |
| Confirmed candidate windows | 1 | 1 |
| Recovered representative (local mean Gregorian) | 1200 BCE Aug 19 04:37:00 | 1200 BCE Aug 19 04:37:00 |
| Candidate-window duration (s) | 29.004 | 28.125 |
| Original constraints satisfied | 23/23 | 23/23 |
| Max source arithmetic replay error (arcsec) | 2.05e-10 | 2.05e-10 |

Different valid interval partitions can leave slightly different conservative
boundary widths. The known synthetic target is enclosed in a confirmed interval
under both strategies. The clock excluded about 99.99999973% of the search
duration by necessary phase conditions before nonlinear verification. These work
counts are for the synthetic workflow, not an entire-engine performance claim
nor a comparison of equivalent unit costs.

Run the workflow regression tests with:

```bash
PYTHONPATH=optimized python -m unittest discover -s tests -p 'test_ss_birth*.py'
PYTHONPATH=optimized python -m unittest discover -s tests -p 'test_ss_sky_geometry.py'
PYTHONPATH=optimized python -m unittest discover -s tests -p 'test_ss_phase_clock.py'
```

New tests include signed rotations, exact rational wrap/tangent/zero-rate
cases, both ayana signs including triangular turning points, both jyā
witnesses, conservative correction limits on sampled forward states,
true forward-generated tropical and sector observations, zero-width
intervals, limited-work fallback, an impossible four-angle request,
repeated phase families and the existing 23-constraint replay.
Combined targeted regression: 49 tests passed.

## SS references and limitations

- SS Chapter I, 29–44 and 45–47: revolution and kalpa counts; native
  phase origins. Reused `optimized/native_model.py` and existing
  rational phase/source implementation, not new constants.
- SS Chapter II, mean/true stages and jyā tables: the native manda and
  śīghra epicycle operations; II.56–57 for latitude.
- SS Chapter III, 9–10: the selected native triangular ayana convention.
- SS Chapter VIII: source polar star catalogue; use the explicit
  coordinate interpretation and qualifications in
  [the three-shell geometry documentation](SKY_GEOMETRY_WORKFLOW_V1.md).
- For existing witness, source documents, editions and references, see
  [birth-workflow documentation](BIRTH_WORKFLOW_V1.md) and the
  [time-conversion documentation](BIRTH_TIME_CONVERSIONS_V1.md).

No new textual readings are claimed. Independent arithmetic replay does not
certify real-sky accuracy. A fixed obliquity does not by itself identify an
epoch. A stellar direction obtained from Sun/Moon geometry is a conditional
derived result, not a new independent observation. Finite sectors repeat,
and finite angular tolerances normally admit nonzero time intervals.
One-second numerical resolution does not establish one-second historical
accuracy. A unique window is conditional on the input, model, witness and
search domain; insufficient or incompatible observations return repeated
families or no match rather than an invented birth date. IANA historical
time labels retain the existing extrapolation caveats.
