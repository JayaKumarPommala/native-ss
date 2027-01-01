# Targeted clock, lunar phase and pāta diagnostic

Status: **diagnostic completed; eclipse discrepancy unresolved**. No SS
constant, source epoch or production baseline is changed. No independent
observational initialization or new Swiss ephemeris calculation was performed.

## Reproducible four-event comparison

The script
`PYTHONPATH=optimized python benchmarks/ss_instrument_priority.py research/ss-accuracy/SS_LAHIRI_PHASE_ANOMALY_HOLDOUT.csv`
reads four rows from the existing 334-opposition model-to-model dataset. It
does not query Swiss, fit SS parameters or represent the rows as observations.

| Date | SS minus Swiss opposition, min | SS minus Swiss latitude at Swiss opposition, arcmin | SS local node-to-latitude sensitivity, arcmin/degree |
| --- | ---: | ---: | ---: |
| 2018-01-31 | +36.69 | −19.61 | −4.65 |
| 2018-07-27 | −103.61 | +16.22 | +4.69 |
| 2022-05-16 | +28.24 | +22.16 | +4.71 |
| 2022-11-08 | −53.11 | −19.43 | −4.71 |

The comparisons inherit the original report's UT-like nominal clock and
physical reference-plane assumptions; they are not independent measured
contacts. Sensitivities are local numerical probes with other inputs held fixed,
not proof the lunar node alone caused any latitude difference.

A common additive shift that minimizes the maximum absolute discrepancy in
these four model phase times is +33.46 minutes, leaving at least 70.15 minutes
maximum residual. This is a diagnostic bound for a *single constant offset*,
not an applied correction and not a bound on variable clock errors. It rules
out a uniform clock offset as a complete explanation for these four reported
model comparisons. The original phase audit documents an association between
residual and source lunar anomaly; that association does not prove the
mandocca, source law, initialization or historical interpretation incorrect.

## What the instruments can constrain

* [SS XIII.19–24, Burgess translation](https://indike.org/pramana/in.astro.siddhanta.early.suryasiddhanta.13)
  names means of determining time, including shadow instruments and the
  sinking bowl. These establish observational context, not a demonstrated
  fixed timestamp correction for the data above.
* [Burgess's notes on SS XIII](https://vishvasa.github.io/jyotiSham/observation/history/hindu/sUrya-siddhAntaH/sarva-prastutiH/13/)
  describe staff and wheel use for solar time and altitude; the notes draw
  on descriptions from Siddhānta Śiromaṇi. A site, instrument alignment,
  date, uncertainty and treatment of local apparent versus UT time are
  required before they can constrain a clock comparison.
* [Raṅganātha on SS II.57](https://indike.org/pramana/in.astro.siddhanta.early.suryasiddhanta!ranganatha.2.57)
  supplies the lunar latitude/node context. Signed latitude alone has two
  node branches; repeated independent positional observations can establish
  the change in latitude and resolve the branch. The existing initializer
  explicitly requires the branch and a common geocentric ecliptic frame.
* The [independent observation readiness audit](SS_INDEPENDENT_OBSERVATION_READINESS_AUDIT.md)
  records why eclipse photographs and predicted eclipse catalog positions
  are insufficient to initialize a complete independently measured state.

## Focused experiment and stop conditions

1. Obtain a dated instrument record with location, calibration and uncertainty.
   Reconstruct time from its documented SS-relevant shadow or clock procedure;
   preserve the separate civil/UTC conversion and uncertainty. Check against
   independently recorded timing, not a fitted eclipse phase.
2. Use independent timed Sun–Moon angular observations, including signed
   latitude at more than one time, to infer the permitted source node branch.
   Record observed frame and transformations. Reject or expose observations
   beyond the unchanged source latitude rule instead of silently clipping.
3. Initialize only the existing observation path, never the frozen Kali
   baseline. Preserve source apsis and constants; report that any unobserved
   state remains model-derived.
4. Trace phase, latitude and IV shadow geometry separately on eclipses excluded
   from anchor selection. Compare with independent eclipse images and Swiss
   model predictions, with clocks and geometric definitions explicit.
5. Promote a correction only when a reproducible source-supported
   implementation error is found. These data alone do not establish one.

Validation of this diagnostic: script executed on the existing CSV; four-event
values, the 70.149417-minute minimax bound and duplicate-date rejection were
checked. No eclipse engine test or new data reduction is claimed.
