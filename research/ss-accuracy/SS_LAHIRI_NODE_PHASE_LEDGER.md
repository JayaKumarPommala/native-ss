# Independent Swiss Lahiri backward / SS forward: node and phase ledger

**Result: under a declared common-frame and UT-like clock hypothesis, the modeled mean-node difference can be accounted for as an initial offset plus relative motion. The 2018 and 2022 eclipse discrepancies remain unresolved.** This is a decomposition of two implementations, not a proof that a particular SS constant, epoch, or historical observation is wrong. No Swiss position initializes SS; no constant or production baseline was changed.

## Source, reference and scope

The source is the original `R94_NOMINAL_JD` path, creation-derived source Kali phases and `UNVE_R94_DECLARED` jyā for manda and lunar latitude. SS I.29–58 governs the implemented revolution and mean-position laws; II.34–39 governs the source luminary manda calculations. In [Raṅganātha II.57](https://indike.org/pramana/in.astro.siddhanta.early.suryasiddhanta!ranganatha.2.57), the lunar node is taken as calculated and the lunar latitude is computed from Moon−node jyā divided by radius. These textual readings do not establish that Swiss mean node is identical to the SS node or that this implementation is a certified transcription of every textual variant.

Swiss Ephemeris is evaluated independently with `SIDM_LAHIRI`, file-backed Sun/Moon requests, geocentric ecliptic-of-date positions and no nutation. The reference lunar mean node and true node are analytical quantities, not individual measured nodes. The source numerical JD is treated as UT-like in the main comparison. SS and Swiss physical ecliptic planes, time origins and apsis/node conventions are not independently authenticated as equal; a common longitude-zero rotation alone cancels from relative angles, but a plane mismatch does not.

## Annual mean-node ledger

The run evaluates both models from source Kali JD **588465.289537** to the 2022 opposition every **365.25 nominal days**, with the 2018 and 2022 Swiss oppositions inserted explicitly: **5,126 samples**. At each step, node motions are wrapped and accumulated, with a 90° per-step guard and closure against the wrapped residual. This follows the two *model* sequences; it is not a continuously observed historical orbit or proof of exact behavior between sampled points.

| SS mean node − Swiss Lahiri mean node | At source Kali 0 | Accumulated relative model motion | At modern Swiss opposition |
|---|---:|---:|---:|
| 2018 | −13.727062° | +17.659577° | +3.932515° |
| 2022 | −13.727062° | +17.669544° | +3.942482° |

For the 2018 interval the modeled average relative motion is approximately **+0.0000094443° per nominal day**, calculated from the unwrapped endpoint change divided by elapsed days. It is a comparison statistic, not a replacement SS rate, not a fitted parameter and not an independently measured secular drift. The −13.727° starting residual depends on the assumed ancient clock, ecliptic and node definitions; it cannot be assigned uniquely to an SS epoch error. The complete annual data are in the [compressed CSV](SS_LAHIRI_NODE_PHASE_LEDGER.csv.gz).

![Mean-node ledger and phase-stage decomposition](SS_LAHIRI_NODE_PHASE_LEDGER.png)

## Sun–Moon phase accounting

At each same numerical instant the code verifies the wrapped identity:

`(SS mean Moon−Sun − Swiss true Moon−Sun) + (SS lunar manda − SS solar manda) = SS true Moon−Sun − Swiss true Moon−Sun`.

The first term compares **SS mean** with **Swiss true** phase. It is an accounting intermediate and must not be called an independently measured mean-rate or mean-epoch error.

| Time | SS mean phase − Swiss true phase | SS Moon manda − Sun manda | SS true phase − Swiss true phase |
|---|---:|---:|---:|
| Kali 0, UT-like | −9.298427° | +2.925136° | −6.373291° |
| 2018 Swiss opposition | −0.067307° | +0.863376° | +0.796068° |
| 2022 Swiss opposition | +4.704111° | −4.961008° | −0.256896° |

At 2022 there is a large arithmetic cancellation between the selected source mean-phase intermediate and source relative manda. This does not prove either term is defective: the first uses Swiss **true** phase as the reference. The numbers are recomputed from the unchanged source and Swiss states; no event-derived offset is applied.

## Clock and reference sensitivity

At Kali 0, holding the SS numerical source JD fixed while evaluating Swiss at the same numeric JD as UT versus TT changes the computed **phase residual** from **−6.373291° to +5.181683°**. Swiss's own modeled TT−UT there is about **78,561 seconds**. This is a time-scale hypothesis test, not a historical observation or an uncertainty bound. The corresponding mean-node residual changes only from −13.727062° to −13.775250° in this specific test.

At the modern Swiss opposition instants, the same numeric-axis UT/TT sensitivity changes phase residual by approximately **0.0087° in 2018** and **0.0111° in 2022**. Switching Swiss apparent to geometric positions changes the phase residual by about **0.0054°** in each case. These particular tested switches are much smaller than the respective +0.7961° and −0.2569° UT/apparent phase residuals; they do not exclude other clock, frame, source-implementation or model differences.

Switching Swiss's mean node to its true node changes the 2018 node residual from +3.932515° to +3.934728°, and the 2022 residual from +3.942482° to +3.790321°. This is a reference-definition sensitivity, not a source instruction to apply a true-node correction. [Raṅganātha's source reading](https://indike.org/pramana/in.astro.siddhanta.early.suryasiddhanta!ranganatha.2.57) does not justify silently replacing the source node with a Swiss instantaneous node.

## Disposition

The mathematical node accounting and limited phase/clock sensitivities are now documented. They do **not** resolve the historical cause or 2018 eclipse classification, and they do not justify changing a source rate, initial phase, or baseline. The [independent Swiss-backward / SS-forward comparison](SS_SWISS_LAHIRI_BACKWARD.md) and [32-case eclipse acceptance test](SS_LAHIRI_ECLIPSE_ACCEPTANCE.md) remain applicable. The [JSON summary](SS_LAHIRI_NODE_PHASE_LEDGER.json) records exact stage and sensitivity values; the [chart](SS_LAHIRI_NODE_PHASE_LEDGER.png) visualizes the ledger.

## Reproduce

Swiss planetary and lunar files covering the declared epoch through 2022 are required; see the [pinned file provenance](SS_SWISS_LAHIRI_BACKWARD.md). Use a fresh log file:

```sh
PYTHONPATH=optimized SS_SWISS_EPHE_PATH=/path/to/ephe python benchmarks/ss-swiss-lahiri-node-phase-ledger.py --log /tmp/node-phase-fresh.jsonl --csv /tmp/node-phase.csv --chart /tmp/node-phase.png --output /tmp/node-phase.json
PYTHONPATH=optimized python -m unittest discover -s tests -p 'test_ss_swiss_lahiri_node_phase_ledger.py'
```
