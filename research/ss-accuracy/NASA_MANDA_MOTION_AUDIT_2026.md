# SS mean motion, manda and totality: 2026 trace

## Status

The alternating phase errors and March totality shortfall remain **open**. This audit makes two additional source-based checks:

1. It reconstructs the change in source Sun–Moon relative-longitude residual between each successive NASA phase from **SS mean motion, lunar manda and solar manda**. The parts reproduce the source residual change; NASA does not provide a unique mean/manda decomposition, so this is not proof that one source component is erroneous.
2. It independently compares the engine's centered derivative of corrected longitude with the existing implementation of the **SS II.47–49 tabular daily-motion procedure**. Applying those alternative source speeds to SS IV.1–5 disk arithmetic at the March reference instant changes the fixed-state totality estimate by only about **2.2 seconds**, much less than the roughly seven-minute contact-duration difference. This does not establish that either motion interpretation is definitively correct, or modify the baseline.

The NASA reference consists of **predicted** 2026 Sky Events Calendar event times rounded to minutes, not measured phase contacts. The source state is initialized using NASA's calculated March geocentric geometry; March is a replay, not an independent validation of Kali 0. NASA and SS planes, time axes, and contact geometries need not be identical. No source revolution count, constant, epoch or baseline is changed; no observer location or external ephemeris software is used.

## Source and commentary

[SS II.47–49](https://indike.org/pramana/in.astro.siddhanta.early.suryasiddhanta.2) describes correction of daily motion using tabular sine differences; II.47 subtracts the lunar apsis's daily motion before deriving the lunar correction. [Raṅganātha's commentary on II.47](https://indike.org/pramana/in.astro.siddhanta.early.suryasiddhanta!ranganatha.2.47) explicitly discusses that subtraction and applying the resulting correction to the Moon's mean motion. [SS IV.1–5 and IV.12–15, with Burgess's translation](https://indike.org/pramana/in.astro.siddhanta.early.suryasiddhanta.4) connect true daily motions to apparent disk sizes and the eclipse-contact calculation. These electronic texts and commentaries are used as readings; no independent manuscript collation is claimed.

## 1. Trace alternating relative-phase errors

At each NASA-predicted new or full Moon, evaluate the source `(true Moon − true Sun − target)` with target 0° or 180°. Between successive NASA phases, each separated by half a cycle, the change in source residual is reconstructed from:

* source mean relative motion during that interval, less 180°;
* the change in source lunar manda;
* minus the change in source solar manda.

All three entries below are source angular changes, in degrees. NASA supplies the two comparison event times, not separate reference values for the three components. UTC times are minute-rounded; the source/numerical residuals are not measured angular observations.

| NASA phase interval, 2026 | Mean minus 180° | Lunar manda change | Minus solar manda change | Net residual change |
|---|---:|---:|---:|---:|
| May 16 new → May 31 full | −2.8616° | +3.4551° | +0.4112° | +60.28′ |
| May 31 full → June 15 new | −0.1103° | −1.5237° | +0.4975° | −68.19′ |
| June 15 new → June 29 full | +1.3628° | −0.8615° | +0.5527° | +63.24′ |
| June 29 full → July 14 new | −4.3685° | +2.8246° | +0.5481° | −59.75′ |

The source mean and manda changes are individually much larger than their resultant, and their balance changes from interval to interval. The sign alternation is therefore not described by a single epoch or uniform time shift. It does **not** follow that the lunar manda formula alone caused the mismatch: the reference does not supply its own independent mean or manda components, and event times, ecliptic planes and the source time convention also matter. All 12 intervals are preserved in `NASA_MANDA_MOTION_TRACE_2026.json` with full precision and logger output.

## 2. Check true daily motion and March totality

The existing eclipse pipeline computes true daily motion from a centered difference of corrected source longitude. The alternative II.47–49 calculation below uses the same source jyā witness, epicycle, current mean and apsis states, and revolution rates. For the Moon it subtracts the lunar mandocca rate before deriving the correction and applies that correction to mean lunar motion, following the existing source module and commentary reading. These are two source-scoped methods, not a silent replacement of the model.

At the March 3 NASA-predicted greatest-eclipse instant:

| Source quantity | Centered longitude derivative | SS II.47–49 tabular reading | Difference |
|---|---:|---:|---:|
| Sun motion | 60.30262′/day | 60.32755′/day | +0.02492′/day |
| Moon motion | 797.28303′/day | 797.32375′/day | +0.04073′/day |
| Fixed-state source totality chord | 52.0018 min | 51.9650 min | −2.21 s |

The chord values are diagnostic fixed-speed/fixed-latitude calculations with source disk radii, not the full iterated contact calculation. In the prior full source trace, March totality was **51m 16s**, against NASA's predicted **58m 19s**. Thus, under this specific source reading and reference state, choosing the tabular daily-motion reading alone does not close the gap. It would be unsound to call the derivative an implementation error solely because it differs from the traditional tabular approximation.

Across the 13 sampled phase instants, the traditional-minus-derivative lunar daily motion ranges from about −0.356′/day to +0.364′/day; this comparison does not certify accuracy between samples or at jyā table boundaries. At the NASA August maximum instant both source speed readings produce no totality in the fixed-chord screen. This is a local screen, not proof that an entire event contains no total phase.

## Remaining limitations and controls

* The source disk size differences from NASA remain a plausible contributor to the March duration shortfall; the prior report documents their nearly canceling outer-contact and reinforcing inner-contact effects. No NASA disk size has been substituted into SS.
* Node and lunar latitude continue to affect eclipse overlap and are retained in the source state. A node-only change does not alter the current engine's Sun–Moon phase root. The previous 14-crossing audit describes their separate reference-plane caveats.
* The source `R94_NOMINAL_JD` to UT-like mapping remains a convention rather than a historically authenticated time conversion. SS II.46's conditional time interpretation does not reconcile the sampled results and has not been installed as a conversion.
* The new II.47–49 tabular check is cross-checked against the existing independent `planet_rules.planet_trace` function for uninitialized source states, and phase-component sums are checked against direct source longitude residuals. This establishes computational consistency on the samples, not independent astronomical certification.

## Reproduction and references

```sh
PYTHONPATH=optimized python benchmarks/ss-nasa-manda-motion-trace-2026.py --debug
PYTHONPATH=optimized python -m unittest discover -s tests -p 'test_nasa*.py'
```

The diagnostic logger is `ss.audit.manda_motion_2026`. Results are `NASA_MANDA_MOTION_TRACE_2026.json`; earlier source/reference inputs are `NASA_SKYCAL_MAR_AUG_2026.json` and `NASA_PHASE_NODE_AUDIT_2026.md`.

Sources: [NASA SKYCAL 2026](https://eclipse.gsfc.nasa.gov/SKYCAL/SKYCAL.html?cal=2026), Sky Events Calendar by Fred Espenak and Sumit Dutta (NASA's GSFC); [NASA March total lunar eclipse](https://eclipse.gsfc.nasa.gov/LEplot/LEplot2001/LE2026Mar03T.pdf); [SS chapter II](https://indike.org/pramana/in.astro.siddhanta.early.suryasiddhanta.2); [Raṅganātha II.47](https://indike.org/pramana/in.astro.siddhanta.early.suryasiddhanta!ranganatha.2.47); [SS chapter IV](https://indike.org/pramana/in.astro.siddhanta.early.suryasiddhanta.4).
