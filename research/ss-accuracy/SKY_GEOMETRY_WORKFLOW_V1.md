# SS-SKY-GEOMETRY-01 — geometry-first birth workflow

The optional geometry layer uses concentric angular shells centered on Earth:
Earth (normalized radius 1), grahas (radius 2), stellar sphere (radius 3).
These radii are illustrative, not SS physical distance estimates or physical
planetary orbits. The native numerical engine and baseline are unchanged.

## Workflow

1. Collect observed graha longitudes or rāśi/nakṣatra/pāda sectors and any
   signed ecliptic latitudes, with their uncertainty. Never invent positions
   or latitude observations for missing bodies.
2. Establish circular longitude order and immediate preceding/following
   grahas, signed relative longitude, uncertainty bands and angular center
   separation if both latitudes are known. A wrapped ring correctly treats
   359° and 3° as neighbors. Overlapping observation bands flag uncertain
   center ordering. Different frames remain separate until an ayana is known.
3. Extend Earth-centered direction rays through all three shells:
   `u = (cos(beta) cos(lambda), cos(beta) sin(lambda), sin(beta))`,
   `p_i = R_i u`. A longitude-only observation identifies a meridian/fan,
   not a complete 3D ray. The flat longitude-plane intersections are
   distinguished from true shell intersections. Native SS Sun latitude is
   zero; unknown Moon latitude remains a range of −4.5° through +4.5°
   (SS II.56–57; source lunar latitude constant 270 arcminutes). Nodes are
   directions, not physical discs.
4. Use the Sun–Moon longitude difference to derive possible tithi and karaṇa
   sectors. Project their directions onto the stellar sphere. Nirayana
   longitudes locate nakṣatra sectors directly; tropical inputs with an
   unknown epoch retain the SS libration envelope ±27°. These projected
   sectors do not identify individual stars.
5. For the SS VIII received polar catalogue (28 junction stars + 7 other
   records), reconstruct the model stellar directions on the declination
   circle. For a source polar longitude D, signed polar latitude V,
   obliquity eps and declared/candidate ayana A:
   - Let L = D + A be the tropical longitude of the ecliptic intersection.
   - Rotate the ecliptic point (L,0) into the equatorial frame to obtain
     right ascension alpha and declination delta0.
   - The star has right ascension alpha and declination delta = delta0 + V.
     Flag invalid declinations rather than normalizing them into another star.
   - Rotate its equatorial vector back into the ecliptic frame; for nirayana
     shell coordinates use the same frame conversion as the ray.
   - Compare true angular direction using atan2(norm(u cross v), u dot v).
   This is a spherical interpretation of the received dhruvaka/vikṣepa,
   not a substitution of modern ecliptic star measurements, authenticated
   identities or independent observational accuracy. It uses the existing
   SS catalogue and declared ayana/obliquity; the rotations are ordinary
   geometry. Apparent source positions are not physical absolute distances.
6. Before dates are determined, bound possible nearest stars rather than
   select one using an assumed ayana. Partition the entire [-27°,27°] ayana
   interval into closed 1° cells. For each cell the pointwise spherical
   distance error is bounded by the input longitude and latitude widths
   plus the cell half-width multiplied by sec(eps)+1 (plus 1 for a nirayana
   ray rotated to tropical). This follows from the derivative of right
   ascension along the ecliptic and the triangle inequality. Compare each
   star's lower bound with the smallest available upper bound in that cell.
   Retain candidates that could be nearest, including unresolved polar
   geometry when appropriate. The bounds are conservative enclosures,
   not probabilities or measured errors. If an ayana is explicitly
   supplied, the reconstruction can return all 35 projected directions
   and nearest center-ray stars; uncertainty in the ray remains explicit.
7. In birth search, derive necessary relative-longitude bands from adjacent
   known bodies and the Sun–Moon pair. A difference of two observed angles
   has width equal to the sum of the two uncertainty widths. Both angles
   must be in the same frame; common ayana cancels. The existing bounded
   interval engine can reject a cell using these derived relationships.
   They cannot certify a cell, replace an input constraint or contribute to
   the residual score. Inputs retain their original tolerances. This is
   geometric prefiltering, not an independent new observation.
8. For each candidate surviving the original constraints, recompute all
   nine graha positions through the existing source replay, generate their
   actual model neighbors and three-shell directions, project the 35-star
   layer at the candidate ayana, and return Sun/Moon star candidates.
   The known site latitude/longitude orient the local horizon; geographic
   coordinates do not equal celestial ecliptic latitude/longitude. No
   topocentric parallax/refraction or apparent solar time is inferred.

## JSON API

Use the **date-free geometry-only** operation:

```json
{
  "mode": "sky_geometry",
  "profile": "SS_SKY_GEOMETRY_V1",
  "zodiac": "tropical",
  "constraints": [
    {"kind":"longitude","body":"Sun","longitude_deg":124,"tolerance_deg":0.035},
    {"kind":"longitude","body":"Moon","longitude_deg":3,"tolerance_deg":0.035},
    {"kind":"longitude","body":"Jupiter","longitude_deg":359,"tolerance_deg":0.05},
    {"kind":"longitude","body":"Saturn","longitude_deg":40,"tolerance_deg":0.05}
  ],
  "geometry": {"nearest_count":3}
}
```

See [runnable generic example](../../examples/sky_geometry_observations.json).
Geometry-only mode also accepts rāśi, nakṣatra/pāda and ecliptic-latitude
observations, and optional caller-supplied `obliquity_deg` and `ayana_deg`.
If obliquity is omitted, SS tabular interpolation derives 24°; the older
continuous interpretation (23.9751819°) is available as `obliquity_mode: "SS_CONTINUOUS"`.
An explicit legacy angle is preserved. See [geometry and frame audit](GEOMETRY_FRAME_AUDIT_V1.md).
If ayana is omitted, no birth date/sign is assumed. No geographical location
or historical date range is required. Missing coordinates remain unknown.

To add the geometry-first stage to any existing `birth_workflow` request,
add one field:

```json
{"geometry":{"nearest_count":3}}
```

The [full 23-constraint synthetic birth example with geometry](../../examples/birth_workflow_geometry.json)
runs the original search with the opt-in prefilter. Existing production
requests without geometry retain the original explicit-angle computation.
Opt in to `"geometry":{"nearest_count":3,"source_trace":true}` for
source kakṣā before search and per-candidate śīghra/projection traces.
With geometry enabled, `observed_geometry` describes the pre-search rays,
relative constraints, conditional star layer, adjacent grahas and possible
sectors; `results[i].sky_geometry` describes the model candidate.
`diagnostics.geometry_prefilter` reports derived checks and rejected intervals.
Known caller-supplied star constraints are still evaluated by the original
workflow; their declarations are separate from the SS catalogue.

## Validation

- Unit vectors pass through all three normalized shell intersections.
- Round trip of reconstructed SS polar star coordinates reproduces the source
  ecliptic-intersection RA and signed declination difference for tested branches.
- Conservative possible-nearest envelopes contain independently sampled nearest
  catalogue stars across the whole ayana and lunar latitude envelope.
- Longitude wrap, overlapping uncertainty, mixed frames, sectors, missing
  planets, explicit ayana and invalid requests tested.
- Geometry enabled/disabled produces identical candidate timestamp and grahas
  for the existing 23-constraint synthetic fixture. All 23 original checks
  remain; derived relationships are not counted as independent observations.
- Inconsistent geometry does not invent a date. In the generic four-graha
  case both strict sign-branch searches still report no match, with geometry
  available for inspection.
- The previous strict SS numerical engine, baseline, source tables and
  planetary constants are not changed.

```sh
python optimized/solver_v4.py --input examples/sky_geometry_observations.json --output /tmp/sky-geometry.json
python optimized/solver_v4.py --input examples/birth_workflow_geometry.json --output /tmp/birth-geometry.json
PYTHONPATH=optimized python -m unittest discover -s tests -p 'test_ss_sky_geometry.py' -v
```

## References

- SS II.56–57, III.9–10, VIII.1–12 and VIII.20–21 in the
  [Sūrya Siddhānta Sanskrit text](https://gretil.sub.uni-goettingen.de/gretil/corpustei/transformations/html/sa_sUryasiddhAnta.htm).
- SS VIII.1 commentary on polar coordinates, discussion and Fig. 30 in
  [Burgess, Translation of the Sūrya Siddhānta](https://classicalastrologer.com/wp-content/uploads/2018/04/surya_siddhanta_english.pdf#page=255).
- [Bāpu Deva Śāstri, Sūrya Siddhānta, VIII.1 note](https://sushmajee.com/ms-ppp/text/soorya-siddhaant.pdf#page=67).
- Existing [birth workflow](BIRTH_WORKFLOW_V1.md) and
  [historical calendar conventions](BIRTH_TIME_CONVERSIONS_V1.md).

The reconstructed stellar layer is deliberately a source-model representation;
no modern catalogue, new fitted constants, historical birth prior, or
manufactured star observation is introduced.
