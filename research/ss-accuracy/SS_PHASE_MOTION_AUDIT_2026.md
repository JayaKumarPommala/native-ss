# Kali initialization, relative motion and apparent-time controls

## Purpose and evidence

This audit traces the existing SS mean states, manda and lunar pāta from the R94 nominal Kali axis into all 25 new/full moons of 2026. `SS_PHASE_MOTION_AUDIT_2026.json` has both continuous baseline and explicitly selected `UNVE_R94_DECLARED` jyā-manda results. Reproduce with:

```sh
PYTHONPATH=optimized python benchmarks/ss-phase-motion-audit-2026.py --ephe-path /path/to/swiss/files
```

`--debug` logs each event's relative-phase error, relative-speed difference and conditional II.46 shift to stderr. Swiss files are mandatory; fallback is rejected. Swiss is a calculated geocentric true-position reference at the same nominal instants, not an independent measurement. The SS longitude and Swiss ecliptic-of-date can have different reference planes and historical time conventions. Moon−Sun differences cancel a common longitude-zero rotation, but not all possible frame differences. No observer, star identity, fitted parameter or changed SS constant is used.

## Initial state and rates

In the existing creation-derived source convention, the mean Sun and Moon are both 0° at Kali; solar mandocca is 77.13°, lunar mandocca 90°, and lunar pāta 180°. Applying the existing continuous manda at Kali gives 2.122259° for the Sun and 5.046429° for the Moon: a 2.924170° *modeled true* separation despite mean conjunction. This is not independent evidence that a physical conjunction occurred or that the nominal epoch is exact.

The exact mean relative rate is 12.1907494919°/civil day. [SS I.53–58 and its commentaries](https://vishvasa.github.io/jyotiSham/observation/history/hindu/sUrya-siddhAntaH/sarva-prastutiH/01/) supply the phase-count context. Exact-rational controls show that the creation-based and Kali-reduced computations agree for Sun, Moon, lunar apogee and node at the checked dates. The shorter-cycle fractional node and civil-day denominator are already represented by the full counts; the previously proposed additional node offset was a sensitivity experiment, not an authenticated correction. See `MANDA_JYA_AND_FRACTIONAL_AUDIT.md`.

## Relative phase and true-motion pattern

The source-versus-reference relative-phase residual is `(Moon−Sun)_SS − (Moon−Sun)_Swiss`, wrapped consistently at each same-instant syzygy. Negative means SS is behind in relative phase. The two speed columns are *instantaneous relative angular rates*, not heliocentric distances or a direct test of planets' physical speeds.

| Source syzygy | SS − Swiss relative phase | SS relative speed | Swiss relative speed |
| --- | ---: | ---: | ---: |
| 2026-05-31 full Moon | +38.94′ | 11.1099°/day | 10.9373°/day |
| 2026-06-15 new Moon | −28.90′ | 13.3867°/day | 14.3543°/day |
| 2026-06-29 full Moon | +33.96′ | 11.0957°/day | 10.9577°/day |

The residual falls by 67.83′ over the first 14.85 days and rises by 62.85′ over the next 14.79 days. A single constant phase or clock offset cannot produce this changing pattern. This evidence does not uniquely distinguish accumulated rates, source mean phases, manda, reference-plane effects, time conventions or missing physical variation.

At June 15 the relative-speed difference is about −0.9676°/day. Swiss's reported speed and a centered position difference agree to about 0.000002°/day; source centered differences at 0.001, 0.002 and 0.004 day are also stable to much better than 0.000001°/day for the continuous case. Thus this particular speed difference is not explained by the chosen finite-difference step. The jyā-manda result has the same qualitative pattern; because table interpolation is piecewise linear, derivatives at a table boundary depend on the chosen finite interval.

In the R94 reconstruction, the Moon's manda is computed from the Moon's mean longitude and lunar apsis, with no explicit Sun–Moon angular argument. The source [SS II.38–43](https://vishvasa.github.io/jyotiSham/observation/history/hindu/sUrya-siddhAntaH/sarva-prastutiH/02/) and its commentary must be read on their own terms; the observed reference mismatch does not establish that a particular additional formula is implicit in those verses. Nor does this comparison measure gravitational forces or prove a unique cause.

## Pāta and latitude versus phase timing

At the source full-moon instants, the source Moon–pāta arguments and Swiss Moon–node arguments are:

| 2026 full Moon | SS Moon−pāta | Swiss Moon−mean node | SS latitude | Swiss latitude |
| --- | ---: | ---: | ---: | ---: |
| March 3 | +179.904° | −176.201° | +0.451′ | −20.670′ |
| August 28 | +0.773° | +4.904° | +3.644′ | +25.311′ |

These are same-instant model values; ascending-node angles use signed wrapping and the first row is near the opposite node. Swiss mean and true nodes are distinct and both appear in the JSON. Node/latitude changes affect lunar shadow overlap, but in the existing source dependency graph a change to node alone does not change Sun–Moon longitude opposition. Thus node mismatch and phase timing both matter, and neither corrects the other automatically.

## II.46 apparent-time control

[SS II.46 and Burgess's commentary](https://vishvasa.github.io/jyotiSham/observation/history/hindu/sUrya-siddhAntaH/sarva-prastutiH/02/) describe a solar bāhuphala/bhujāntara correction related to mean versus apparent solar time. The audit uses the existing `source_rules.bhujantara` for **both** luminaries and the source solar bāhuphala, then solves a conditional phase root. This is a diagnostic for a different clock interpretation, not an authorized replacement for the nominal R94 axis. Its root movement relative to the unchanged continuous baseline is:

| 2026 full Moon | Conditional II.46 root shift | Baseline SS − Swiss | Conditional numerical difference |
| --- | ---: | ---: | ---: |
| March 3 | −7.51 min | −20.50 min | −28.01 min |
| August 28 | +7.12 min | −55.90 min | −48.78 min |

Across the 25 source roots the conditional shifts range from approximately −8.70 to +8.65 minutes. The analysis applies the textual solar bāhuphala component; it is not the complete modern equation of time. Since source mean/apparent time and the R94 axis mapping have not been independently established as the same convention, adding the result to UT as an unconditional fix would risk double correction. It also does not resolve both examples under this comparison.

## Remaining issue

The detailed phase/speed variation is now localized to the relative Sun–Moon motion and its source/reference conventions, while the separate node/latitude discrepancy affects shadow intersections. The analysis does not establish a unique erroneous SS constant or an authenticated additional term and does not resolve the 2026 lunar contacts or certify global solar eclipses. Source constants, Kali initialization and the default baseline are unchanged.
