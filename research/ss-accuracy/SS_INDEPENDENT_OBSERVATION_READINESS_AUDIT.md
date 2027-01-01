# Independent eclipse observation readiness audit

Status: BLOCKED — no complete independent observation anchor identified in this audit.
This is an evidence audit, not a new engine run, calibrated model or eclipse validation.

## Goal and scope

Use measured Sun–Moon observations to initialize the existing SS observational
workflow; propagate unchanged SS rates and constants; assess held-out eclipses
against independent records and Swiss as an external calculated reference.
The Kali baseline and production engine are not modified.

## Sources located

| Source | Evidence | Suitable for initialization? |
| --- | --- | --- |
| [Prairie View A&M Solar Observatory](https://www.pvamu.edu/pvso/cosmic-corner/total-lunar-eclipse-1/) | Telescope images of the 16 May 2022 eclipse, including images identified as 03:30:13 and 04:13:24 UT during totality; additional November images are timestamped. | No complete geocentric Sun–Moon longitude difference, signed ecliptic latitude, node direction, frame or measurement uncertainty is provided with these images. They may serve as qualitative holdout observations after provenance and image times are checked. |
| [ESA 27 July 2018 eclipse report](https://www.esa.int/About_Us/ESAC/Lunar_eclipse_27_July_2018) | Documentary record of the total eclipse. | No complete angular state for the initializer was established here. |
| [NASA lunar laser ranging data overview](https://www.earthdata.nasa.gov/data/space-geodesy-techniques/slr/lunar-laser-ranging-data) | Describes independent lunar range measurements. | A range measurement alone does not determine the initializer's angular state. Reduction would need station/time metadata, angular information and a transparent observation model. |
| [EclipseWise 27 July 2018](https://www.eclipsewise.com/lunar/LEprime/2001-2100/LE2018Jul27Tprime.html) | Lists geocentric coordinates and contacts. It identifies the values as JPL DE430 predictions. | No: these are computed ephemeris predictions, not independent measured angular inputs. |

The Prairie View report also states eclipse contact times, but its description
does not establish independent timing methods or uncertainties for every listed
contact. They must not be represented as precisely measured contacts solely
because the page includes telescope observations.

## Initializer requirements and limitations

In `optimized/ss_accuracy/observational_intersections.py`, `_initialize`
requires `jd_nominal_ut`, `moon_minus_sun_deg`, `moon_latitude_arcmin`,
`latitude_direction`, `source`, and `input_kind`. The declared input must
refer to a common geocentric ecliptic frame; source clock conversion requires
justification. The initializer derives Moon and node offsets while retaining the
source solar state and lunar apsis. It rejects latitude magnitudes above 270
arcminutes as incompatible with this source model. A caller-provided
`MEASURED` label does not authenticate provenance or supply uncertainty.
Branch direction cannot be inferred uniquely from latitude alone.

Neither a total-eclipse photograph nor a single lunar range measurement
provides all of these fields. Do not fill the missing fields with Swiss or
DE430 while presenting the result as independently observation-initialized.

## Existing unresolved evidence

The [334-opposition phase audit](SS_LAHIRI_PHASE_ANOMALY_HOLDOUT.md) reports
an anomaly-related SS–Swiss phase residual, and a source-minus-Swiss mean-node
difference under its assumed frame and clock. This is a diagnostic association,
not a uniquely identified defect. The
[finite acceptance audit](SS_LAHIRI_ECLIPSE_ACCEPTANCE.md) reports that the
tested source calculation remains inconsistent with the 2018 observed total
eclipse under its stated assumptions. It is not a full contact certification.

## Completion gate

1. Acquire an independent dated measurement set containing both angular
   quantities, node-branch evidence, frame, timing and uncertainty; or derive
   them reproducibly from sufficiently documented independent observations.
2. Preserve raw data, reduction method, assumptions, uncertainty and provenance.
3. Initialize before the selected eclipse holdout period; never use holdout
   events to select the anchor or tune constants.
4. Compare uninitialized and initialized SS runs, stage by stage, against
   independent observed eclipse states and Swiss computed reference values.
5. Promote a code correction only if a source-backed implementation error is
   independently reproducible. Otherwise report the remaining discrepancy.

No initialization, Swiss rerun, eclipse fix, or test pass is asserted in this
audit. The observational workflow and baseline remain unchanged.
