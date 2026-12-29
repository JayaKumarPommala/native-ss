# SS lunar contacts: phase and totality trace for 2026

## Finding

This diagnostic separates two effects in the previously reported NASA-reference-initialized experiment. **The August contact discrepancy is largely a phase-timing discrepancy. The March totality-duration discrepancy is sensitive to the difference between the source and NASA Moon/umbra sizes. Neither discrepancy is fully resolved by this trace.** No source constant, baseline implementation, observation site or calendar epoch is changed.

The source follows SS IV.1–5 for the Sun, Moon and Earth-shadow diameters and IV.12–15 for contact geometry and repeated contact evaluation. The NASA 2026 data are *published model predictions*, not measurements. The March source state is initialized from NASA's predicted geocentric positions; therefore March is a reference replay, not an independent Kali-epoch validation. The August comparison is later than the initialization. The reference-plane approximation, nominal source time axis, search-window and root-bracketing limitations of `NASA_LUNAR_NODE_BRANCH_2026.md` still apply. No Swiss data are inputs.

Run:

```sh
PYTHONPATH=optimized python benchmarks/ss-nasa-contact-trace-2026.py --debug
```

The machine-readable output is `NASA_LUNAR_CONTACT_TRACE_2026.json`. Logger `ss.audit.nasa_contact_trace` records phase, contact and size-threshold diagnostics.

## 1. August phase versus contact shape

A calculation of each contact *relative to its own model's opposition* separates the overall timing displacement from the width of the umbral-contact window. This is arithmetic comparison only: it does not shift the SS clock or change its prediction.

| August 28 | SS nominal UT | NASA predicted UT | Raw SS minus NASA | SS minus NASA after subtracting opposition offset |
|---|---:|---:|---:|---:|
| Full Moon / opposition | 03:42:17 | 04:18:26 | −36m 09s | 0 |
| U1 | 01:58:26 | 02:33:48 | −35m 22s | +47s |
| U4 | 05:17:17 | 05:51:55 | −34m 38s | +1m 31s |

This shows the dominant shared displacement is already present in opposition; it is not eliminated by changing the node in the existing dependency graph. The remaining time-relative residuals show that the two geometries are not identical. Numerical agreement at the minute level is not a physical accuracy certification: source contact geometry is planar, NASA's is a different model, and time/frame assumptions remain.

At the two NASA greatest-eclipse instants, using the declared approximate SS-plane mapping, the March-initialized SS relative longitude residual starts at zero by construction and is **+17.478′** in August. SS relative motion near August is 11.7392°/day; this residual corresponds to roughly 36 minutes at that local rate. The zero at March is an initialization consequence, not a validation point. From March to August, the source relative **mean** angle advances 6.221686° modulo 360°, and its relative **manda** correction changes −5.940513°, giving +0.281172°. NASA's mapped predicted relative angle changes −0.010134°, leaving the +17.478′ difference. These are source components, not a separate measurement of NASA mean motion or of its manda. Two reference instants do not identify whether source mean motion, initial conditions, manda, coordinate/time convention, or multiple effects cause the accumulated difference.

## 2. March: why outer contacts agree but totality is too short

At NASA's predicted March greatest eclipse, SS source sizes are calculated independently using SS IV.1–5 and the March-initialized source daily speeds. NASA's printed umbral radius and lunar semidiameter are comparison values; they are **not** supplied to the SS model.

| Angular quantity | SS source | NASA predicted | SS minus NASA |
|---|---:|---:|---:|
| Umbra radius | 41.408′ | 41.898′ | −0.490′ |
| Moon radius | 16.136′ | 15.617′ | +0.519′ |
| Outer contact threshold, sum of radii | 57.544′ | 57.515′ | +0.029′ |
| Totality threshold, difference of radii | 25.273′ | 26.281′ | −1.009′ |

The individual differences nearly cancel for outer contact but add for the totality threshold. That explains why close U1/U4 agreement is compatible with a larger U2/U3 duration error. In the propagated source trace totality lasts **51m 16s**, compared with NASA's **58m 19s**, a **7m 03s** shortfall. NASA's source figure supplies its radii at greatest eclipse, with finite printed precision.

As a *separate, illustrative arithmetic control*, SS IV.12–13's fixed-latitude, fixed-speed chord calculation is evaluated with the same SS latitude (21.486′) and relative speed for both radius pairs. The source-size pair gives **52.00 minutes**; the NASA-published size pair gives **59.15 minutes**, a difference of **7.14 minutes**. Those numbers are not the actual time-varying contact solver, do not introduce reference radii into SS, and are not a unique causal decomposition: latitude, velocity, plane, shadow model and time variation also differ. They show that the threshold difference is of the correct size to account for most of the observed duration difference in this controlled approximation; they do not prove the source formula or NASA radius is physically wrong.

## 3. Implementation checks and limits

* The source shadow and Moon diameters agree numerically with the separate existing `shadow_diameter` and `lunar_angular_diameter` SS IV.1–5 functions for the same daily motions. This checks code consistency, not independent textual or astronomical certification.
* The source speed at the March reference instant is stable for centered finite-difference half-steps 0.001, 0.002 and 0.004 day in this sample. A derivative at a jyā interpolation break or another event may behave differently; these checks do not establish general correctness.
* SS IV.14–15 calls for repeated contact calculations; the existing numerical contact trace evaluates time-varying source positions and disk sizes at candidate times. The fixed chord above is only a diagnostic.
* No correction was applied to erase the remaining August phase difference, and no NASA radius was installed as an SS value. The source's use of `R94_NOMINAL_JD` as UT-like labels and the approximate frame mapping still require separate validation before residuals can be attributed uniquely.

## References

1. [Sūrya Siddhānta IV.1–15, Sanskrit and Burgess translation](https://indike.org/pramana/in.astro.siddhanta.early.suryasiddhanta.4), particularly IV.1–5 and IV.12–15. This is the available electronic text and historical translation; no fresh manuscript collation is claimed.
2. [NASA, 2026 March 3 total lunar eclipse prediction](https://eclipse.gsfc.nasa.gov/LEplot/LEplot2001/LE2026Mar03T.pdf).
3. [NASA, 2026 August 28 partial lunar eclipse prediction](https://eclipse.gsfc.nasa.gov/LEplot/LEplot2001/LE2026Aug28P.pdf).
4. `NASA_LUNAR_NODE_BRANCH_2026.md`: earlier branch choice, March reference mapping, and full method limitations.
