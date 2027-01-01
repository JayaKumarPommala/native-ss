# 2019 image-derived Moon: partial-input eclipse control

**Status: conditional experiment only.** This is not a complete measured
Sun–Moon initialization, an independently validated solution, or a new Swiss
ephemeris calculation. SS rates, constants, Kali-origin baseline and production
engine remain unchanged. No error was verified and no fix was promoted.

## Input and qualification

[Zuluaga et al., appendix A](https://doi.org/10.1093/mnras/stz3531)
report geocentric lunar center RA 8.16674 h and declination +20.43615°
derived from multiple images of the 21 January 2019 lunar eclipse. The paper
describes order-of-arcsecond angular precision in general but does not supply
a complete event-specific covariance for this center. The prior independent
observation register uses 04:41:38.09 UT for the impact flash; the paper
describes approximately 04:41:37 UT. This distinction, frame and clock
mapping remain uncertainty sources.

A *trial coordinate projection* rotates the reported equatorial coordinate
by the SS 1397/3438 obliquity sine in a J2000 equatorial frame, yielding
−7.1961 arcmin latitude. This is a modern coordinate transformation used to
construct a numerical diagnostic, not an additional historical SS formula.
The J2000 physical ecliptic/SS plane relationship, precession, nutation, and
apparent-coordinate convention have not been authenticated. This value must
not be described as an independently measured SS-plane latitude.

The observed Sun–Moon longitude difference and node branch are not supplied
by that record. Three **hypothetical** phases (179.5°, 180°, −179.5°) and
both branches were therefore tested; the selected 0.5° steps are probes,
not an uncertainty interval. All inputs are deliberately tagged
`SYNTHETIC`, and the source Sun and lunar mandocca remain model-derived.
The nominal SS JD is treated as UT-like only for this control. The source
initializer uses the trial latitude and hypothetical relative phase; it does
not use the observed absolute Moon longitude as an independently constrained
source-frame longitude.

For context only, [NASA's 2019 eclipse sheet](https://eclipse.gsfc.nasa.gov/LEplot/LEplot2001/LE2019Jan21T.pdf)
places modeled ecliptic opposition at 05:16:03 UT, about 34 minutes after the
image time. A phase of exactly 180° at the image is therefore a deliberate
counterfactual, not a measured opposition. No NASA or Swiss value was supplied
to any initializer, nor was an outcome used to choose a phase or branch.

## Later eclipse comparison

Four four-day windows were selected using known eclipse dates, so this is
not a blind search for missed eclipses. The existing source workflow finds its
opposition and samples a bounded minimum of its planar shadow model. The
following illustrates the 180° hypothesis; **both branches and all three
phase hypotheses produced the same broad categories for these four windows**.

| Event | Source bounded classification | Independent observation | SS minus stored Swiss modeled opposition |
|---|---|---|---:|
| 2022-05-16 | Total overlap | Total eclipse images | −49.70 min |
| 2022-11-08 | Total overlap | Total eclipse images/crater measurements | −131.81 min |
| 2025-03-14 | Partial or contained overlap | Reported total eclipse | −148.52 min |
| 2026-08-28 | Total overlap | Reported partial eclipse | −133.91 min |

Observed evidence: [Prairie View A&M 2022 photographs](https://www.pvamu.edu/pvso/cosmic-corner/total-lunar-eclipse-1/),
[Hays 2025 report](https://alpo-astronomy.org/content/Eclipse/Reports/2026-08-28/ALPO_Lunar_Eclipse_Report_Robert_H_Hays_Jr_2025-03-14.pdf)
and [Orwell Astronomical Society 2026 photographs](https://www.oasi.org.uk/archive/observations/20260828_LE/20260828_LE.php).
The visual-contact record does not give a complete timing uncertainty, and
the 2026 page distinguishes handbook-predicted contact times from
observations. The source `PARTIAL_OR_CONTAINED_OVERLAP` category is not
always equivalent to partial; for this run the shadow is wider than the
Moon and the inner margin is positive. No visual contact is compared to an
opposition time.

Swiss modeled opposition JDs and eclipse labels were read from the existing
[334-event CSV](SS_LAHIRI_PHASE_ANOMALY_HOLDOUT.csv); Swiss was not installed
or executed in this environment. Clock and physical-plane equivalence remain
assumptions. Source and Swiss opposition residuals are not independently
measured contact errors.

## Phase sensitivity

For either node branch, the same windows under 179.5°, 180°, −179.5°
respectively produce the following SS-minus-stored-Swiss opposition offsets:

| Event | 179.5° | 180° | −179.5° |
|---|---:|---:|---:|
| 2022-05-16 | +4.52 min | −49.70 min | −103.91 min |
| 2022-11-08 | −77.06 min | −131.81 min | −186.55 min |
| 2025-03-14 | −93.62 min | −148.52 min | −203.41 min |
| 2026-08-28 | −79.29 min | −133.91 min | −188.52 min |

A 0.5° assumption moves the timing about 54–55 minutes. The favorable
May 2022 value in one probe is not an independently verified calibration and
was not selected for the engine. The two branch hypotheses alter predicted
latitude but do not alter source opposition time. The four selected type
outcomes are not repaired by these six hypothetical anchor states. This does
not prove that a complete observation-derived anchor cannot work.

## Reproduction and verification

Run from repository root:
`PYTHONPATH=optimized python benchmarks/ss_2019_partial_image_control.py > /tmp/ss-2019-control.json`.
Pass `--debug` to emit the existing diagnostic logging to stderr. See
[raw results](SS_2019_PARTIAL_IMAGE_CONTROL.json).
The six combinations and 24 windows were executed; input provenance labels,
event counts and classifications were checked. Existing
`test_observed_intersections.py` (11 tests) and
`test_ss_observation_holdout.py` (3 tests) passed against retrieved source
and fixtures. These checks do not certify the physical frame or observations.

The remaining requirement is an independently sourced, same-time solar
measurement or a transparently bounded observational reduction, and a
justified common ecliptic plane and node direction. Once available, initialize
with observed inputs and independently predict later eclipses, propagating
uncertainties. Do not promote a hypothesis from this table.
