# Measured evidence, lunar node branch and four-eclipse timing

**Status:** A real independent 2022 observation record was retrieved, and NASA's catalog identifies the **2023 reference eclipse** as an ascending-node event. The measured record does not supply enough information to initialize the requested SS workflow. The four-event run remains a **reference-initialized model comparison**, not independent observational validation. Timing discrepancies remain unresolved; no SS constants, Kali baseline, bījas or individual eclipse outcomes were fitted.

## Independent observations retrieved

David Teske's [8 November 2022 crater-timing report](https://alpo-astronomy.org/content/Eclipse/Reports/2022-11-08/Crater_Timings_Teske.pdf) reports **24 observed crater entries and seven observed exits** into or out of the umbral shadow. The observed columns were visually checked against page 1 and transcribed, separately from the printed predictions, in [MEASURED_CRATER_2022_TESKE.json](MEASURED_CRATER_2022_TESKE.json). The report describes the telescope, weather and local observing conditions. It prints UT times to the second but does not give timing uncertainties or identify UT1 versus UTC, so the displayed seconds must not be treated as verified second-level accuracy.

These are timings of the shadow over **lunar surface features**, not whole-Moon umbral contacts. They do not supply the signed geocentric lunar latitude, Sun–Moon longitude difference, latitude branch, compatible frame, or independent uncertainty bounds required by the initializer. Inferring an entire lunar shadow geometry would also require independently established feature projection and orientation. Treating a crater crossing as a Moon-limb contact or importing model-derived quantities as measurements would manufacture a result. The register therefore retains the observations as evidence and sets `usable_as_initializer` to false. No observing location is used in the source prediction.

Other retrieved material includes [2022 observational photometry](https://alpo-astronomy.org/content/Eclipse/Reports/2022-11-08/Brightness_Color_Measurements_Hergenrother.pdf) and [Prairie View Observatory's images](https://www.pvamu.edu/pvso/cosmic-corner/total-lunar-eclipse-1/). They demonstrate that the eclipse was observed, but their cited records do not by themselves establish the four required geocentric anchor quantities. NASA's eclipse sheets are separately identified as **predictions**.

## Node branch: what is and is not resolved

The prior pilot's [2023 NASA eclipse sheet](https://eclipse.gsfc.nasa.gov/LEplot/LEplot2001/LE2023Oct28P.pdf) identifies the eclipse as Saros 146, number 11. The [NASA Saros 146 catalog](https://eclipse.gsfc.nasa.gov/LEsaros/LEsaros146.html) explicitly states that members occur at the **ascending node** and lists this 2023 event. That supports `ASCENDING` for the NASA reference case without deriving the branch from the four later classifications. This external branch evidence was identified after the pilot outcomes were already known; it was **not preregistered**. It remains a model-reference identification, and the physical equivalence of the trial reference plane to the SS plane is not independently established.

The new opt-in API operation `infer_branch_from_signed_crossing` supports a future pair of signed latitude samples with explicit errors. If their non-overlapping uncertainty intervals lie on opposite sides of zero, it returns a **conditional** ascending or descending branch. That inference assumes one crossing in the interval, a common valid frame/clock and accurate supplied uncertainty bounds. A one-day input limit is an engineering safeguard, not a new SS constant. Overlapping timing intervals, uncertain latitude signs and crater-only records do not determine a branch. This is a software inference from the source latitude concept, not an authenticated new historical procedure. Source context: [SS II.57](https://indike.org/pramana/in.astro.siddhanta.early.suryasiddhanta.2), [Raṅganātha II.57](https://indike.org/pramana/in.astro.siddhanta.early.suryasiddhanta!ranganatha.2.57) and [SS IV.14–15](https://indike.org/pramana/in.astro.siddhanta.early.suryasiddhanta.4).

## Four eclipses and timing

The existing 2023 NASA **modeled** relative state and trial plane are propagated using unchanged SS rates, with the independently sourced NASA ascending-branch label. As in the previous run, NASA times select four-day windows; the four classifications are not supplied to the initializer. NASA's 2023 and later prediction products are related and are not independent measurements. Source nominal times are treated as UT-like only for this comparison.

| Event | NASA type | Reference-initialized SS | SS opposition − NASA |
|---|---|---|---:|
| 2024-09-18 | PARTIAL | PARTIAL_OR_CONTAINED_OVERLAP | +35.97 min |
| 2025-03-14 | TOTAL | TOTAL_UMBRAL_OVERLAP | -73.12 min |
| 2025-09-07 | TOTAL | TOTAL_UMBRAL_OVERLAP | -1.07 min |
| 2026-08-28 | PARTIAL | PARTIAL_OR_CONTAINED_OVERLAP | -58.89 min |

The four source categories match NASA conditionally on the NASA-derived anchor, ascending label, trial plane, clock convention and bounded search. The alternative descending pilot matches none. This is not proof of independent measured accuracy, and no data from the 2022 crater report was used to initialize these calculations. The March and August timing differences remain substantial.

The four phase-time differences span about **109.10 minutes**. Algebraically, shifting all four displayed source timestamps by the same amount could not make the largest absolute difference smaller than **54.55 minutes**. No shift was actually applied. This is only a diagnostic bound for a *single uniform timestamp shift*; it is not proof about other time-scale effects, source phase rates, initial states or a physical cause. It rules out presenting one common label offset as a complete fix under these conditions.

NASA comparison sheets: [2024 Sep 18](https://eclipse.gsfc.nasa.gov/LEplot/LEplot2001/LE2024Sep18P.pdf), [2025 Mar 14](https://eclipse.gsfc.nasa.gov/LEplot/LEplot2001/LE2025Mar14T.pdf), [2025 Sep 07](https://eclipse.gsfc.nasa.gov/LEplot/LEplot2001/LE2025Sep07T.pdf), [2026 Aug 28](https://eclipse.gsfc.nasa.gov/LEplot/LEplot2001/LE2026Aug28P.pdf).

## Reproduce and remaining evidence

```sh
PYTHONPATH=optimized python benchmarks/ss-measured-evidence-branch-audit.py --log /tmp/ss-evidence-branch-new.jsonl
PYTHONPATH=optimized python -m unittest discover -s tests -p 'test_ss_measured_evidence_branch.py'
```

The [machine-readable audit](SS_MEASURED_EVIDENCE_BRANCH_AUDIT.json) contains the selected and alternate branch classifications and exact offsets. The [source-state pilot](SS_OBSERVATION_FOUR_HOLDOUT.md) describes the input projection and every assumption.

To execute a genuine independent observational validation, obtain an earlier same-frame record of geocentric Sun–Moon longitude difference and signed lunar latitude, with a reliable node direction and bounded time/angle uncertainties, or a documented reduction of measured eclipse data that yields those fields without treating a crater as a lunar limb. Run a predeclared holdout after that anchor. A full solution also needs supported source-to-UT and physical-frame mappings. The present data do not establish a fixed-constant correction that resolves the timing.
