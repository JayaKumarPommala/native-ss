# SS reference plane and historical clock: observation feasibility audit

Status: **partially reconciled definitions, eclipse discrepancies unresolved**. No SS constant or core baseline was changed, Swiss is a reference rather than SS initialization, and no offset is promoted as a correction.

## Text and interpretation

[Burgess's SS XIII.10–13 translation](https://indike.org/pramana/in.astro.siddhanta.early.suryasiddhanta.13.13) describes the oblique circle through the solstitial points, the Sun on it, and lunar/planetary deviations linked to their nodes. [SS II.56–58](https://indike.org/pramana/in.astro.siddhanta.early.suryasiddhanta.2.56-58) describes Moon–node longitude and lunar latitude. This establishes an ecliptic-like conceptual reference plane; it does **not** establish its precise physical orientation, epoch or equivalence to a Swiss ecliptic. Declination is relative to an equator, whereas vikṣepa is relative to the stated orbital/zodiacal reference; substituting SS's obliquity as though it were by itself the whole ecliptic-to-ecliptic transformation is not justified.

[SS I.60–67 and Burgess's commentary](https://indike.org/pramana/in.astro.siddhanta.early.suryasiddhanta.1) address local longitude/time and I.63–65 uses a total lunar eclipse's immersion or emergence to infer a longitude difference. A single contact may be consistent with several effects: local time convention, assumed meridian, clock realization and model error. It is not a direct measurement of all these separately. The repository's `R94_NOMINAL_JD` epoch already contains one 75°46′ longitude term; this alone does not certify a historical UTC/UT1 conversion. As in the preceding audit, Swiss TT–UT is computed by Swiss and is not applied again to its UT input.

## Observed 2025 contacts: can one clock correction work?

The independently completed [Hays 2025 observing form](https://alpo-astronomy.org/content/Eclipse/Reports/2026-08-28/ALPO_Lunar_Eclipse_Report_Robert_H_Hays_Jr_2025-03-14.pdf) records U1 05:09:15, U2 06:26:05, U3 07:31:35 and U4 08:47:50 UT. The form does not quantify visual shadow-edge, observation-method, or clock uncertainty; its printed seconds are not an uncertainty estimate.

The table compares the observed times with the existing SS IV-window reconstruction using jyā witnesses, treating nominal JD as UT-like **only as a test hypothesis**. A positive shift would move the calculated time later; these are diagnostic numbers, not applied corrections.

| Source daily-motion option | Shift to align U1 | Shift to align U4 | SS U1–U4 duration minus observed duration |
|---|---:|---:|---:|
|Derivative of source position|+37.43 min|+96.42 min|−58.99 min|
|SS II.47–49 option|+37.36 min|+96.48 min|−59.12 min|

A **single constant clock translation cannot exactly align both contacts**. Since translation does not change duration, the least possible worst-case residual when treating the two reported times as exact numbers is 29.50 minutes (29.56 for II.47–49). This number is a mathematical consistency threshold, **not** an estimated observation uncertainty. If each contact instead had a separately justified ± bound, the included interval test would check whether a common offset is feasible; no such bounds were reported here. The sampled source window detects no U2 or U3 for either motion mode; shifting that same modeled window cannot create inner contacts. The window's finite sampling remains a limitation.

This finding excludes only a uniform-clock-only explanation for this particular model and observation under the stated assumptions. It does not identify which of lunar latitude, phase, shadow geometry, visual timing or physical reference plane causes the disagreement.

## Plane controls and independent astrometry

The companion code obtains Swiss geocentric ecliptic coordinates both at mean ecliptic/equinox of date and at J2000, with nutation disabled, for one sample (Jan 1 + 80 days) in each stated year. These are *Swiss-versus-Swiss frame controls*, not proposed SS frame definitions. At the 1500 sample the Swiss Sun's ecliptic latitude is about +0.006′ in the date plane and +0.806′ in the J2000 plane; the Moon's J2000-minus-date latitude is about +2.23′. At the 2026 sample that Moon difference is about −0.15′. This illustrates that changing the plane is not merely changing a longitude zero. Neither test identifies the physical SS plane.

For an independent reference, [Zuluaga et al. (2020), Appendix A](https://doi.org/10.1093/mnras/stz3531) derive the Moon centre from multi-site lunar-eclipse images for 2019-01-21. Their reported J2000 equatorial centre is RA 8.16674 h and declination +20.43615°. At 04:41:38.09 UT the configured Swiss apparent J2000 calculation differs by approximately +7.95 arcseconds of RA coordinate (not angular separation on the sky) and −3.91 arcseconds of declination. This is an image-derived fit, not a directly measured node; the paper does not give a complete covariance for that Moon-centre fit and apparent-place conventions must still be checked. The numbers therefore do not certify either SS or Swiss to that precision. No Vedic-star identity mapping is used.

The [2026 Orwell observing report](https://www.oasi.org.uk/archive/observations/20260828_LE/20260828_LE.php) independently describes partiality; the preceding node/clock audit records the mismatch with the SS screen at the approximate image time. That approximate time does not establish a precise contact residual.

## Verified implementation fix

The earlier diagnostic `benchmarks/reconcile_node_clock.py` used the first CSV row for the 2025 observation after filtering four dates. If input rows were reordered, this could compare Hays's 2025 contact times with the wrong eclipse. It now requires exactly one of each target date, sorts the events and selects the 2025 event by its date. Duplicate/missing events are rejected. This is a **diagnostic-harness fix**, not a fix to the eclipse engine or its physical discrepancy. Reversing all 1,277 input events reproduced the original ordered-input output exactly with the corrected code; tests cover unordered and duplicate events.

## Reproduction

Swiss Ephemeris 2.10.03 and external ephemeris data are specified with checksums in `SS_KALI_MANDA_CENTURY_WINDOWS.md`. Run from the repository root:

```sh
PYTHONPATH=optimized python benchmarks/historical_plane_clock_audit.py \
 --library /path/libswisseph.so --ephe-dir /path/ephe \
 --events research/ss-accuracy/SS_LUNAR_ECLIPSES_1500_2026.csv \
 --output /tmp/plane-clock.json --log /tmp/plane-clock.log --debug
PYTHONPATH=optimized python -m unittest discover -s tests -p 'test_historical_plane_clock_audit.py'
PYTHONPATH=optimized python -m unittest discover -s tests -p 'test_node_clock_reconcile.py'
```

The companion JSON retains all seven plane-control samples, both motion modes, clock feasibility outputs and the 2019 image-fit comparison. The source and observation reports linked above should be checked directly before stronger physical or historical claims are made.
