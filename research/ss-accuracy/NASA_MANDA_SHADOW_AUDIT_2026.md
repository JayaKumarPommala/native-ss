# Lunar manda, pāta and March shadow-contact trace

## Status

The alternating phase differences and March totality discrepancy remain **unresolved as independent SS predictions**. This audit adds two checks: a source-manda consistency check at 13 NASA phase times and near quadrant boundaries, and an inverse comparison of both March contact pairs using the source and NASA-predicted disk sizes. The inverse locates the main duration difference within a declared fixed-chord approximation, but cannot prove the physical or historical cause.

No SS constant, original epoch, baseline implementation or observer location was changed. NASA data are **calculated predictions**, not measured contacts. The SS March state was initialized from NASA-predicted geocentric geometry, and so is not a Kali-epoch test. NASA's and SS's planes, time conventions, shadow models and disk radii are not presumed physically identical. No external ephemeris library is used. Electronic texts and commentaries below are witnesses, not a newly authenticated manuscript collation.

## 1. Manda and the alternating phase differences

SS II.29–33 and II.38–45 define the selected jyā-based manda procedure. II.43 explicitly prescribes one manda correction for the Sun and Moon. The R94 core was compared with the separate existing `planet_rules.correction` implementation for both luminaries at all 13 NASA phase instants and 24 points around the four quadrant boundaries. They agree to numerical precision on these samples. **Both routines reuse the same jyā witness and source arithmetic**, so this is a code-consistency check, not independent proof of the historical reading or modern astronomical accuracy. It does not justify adding a planetary śīghra correction to the Moon.

To test whether a simple drift explains the phase pattern, each new-moon timing residual was compared with a straight time interpolation between its preceding and following full-moon residuals. This removes a locally linear timing trend for comparison only; it changes no source calculation and is not a new astronomical formula.

| NASA-predicted new Moon, 2026 | New-moon timing residual minus interpolated adjacent full-moon residual |
|---|---:|
| March 19 | +46.63 min |
| April 17 | +89.27 min |
| May 16 | +119.79 min |
| June 15 | +128.03 min |
| July 14 | +113.23 min |
| August 12 | +77.24 min |

The reference phase times are minute-rounded NASA model outputs. The pattern confirms that one linear epoch/rate timing adjustment alone cannot reproduce the sample, but it does **not** independently attribute the pattern to lunar manda, solar manda, a physical perturbation, reference-plane differences, or other omissions. Source mean, lunar-manda and solar-manda changes for each interval are available in `NASA_MANDA_MOTION_AUDIT_2026.md` and its JSON. Pāta remains in the trace: under the current dependency graph, it affects lunar latitude and shadow intersection but a node-only change does not alter the Sun–Moon longitude opposition root. This statement concerns the implemented dependency graph, not every possible physical model.

## 2. March eclipse: both contact pairs

For this diagnostic only, SS IV.12–13 is interpreted as a straight path at constant effective speed and constant radii. From each model's own outer-contact duration, inner-contact duration and disk radii at greatest eclipse, algebraically infer the closest path offset and effective relative speed. The source contact times are its *time-varying* solver's roots; the inferred fixed chord is an approximation of those results. NASA's radii and times are from its prediction; the source radii are from unchanged SS rules.

| March 3 diagnostic | Source trace | NASA predicted |
|---|---:|---:|
| Outer umbral duration | 207m 44s | 207m 10s |
| Totality duration | 51m 16s | 58m 19s |
| Inner contact threshold (umbra radius − lunar radius) | 25.273′ | 26.281′ |
| Inferred closest offset | 21.5725′ | 21.5748′ |
| Inferred effective path speed | 0.513613′/min | 0.514704′/min |

NASA's printed axis distance is 0.3596° (21.576′), close to the reconstructed NASA chord offset. This agreement is a useful arithmetic check, but the NASA contact durations, axis and radii arise from the same published prediction. Likewise, the very close source/NASA offset is **not independent evidence** that SS predicted the path: the March source state was initialized using NASA geometry. The inferred speeds are effective chord speeds, not separately measured lunar angular velocities.

A symmetric diagnostic compares all six orders of changing the three inferred chord inputs from their source values to their NASA values. The average changes in the calculated NASA-minus-source totality duration are approximately:

* Inner contact threshold: **+7.180 minutes**.
* Closest path offset: **−0.013 minute**.
* Effective path speed: **−0.116 minute**.

These sum to the 7m 03s duration gap by construction. The calculation is descriptive and model-dependent, not an instruction to adopt NASA radii or alter any SS constant. It shows that, *conditional on the reference-initialized path and this fixed-chord model*, the disk-size threshold dominates this duration discrepancy; it cannot determine whether a source-rule implementation, shadow convention, time dependence or underlying model is physically correct. NASA's shadow calculation includes its own stated conventions.

## 3. What remains to establish

* Independent geocentric observations with uncertainty and agreed frame/time conventions are needed to assess the source state without initializing it from NASA's prediction.
* The current comparison does not identify a source-authenticated missing phase correction. Node-only tuning is not a phase correction in the current implementation.
* SS IV.2–5 disk sizes depend on true motions; the previous II.47–49 alternative changes a fixed-state totality estimate by only about 2.2 seconds at this instant. The remaining disk and shadow discrepancy has not been resolved by an authenticated source correction.
* Both source and reference contact paths change in time. The inverse fit holds its effective radii, impact and speed constant, and cannot by itself certify the time-varying solver or its exact contact times.

## Reproduction and sources

```sh
PYTHONPATH=optimized python benchmarks/ss-nasa-manda-shadow-trace-2026.py --debug
PYTHONPATH=optimized python -m unittest discover -s tests -p 'test_nasa*.py'
```

Results are in `NASA_MANDA_SHADOW_TRACE_2026.json`; logger: `ss.audit.manda_shadow_2026`. Prior phase inputs and limitations are in `NASA_SKYCAL_MAR_AUG_2026.json`, `NASA_PHASE_NODE_AUDIT_2026.md`, and `NASA_MANDA_MOTION_AUDIT_2026.md`.

1. [Sūrya Siddhānta II.29–45 and II.56–58](https://indike.org/pramana/in.astro.siddhanta.early.suryasiddhanta.2), including the Burgess translation.
2. [Raṅganātha's Gūḍhārthaprakāśaka, chapter II](https://indike.org/pramana/in.astro.siddhanta.early.suryasiddhanta!ranganatha.2), electronically transcribed commentary.
3. [Sūrya Siddhānta IV.1–15 and Burgess translation](https://indike.org/pramana/in.astro.siddhanta.early.suryasiddhanta.4).
4. [NASA predicted March 3, 2026 lunar eclipse contacts and geometry](https://eclipse.gsfc.nasa.gov/LEplot/LEplot2001/LE2026Mar03T.pdf).
5. [NASA SKYCAL, 2026](https://eclipse.gsfc.nasa.gov/SKYCAL/SKYCAL.html?cal=2026), Sky Events Calendar by Fred Espenak and Sumit Dutta (NASA's GSFC).
