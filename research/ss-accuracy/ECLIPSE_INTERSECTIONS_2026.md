# Eclipse intersections without an observing location

The `SS_ECLIPSE_INTERSECTIONS_V1` workflow uses the existing R94 mean phases and continuous manda corrections, an explicitly selected lunar jyā table, and the existing IV.1–5 disk and umbral-shadow constructions. It does not take a latitude, longitude, horizon or observer.

The input is `examples/ss_eclipse_intersections_2026.json` through the source-accuracy API. Every new moon and full moon is retained. Each root is a longitude conjunction or opposition, not a three-dimensional physical coincidence.

At new moon the result distinguishes Earth-center Sun–Moon disk clearance from an instantaneous necessary bound on a finite-Earth shadow intersection. The bound adds the V.10 maximum relative latitude parallax, derived from the existing mean Sun–Moon motion difference divided by 15, to the IV disk-radius sum. A point inside the bound is **not** a demonstrated Earth-shadow intersection, an eclipse prediction, or a visibility result. The node-distance inversion reports how far the instantaneous Moon–node distance must increase to reach that bound if all other instantaneous inputs are held fixed. It is a counterfactual, not a new node or a fitted correction. Any conclusion about contacts needs a time-dependent three-dimensional intersection and source-consistent solar and lunar distances.

At full moon the result calculates planar Moon–umbra overlap at opposition using the existing lunar and umbral disk sizes. This is a geocentric intersection diagnostic, not contact timing or observer visibility.

Each result also searches three hours on either side of the longitude syzygy for the local minimum of source-plane center separation. The search samples at 30-minute intervals and refines the best interior bracket. Its output is a sampled local minimum, not an exhaustive global-minimum or grazing-contact proof. At the March solar candidate the center separation reaches about 75.582′ roughly 11.74 minutes before conjunction. At the September candidate it reaches about 69.904′ roughly 10.93 minutes before conjunction. These Earth-center separations do not decide whether the moving lunar shadow intersects the finite Earth.

## 2026 trace

The table shows only the six near-ecliptic syzygies from the complete 25-root trace. Dates are on the nominal R94 JD-to-UT convention. Values are rounded and the witness is `RANGANATHA_RECURRENCE`.

| Date | Syzygy | SS lunar latitude | Earth-center disk or lunar-umbra result | Solar source-bound result |
| --- | --- | ---: | --- | --- |
| Feb 17 | New Moon | −69.521′ | Earth-center Sun–Moon disks separated by 37.101′ | Not excluded |
| Mar 3 | Full Moon | +0.451′ | Total umbral overlap at opposition | Not applicable |
| Mar 19 | New Moon | +75.832′ | Earth-center Sun–Moon disks separated by 43.052′ | Not excluded |
| Aug 12 | New Moon | +69.109′ | Earth-center Sun–Moon disks separated by 36.370′ | Not excluded |
| Aug 28 | Full Moon | +3.644′ | Total umbral overlap at opposition | Not applicable |
| Sep 11 | New Moon | −70.138′ | Earth-center Sun–Moon disks separated by 37.628′ | Not excluded |

For March and September the calculated node-distance increases to reach the solar bound are approximately 1.268° and 2.473°, respectively. These changes are diagnostic and must not be applied to the source node. The necessary bound is not time-continuous: the Moon, Sun, node, distances and projected shadow change around conjunction.

NASA's [2026 eclipse catalogue](https://eclipse.gsfc.nasa.gov/OH/OH2026.html) lists the February and August solar eclipses, the total March lunar eclipse and the partial August lunar eclipse. The received R94 planetary phase and planar shadow reconstruction classifies the August lunar opposition as total. That discrepancy does not depend on a local observer. Both March and September solar candidates remain unexcluded by this necessary source bound, which cannot by itself establish that either is a global eclipse.

No source constant, eclipse baseline, observational correction or time-zone model was changed. The current model does not derive a source-authenticated additional lunar term, so it does not yet reproduce the 2026 eclipse catalogue. Resolve the lunar latitude and shadow geometry before asserting an intersection-based fix.
