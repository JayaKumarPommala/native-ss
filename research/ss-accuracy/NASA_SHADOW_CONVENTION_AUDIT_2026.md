# SS shadow size and NASA's 2026 reference convention

## Result

The March shadow threshold discrepancy has a specific **reference-convention component**. NASA's published eclipse figure uses the Danjon shadow rule; NASA explains that its `1.01 × lunar horizontal parallax` term combines an empirical atmospheric enlargement with an Earth-oblateness adjustment. SS IV.1–5 instead supplies its own disk and shadow construction. The two are therefore not the same shadow definition.

Using NASA's printed March input angles, its combined coefficient adds about **0.573′ to the umbral radius relative to a unit-parallax spherical reference**. The full NASA-minus-SS inner-contact threshold difference in the previously initialized source trace is about **1.009′**. The Moon-radius difference contributes a further +0.519′, while the remaining un-enlarged reference shadow versus SS term is about −0.083′. These are arithmetic terms of a comparison, not corrections to the SS engine. NASA's `1.01` combines two effects; the 0.573′ must **not** be labelled a separately measured atmospheric effect.

The phase-error cause and the March totality discrepancy as an independent SS prediction remain open. No SS constants, epoch, observer location or baseline code were changed; no NASA shadow convention or new physical formula was installed in SS. NASA's data are 2009-model predictions, not measured contacts. The March SS state was initialized from NASA predicted geocentric geometry. Reference plane, time axis and variable-disk limitations remain.

## Sources and reading

[SS IV.1–5](https://indike.org/pramana/in.astro.siddhanta.early.suryasiddhanta.4) defines the corrected apparent Sun and Moon sizes, the Earth correction (*sūcī*) and the resulting shadow. [Raṅganātha's commentary on IV.1–2](https://indike.org/pramana/in.astro.siddhanta.early.suryasiddhanta!ranganatha.4.1) discusses the true-to-mean motion scale for the disk. In his notes on IV.4–5, [Burgess](https://vishvasa.github.io/jyotiSham/observation/history/hindu/sUrya-siddhAntaH/sarva-prastutiH/04/) identifies an approximation involved in treating the mean apparent Sun and Moon diameters as equal. This is a historical commentator's analysis of the source construction; it does not, by itself, show that the existing source code is incorrectly transcribed or supply an authenticated replacement constant.

[NASA's shadow-convention discussion](https://eclipse.gsfc.nasa.gov/LEcat5/shadow.html) explicitly gives the effective coefficient and describes the enlargement and oblateness terms. NASA's [March eclipse figure](https://eclipse.gsfc.nasa.gov/LEplot/LEplot2001/LE2026Mar03T.pdf) labels its rule `CdT (Danjon)` and prints the necessary reference quantities. The reference formula below is used solely to explain NASA's published result, not substituted into the SS model. No fresh manuscript collation is claimed.

## Shadow threshold trace

At the NASA-predicted March 3 greatest eclipse, the figure prints lunar horizontal parallax 57′18.7″, solar semidiameter 16′08.0″, solar horizontal parallax 8.9″, lunar semidiameter 15′37.0″, and umbral radius 0.6983° (41.898′). NASA's documented effective formula produces 41.8998′ from the rounded printed inputs; the 0.0018′ difference from its printed radius reflects limitations of the rounded-data comparison and the approximate coefficient, not evidence of a defect.

| Contribution to NASA minus SS inner threshold | Amount |
|---|---:|
| NASA's net effective `1.01` term vs unit-parallax reference | +0.5731′ |
| Approximate unit-parallax NASA shadow radius minus SS radius | −0.0834′ |
| SS lunar radius minus NASA lunar radius | +0.5190′ |
| **Total NASA threshold minus SS threshold** | **+1.0087′** |

The 1.01 term incorporates both the atmospheric and oblateness assumptions described by NASA. The unit-parallax reference is a *comparison baseline*, not a second NASA published observation. Taking the effective increment away from NASA's printed radius gives an approximate comparison value only. SS's umbral radius is 41.4083′ and lunar radius 16.1356′; NASA's are 41.8980′ and 15.6167′. Pāta, lunar latitude and relative speed also enter contact time; isolating threshold does not make them irrelevant.

At source latitude and source relative speed held fixed, an IV.12–13 chord sensitivity gives the following **illustrative** totals. NASA radii are inputs to this separate arithmetic table only; they are never passed into the SS core.

| Fixed-chord inputs | Estimated totality |
|---|---:|
| SS shadow and SS Moon | 52.00 min |
| SS shadow and NASA Moon | 55.76 min |
| Approximate unit-parallax NASA shadow and NASA Moon | 55.17 min |
| NASA published shadow and NASA Moon | 59.15 min |

The sequence is order-dependent and holds latitude/speed fixed, so it is not a unique causal decomposition or an actual recalculation of the time-varying eclipse. The full existing SS source contacts produce 51m 16s, versus NASA's published prediction of 58m 19s. This reference-convention comparison explains a substantial convention difference; it does not independently certify either prediction or resolve the remaining physical/model discrepancy.

## Alternating phase-error control

The existing continuous-manda numerical path and the explicitly selected jyā-manda path were initialized separately from the *same* NASA-predicted March relative state, then propagated to the same 13 NASA phase events. The largest difference between their computed event times is **0.738 minute** (about 44 seconds). For the June 15 new Moon, both remain more than 60 minutes later than NASA's minute-rounded prediction. Thus this specific interpolation/numerical choice is far too small to account for the sampled hour-scale alternating errors. Continuous sine is an existing mathematical control, not an alternative SS witness or a change to the baseline. The two paths share other source assumptions; their agreement does not prove the manda model, initial epoch, time/frame conversion or physical accuracy.

Pāta remains part of the source state and affects the lunar latitude and contact geometry. As established by the node-invariance test in the preceding audit, changing only source pāta does not alter the current Sun–Moon longitude opposition root. The alternating phase discrepancy is not resolved here.

## Reproduction

```sh
PYTHONPATH=optimized python benchmarks/ss-nasa-shadow-convention-2026.py --debug
PYTHONPATH=optimized python -m unittest discover -s tests -p 'test_nasa*.py'
```

The reference-only arithmetic and all 13 phase comparisons are in `NASA_SHADOW_CONVENTION_TRACE_2026.json`. Logger: `ss.audit.nasa_shadow_convention`. Earlier branch, contact and path assumptions remain in `NASA_LUNAR_NODE_BRANCH_2026.md`, `NASA_LUNAR_CONTACT_TRACE_2026.md`, and `NASA_MANDA_SHADOW_AUDIT_2026.md`.

Sources: [NASA, Enlargement of Earth's Shadows](https://eclipse.gsfc.nasa.gov/LEcat5/shadow.html); [NASA, March 2026 eclipse prediction](https://eclipse.gsfc.nasa.gov/LEplot/LEplot2001/LE2026Mar03T.pdf); [SS IV and Burgess notes](https://vishvasa.github.io/jyotiSham/observation/history/hindu/sUrya-siddhAntaH/sarva-prastutiH/04/); [Raṅganātha IV.1–2](https://indike.org/pramana/in.astro.siddhanta.early.suryasiddhanta!ranganatha.4.1); and [NASA SKYCAL 2026](https://eclipse.gsfc.nasa.gov/SKYCAL/SKYCAL.html?cal=2026), Sky Events Calendar by Fred Espenak and Sumit Dutta (NASA's GSFC).
