# Four lunar eclipses: common comparison frame, clock and phase audit

**Status:** A reproducible common *comparison convention* is now defined, and the source clock and phase arithmetic pass the checks below. A physically authenticated frame mapping, equivalence of mean and instantaneous nodes, and absolute SS-to-UT clock are **not established**. The four source/reference eclipse discrepancies remain open. No source epoch, constant, baseline, observer location or external fitted state is changed.

## 1. Common frame: precise convention and limits

For each event, use JPL's Earth-centered J2000 ecliptic plane and rotate its in-plane axes to put its projected true Sun at 0°. Express the JPL instantaneous ascending node in this coordinate. Independently subtract the SS true Sun longitude from the SS mean pāta and represent that source angle in the same abstract coordinate. This construction gives a reproducible Sun-anchored plane and removes an arbitrary **common** longitude-zero choice. It does not remove solar-model error, prove that the traditional ecliptic is J2000, or equate a mean pāta with an instantaneous osculating node. The common plane is an explicit hypothesis for comparison, **not a historical derivation from the text**. JPL explains that osculating elements describe an instantaneous state and must be used cautiously outside that purpose: [Horizons manual](https://ssd.jpl.nasa.gov/horizons/manual.html).

| Eclipse | SS mean pāta − SS Sun | JPL instantaneous node − JPL Sun | Difference |
|---|---:|---:|---:|
| 2024-09-18 | -164.057° | -169.068° | +5.012° |
| 2025-03-14 | +7.771° | +3.438° | +4.333° |
| 2025-09-07 | -172.516° | -177.054° | +4.538° |
| 2026-08-28 | +179.191° | +174.921° | +4.269° |

The values are at NASA's modeled greatest-eclipse instants. They reproduce the previous Sun-anchored comparison by a second vector construction, not an independent external measurement. The [earlier plane sensitivity](SS_NODE_FRAME_TIME_AUDIT.md) shows that a hypothetical tilt changes the August 2026 residual by over 3°; its nonzero projected solar latitude makes that tilt unsuitable as a validated SS frame. The historical plane and a source-consistent mean-node definition need separate evidence. A source mean-node residual cannot be isolated from just these four instantaneous vectors.

SS II.56–58 and [Raṅganātha II.57](https://indike.org/pramana/in.astro.siddhanta.early.suryasiddhanta!ranganatha.2.57) distinguish the Moon's calculated pāta and latitude calculation from other planets' node corrections. No correction is invented to force agreement. [SS II](https://indike.org/pramana/in.astro.siddhanta.early.suryasiddhanta.2)

## 2. Nominal clock

The R94 axis declares Kali zero at `588465.5 − (75°46′)/360` JD, a shift of **18,184 seconds** (5 h 3 m 4 s) from that reference label. Its actual interpretation is a declared model convention, not established historical UT. A separate existing birth-calendar helper uses 75.78°; that differs from 75°46′ by 0.013333…°, yielding a **3.2 second** difference between the two nominal epoch values. This is an inter-module convention mismatch, not evidence that either longitude was historically correct. Neither axis is silently changed. The mismatch is far smaller than the tens-of-minutes phase residuals, but should be made explicit by any cross-profile conversion.

The epoch's Gregorian and Julian calendar labels differ in antiquity; neither a proleptic label nor the 3.2-second arithmetic verifies the absolute Kali epoch. SS I.60–66 discusses terrestrial longitude and time corrections, but does not itself provide a modern UT mapping. [SS I](https://indike.org/pramana/in.astro.siddhanta.early.suryasiddhanta.1)

## 3. Phase arithmetic cross-check

A second computation starts from the explicit Kali mean phases and the SS civil-day and revolution counts, reduces the exact fractional elapsed days, then independently assembles the selected jyā, luminary epicycle and manda correction using the repository's existing table and inverse-table primitives. It checks the source Sun, Moon, apsides, node and true longitudes at each NASA greatest instant. A separately bracketed root of the direct true-longitude opposition independently checks the existing unwrapped root search. This verifies internal arithmetic and root consistency on these samples; both routes reuse the same selected jyā primitives and text reading, so it is **not** independent historical authentication or observational validation.

| Eclipse | Source phase minus NASA phase | Sun manda at source opposition | Moon manda at source opposition |
|---|---:|---:|---:|
| 2024-09-18 | +39.55 min | -2.1088° | -1.5846° |
| 2025-03-14 | -69.50 min | +2.0497° | +3.5317° |
| 2025-09-07 | +2.51 min | -1.9786° | -4.5768° |
| 2026-08-28 | -55.29 min | -1.7780° | -4.5732° |

The direct and existing phase roots agree within 0.001 second on these samples, and direct-state differences are under 0.001 arcsecond. Those numerical tolerances are software checks, not claims of astronomical precision. The source nominal timestamps are assumed UT-like only for comparison. NASA's eclipse sheets provide separately calculated phase predictions, not direct eclipse contact measurements: [2024 September](https://eclipse.gsfc.nasa.gov/LEplot/LEplot2001/LE2024Sep18P.pdf), [2025 March](https://eclipse.gsfc.nasa.gov/LEplot/LEplot2001/LE2025Mar14T.pdf), [2025 September](https://eclipse.gsfc.nasa.gov/LEplot/LEplot2001/LE2025Sep07T.pdf), [2026 August](https://eclipse.gsfc.nasa.gov/LEplot/LEplot2001/LE2026Aug28P.pdf). The four signed offsets do not disappear through the documented 3.2-second longitude convention difference.

## Reproduce

```sh
PYTHONPATH=optimized python benchmarks/ss-common-frame-phase-audit.py --log /tmp/ss-common-frame-phase.jsonl
PYTHONPATH=optimized python -m unittest discover -s tests -p 'test_ss_common_frame_phase_audit.py'
```

The [machine-readable trace](SS_COMMON_FRAME_PHASE_AUDIT.json) preserves the selected frame assumption, all four source states and both manda intermediates. Diagnostic JSONL records each comparison. The existing [JPL reference vectors](NASA_HORIZONS_FOUR_GEOCENTRIC_2024_2026.json) are model data, never inputs to the SS source phase or constants.
