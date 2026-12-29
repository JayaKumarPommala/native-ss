# Independent lunar observations and 2026 contact audit

## Evidence and its limits

[Prairie View A&M Solar Observatory's observing report](https://www.pvamu.edu/pvso/cosmic-corner/total-lunar-eclipse-1/) describes the August 28 partial lunar eclipse and provides timestamped images. Its 02:37 UT image is described as showing the umbra, shortly after the start of the partial phase. The 04:40 UT image belongs to the subsequent partial phase. The reported times have no stated clock-calibration or exposure uncertainty; the optical edge of Earth's shadow is diffuse. We use the reported stages as qualitative checks, not exact metrological contacts.

The same page prints first umbral contact at 02:33:48 UT and last contact at 05:51:55 UT. These match [NASA's 2026 eclipse circumstances](https://eclipse.gsfc.nasa.gov/LEplot/LEplot2001/LE2026Aug28P.pdf) and the report does not identify them as independent timed measurements. They must not be promoted to independently measured contacts. The report says maximum was clouded. It does not provide a calibrated geocentric Moon–Sun elongation, lunar latitude, shadow size or measurement covariance. Photographic stages cannot uniquely supply those numerical quantities.

Earlier independent March and August photographs and the failed January reference holdouts remain recorded in `LUNAR_PHOTOGRAPHIC_HOLDOUT_2026.md`. Neither the observing site's coordinates nor local viewing geometry is used in the calculation here.

## Reproducible test

Run `PYTHONPATH=optimized python benchmarks/ss-lunar-contact-audit-2026.py`. The output is saved as `2026_lunar_contact_photo_audit.json`. It uses the existing SS IV source-plane model, its jyā interpolation and its source disk sizes, with no modified revolution counts or maximum latitude. It brackets model umbral contact roots in 5-minute increments between 00:00 and 08:00 UT; a tangent without a sign change could be missed. These roots are **calculated model intersections**, not observed contacts. Model UT here is the existing nominal Julian-date axis; precision beyond seconds is not claimed.

| August 28, 2026 | Kali initialization | Jan 5 Swiss reference initialization | Observatory report |
| --- | --- | --- | --- |
| 02:37 UT | Total umbral overlap | Partial overlap | Partial, umbra visible |
| 04:40 UT | Partial overlap | No umbral overlap | Partial |
| Calculated umbral ingress | 01:30:44 UT | Before the 00:00 scan window | Exact contact not independently timed in source |
| Calculated umbral egress | 05:14:49 UT | 02:41:39 UT | Exact contact not independently timed in source |

The 02:37 image is cloud-affected and no uncertainty is given; these stage checks are not precision estimates. The January anchor is a Swiss-computed state, expressly **not a measurement**, and its result is a sensitivity test, not independent calibration. It agrees at 02:37 but fails by 04:40; the Kali run fails at 02:37 and passes at 04:40. Neither is validated by the pair. NASA's calculated times remain useful external comparisons but do not transform the source's second-level labels into measured observations.

## What remains unresolved

The March and September 2026 solar false positives cannot be settled from these two lunar images: the tests are different eclipse geometries, and a geocentric lunar shadow intersection alone cannot establish a global solar eclipse. The current tests show a phase and/or geometry discrepancy, but cannot uniquely apportion it to pāta, mandocca, relative longitude, lunar latitude or shadow size. They do not establish that adjusting a particular SS reading will fix the problem. No source constants have been changed.

To initialize independently and validate forward, obtain calibrated, time-stamped measurements with uncertainties for relative Moon–Sun direction and lunar ecliptic latitude (or a sufficiently constrained series of eclipse contact and shadow geometry measurements), with enough information to select the nodal branch. Separate calibration events from later holdout events. Until then, do not label a model-based phase offset as a measured correction or declare the 2026 discrepancies resolved.
