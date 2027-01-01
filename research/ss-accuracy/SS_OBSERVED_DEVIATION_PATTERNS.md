# SS calculated versus observed eclipse deviations

## Result

For the 14 March 2025 observed lunar eclipse, the archived unmodified SS
calculation is approximately **37.43 minutes early at U1** and **96.42 minutes
early at U4**. The difference in residuals shows that an equal shift of both
calculated times cannot fix both. The SS umbral duration is approximately
**58.99 minutes shorter** than the observed duration. These figures are
conditional on the source nominal JD being comparable to the observer's UT
and source global-shadow contacts representing the visual shadow edge.

No new correction or constant has been applied. This is one eclipse with
unstated measurement uncertainty, not proof that this deviation is universal.

## Observed vs calculated: 14 March 2025

The [observer's report, page 1](https://alpo-astronomy.org/content/Eclipse/Reports/2026-08-28/ALPO_Lunar_Eclipse_Report_Robert_H_Hays_Jr_2025-03-14.pdf)
reports four telescope-observed contacts. Clock calibration, precise UT
realization, limb definition and numerical uncertainty are not supplied. The
values below compare to the SS calculation archived in
[SS_INDEPENDENT_ECLIPSE_READINGS.json](SS_INDEPENDENT_ECLIPSE_READINGS.json).
Stored Swiss values are model predictions, not measurements; they are shown
as an external reference only, not used to initialize the SS model.

| Contact | Observed UT | SS nominal UT-like | SS minus observed | Swiss minus observed |
|---|---|---|---:|---:|
| U1 | 05:09:15 | 04:31:49 | −37.43 min | +23.75 s |
| U2 | 06:26:05 | no seed | not computed | +1.52 s |
| U3 | 07:31:35 | no seed | not computed | −8.51 s |
| U4 | 08:47:50 | 07:11:24 | −96.42 min | +3.62 s |

The source's internal-contact solver returned `NO_SEED`, and explicitly says
this is **not global exclusion**. It cannot be converted into a zero residual
or a claim that the source globally forbids totality. The reported Swiss
differences are calculated from stored reference JDs; no Swiss run was
performed for this audit.

Compare outer-contact midpoint and duration, without identifying midpoint with
actual eclipse maximum or Sun–Moon opposition:

* Calculated minus observed midpoint: **−66.93 min**.
* Calculated minus observed U1–U4 duration: **−58.99 min**.
* Calculated minus observed half-duration: **−29.50 min**.

For this event and these endpoints alone, an artificial +66.93-minute shift
would center the two outer contacts, but still leave each about 29.50 minutes
from its observed counterpart, on opposite sides. This is a mathematical
diagnostic, not a proposed clock, phase, shadow or radius correction. The
duration difference can reflect lunar latitude, shadow size, relative motion,
the contact solver, or their interaction. The two contact residuals do not
uniquely identify any individual parameter.

## Second data source: 8 November 2022 crater crossings

[Teske's report](https://alpo-astronomy.org/content/Eclipse/Reports/2022-11-08/Crater_Timings_Teske.pdf)
contains 24 observed entries and seven exits alongside **Sky & Telescope**
predictions. The predicted and observed table entries were visually checked.
These are crater-shadow crossings, not whole-Moon U1–U4 and not SS predictions.

| Data | Count | S&T predicted minus observed: median | Range |
|---|---:|---:|---:|
| Crater entries | 24 | +0.5 s | −39 s to +30 s |
| Crater exits | 7 | +10 s | −54 s to +43 s |

The predictions are printed to minutes; the observer's clock, edge and
measurement uncertainties are not stated. The medians do not establish
subsecond accuracy. These observations could support a separately implemented
lunar-feature projection and shadow-crossing validation, but **must not** be
relabeled as 31 SS contact residuals.

## What observations can support next

1. Collect several independently observed eclipse contact datasets with
   specified clock and uncertainty; compare SS ingress, egress, midpoint and
   duration as separate residuals. Do not equate contact midpoint with phase.
2. Trace Sun–Moon phase at the same instants; compare against independent
   angular measurements when available. A shared shift in paired contacts
   motivates a phase/clock check but does not distinguish them.
3. Trace signed lunar latitude and node branch independently from multiple
   observations in a compatible frame. A duration or classification mismatch
   motivates checking latitude, relative motion and shadow geometry together;
   it does not uniquely assign an error to pāta or shadow size.
4. If an observation supplies a complete dated state, use the existing opt-in
   initializer, retain the Kali baseline and all SS constants, and predict
   later held-out eclipses. Propagate observation and clock uncertainty before
   recommending an empirical starting-state correction.
5. Correct a source implementation only when a reproducible SS or commentary
   rule demonstrates the defect. Do not fit an observation-derived constant
   or extrapolate this one eclipse's shifts as a universal rule.

## Reproduce

`python benchmarks/ss_observed_deviations.py > /tmp/ss-observed-deviations.json`

The [full computed rows](SS_OBSERVED_DEVIATION_PATTERNS.json) preserve the
signed residual convention (calculated minus observed), observed times and
source labels. Verification: the two valid 2025 residuals, null inner
contacts, −58.99-minute duration difference, 24 entries, seven exits and
individual 2022 sign checks passed. No new ephemeris or SS engine run was
performed.
