# NASA-only 2026 lunar contact inversion and forward check

## Scope and source

This is a diagnostic use of [NASA's 2026 eclipse catalogue](https://eclipse.gsfc.nasa.gov/OH/OH2026.html) against the existing SS IV shadow construction and source motion. NASA's U1/U4 times are **catalogue predictions**, not direct observations or measurements. The catalogue provides the lunar contact values to the nearest minute. No observer locations, other external ephemerides, adjusted SS constants, or changes to the source baseline are used.

The experiment reuses `lunar_eclipse_anchor` and `lunar_shadow_series` / source-planar intersection routines. The inversion of a supplied contact duration is an engineering use of the existing SS IV.12–13 geometry; this is not a claim that the exact computer workflow is a historically attested commentary procedure. The source speed and disk dimensions are calculated by the existing model. We approximate the midpoint of NASA U1/U4 as opposition and treat local speed, shadow radius and latitude as constant for the chord calculation. Both source time and geometry have limits; NASA's midpoint and its greatest eclipse are not automatically the same physical quantity.

Reproduce using `PYTHONPATH=optimized python benchmarks/ss-nasa-lunar-inversion-2026.py`. The saved results are `NASA_LUNAR_INVERSE_2026.json`. No external ephemeris or network access is needed. `--debug` logs each tested branch. The first run retains continuous manda; the second uses the opt-in `UNVE_R94_DECLARED` jyā-manda path. Both have identical SS constants. NASA model predictions initialize an event-specific runtime state and are explicitly marked `EPHEMERIS_REFERENCE`; this must not be described as a measured observation.

## Inverting outer umbral contacts

With outer radius `R = (Moon diameter + umbra diameter)/2`, source relative speed `v`, and NASA half-duration `h = (U4−U1)/2`, the constant-speed source-plane construction gives `|latitude| = sqrt(R²−(v h)²)`. The input of U1/U4 alone determines a magnitude, **not the sign of latitude or the ascending/descending node branch**.

| NASA lunar event | NASA U1–U4 | SS radius sum | SS relative speed | Inferred `|latitude|` | SS inner radius | Approximate stage from this inverse |
| --- | --- | ---: | ---: | ---: | ---: | --- |
| March 3 | 09:50–13:17 UT | 57.61′ | 737.67′/day | **22.54′** | 25.31′ | Total possible |
| August 28 | 02:34–05:52 UT | 55.12′ | 704.19′/day | **26.34′** | 24.27′ | Partial only |

Values use the continuous baseline with sizes and speeds at each NASA contact midpoint. The August inversion is a **post-hoc diagnostic** using August's own catalogue contacts; it is not an independent prediction of those contacts. No numerical August latitude was used to initialize the March-to-August forward calculation.

Using the March outer contacts to infer the chord yields an approximate totality half-duration of 22.49 minutes, while NASA's listed U2/U3 imply 29.5 minutes. The simplification, source sizes/rate and midpoint assumption therefore leave a discrepancy even inside the March calibration event. U2/U3 were not used to infer the March state, although they come from the same NASA catalogue model and are not independent observations.

## March-initialized forward test

Use only March U1/U4, their midpoint, source dimensions/rate, and the explicit assumption that Moon−Sun longitude at the midpoint is 180°. Invert the SS jyā with **all four** latitude hemisphere/direction branches. The source revolution counts, disk constants and latitude maximum remain unchanged; the calculated mean-Moon and node differences are runtime **state initializations**, not historically authenticated constants. The March event is calibration, not an independent holdout.

| March candidate | August source U1–U4 | August source totality | NASA August U1–U4 | NASA August totality |
| --- | --- | --- | --- | --- |
| North/ascending or south/descending | 01:55:52–05:12:42 | None in sampled window | 02:34–05:52 | None |
| North/descending or south/ascending | 01:56:13–05:27:55 | 03:09:46–04:14:12 | 02:34–05:52 | None |

These are continuous-manda results. The jyā-manda variant is in the JSON and has the same qualitative split. Each candidate searches ±4 hours about its modeled opposition, samples every five minutes and refines the best interior totality-clearance bracket. The first group has a positive minimum clearance of about **+2.27′**; the second has a negative minimum of about **−5.85′**. This is a local sampled result, not a continuous global proof.

The first group conditionally avoids August's false total phase, but its U1 and U4 are about **38 and 39 minutes early** relative to the NASA catalogue. The other group retains a false total phase. Because the March contact times do not determine hemisphere or nodal direction, selecting the first group after inspecting August is retrospective model selection, not an independently validated resolution. Contact geometry alone does not fix the accumulated phase error.

In a source-model replay of the March calibration, the first branch group gives U1/U2/U3/U4 of approximately 09:46:28 / 11:07:00 / 11:52:30 / 13:12:52; NASA gives 09:50 / 11:04 / 12:03 / 13:17. The second group gives 09:53:53 / 11:14:26 / 11:59:54 / 13:20:17. These residuals show that the simple inverse is not an exact contact reconstruction, even for its input event.

## Status and verification

The experiment identifies a **conditional path** to the correct August partial-only classification without changing any constants, but does not uniquely identify a branch or resolve the contact times. Necessary next evidence would include source-compatible independent lunar direction/latitude or suitably calibrated observations, and a validated time-varying shadow/contact treatment. Do not treat NASA's rounded modelled contact times as measured initial conditions.

`tests/test_nasa_lunar_inverse_2026.py` verifies the inferred magnitude, all four branches, unchanged source counts, local totality clearance, and that altering August catalogue contacts does not alter the March initialization or its propagated source results. Existing baseline paths remain untouched.
