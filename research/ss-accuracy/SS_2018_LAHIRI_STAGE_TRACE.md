# 2018 eclipse: Lahiri phase, pāta, latitude, shadow and clock trace

**Acceptance result: the observed total eclipse remains unresolved with the selected SS source model.** The trace distinguishes a source–Swiss phase difference from a Moon–node/latitude difference. It did not establish a text-supported implementation error, so no source formula, constant, epoch or baseline was modified. Lahiri is used as the Swiss sidereal reference, not as a fitted value.

## Evidence and interpretation

[ESA's 27 July 2018 photograph](https://www.esa.int/About_Us/ESAC/Lunar_eclipse_27_July_2018) identifies a total lunar eclipse at 23:03 CEST, treated here as 21:03 UTC. It does not independently measure limb-contact times or provide clock uncertainty. The [Cooper–Jacobs report](https://www.mnassa.org.za/html/Dec2018/2018MNASSA..77..Dec.pdf) includes independent visual observations; its ephemeris contact table is not recast as measured contacts. Swiss Ephemeris is a calculated reference, not an observation.

The source is `R94_NOMINAL_JD` and `UNVE_R94_DECLARED` for lunar latitude and manda jyā. The trace assumes the nominal source numeric axis corresponds to UT for comparison. This does not authenticate the source clock, or the physical plane and zero of the SS and Lahiri frames. Swiss uses `SIDM_LAHIRI`, `FLG_SWIEPH | FLG_NONUT | FLG_SPEED | FLG_SIDEREAL`; fallback to a non-Swiss ephemeris is rejected. SS I.29–58 supplies the adopted mean phase/epoch laws, II.29–58 the luminary corrections and latitude, and IV.1–17 the adopted lunar-shadow and contact construction. [Raṅganātha IV.15](https://indike.org/pramana/in.astro.siddhanta.early.suryasiddhanta!ranganatha.4.15) discusses recomputing Moon/node latitude iteratively for ingress and egress. It does not authenticate the source-to-UT assumption or justify a Lahiri fit.

## Trace at the ESA image time

All longitudes are geocentric, in degrees; latitude and apparent diameters are arcminutes. SS and Swiss longitudes are shown under an **assumed** common frame. Phase and Moon−node are relative angles and do not depend on a common rotation of longitude zero, though a physical plane difference would still matter.

| Stage | SS source | Swiss Lahiri | SS − Swiss |
|---|---:|---:|---:|
| Sun true longitude | 100.149460° | 100.663424° | −0.513964° |
| Moon true longitude | 281.273198° | 280.984654° | +0.288543° |
| Mean lunar pāta | 105.708195° | 101.775680° | +3.932515° |
| Moon − Sun − 180° | +1.123738° | +0.321230° | +0.802508° |
| Moon − mean node | 175.565003° | 179.208974° | −3.643972° |
| Lunar ecliptic latitude | +20.884′ | +4.396′ | +16.488′ |

The SS Sun and Moon mean positions at the same nominal instant are 101.037201° and 281.330937°. Their selected jyā manda corrections are −0.887741° and −0.057739°, respectively. The source Moon's argument relative to its calculated node is in the second half of the 0°–180° interval, so its tabular 270′ latitude rule produces a positive latitude. This is a model trace, not proof that the actual historical node or physical plane was established. The Swiss mean node is an analytical model, not a direct measured quantity. The full trace includes the Swiss true node as a separate model reference.

## Phase roots and clock

| Event | Nominal time |
|---|---|
| SS true opposition | 18:36:44, source axis interpreted as UT-like |
| Swiss Lahiri true opposition | 20:20:21 UTC |
| ESA photograph | 21:03 UTC |

The SS phase root is **103.612 minutes earlier** than Swiss under that clock interpretation. The root's numerical phase residual is below 10⁻⁷ degree; this checks the solver against its own model, not the accuracy of its underlying ephemeris or epoch.

Swiss's modeled TT−UT at the image is **69.126 seconds**. As a sensitivity test only, sampling the unchanged source at UT plus that interval changes its relative phase by **+0.008852°**, much less than the +0.802508° phase difference. TT−UT alone therefore does not explain the phase gap in this specific test; it does not rule out another calendar, epoch or clock convention. The source axis already contains a declared meridian offset and must not receive an additional Ujjain offset without validating its time-axis semantics.

## Shadow and latitude

At the source opposition the selected SS shadow diameter is **74.257′**, Moon diameter **29.180′**, totality threshold (half-difference) **22.538′**, and outer-overlap threshold (half-sum) **51.719′**. The ±6-hour sampled source window, using the existing linear Moon/node motion contact path, finds a local minimum separation of **26.537′**, leaving a **+3.999′** totality margin. At ESA's time the fixed-opposition-diameter diagnostic gives separation **70.584′**, or **18.866′ outside** the overlap threshold. Fixed diameters, finite sampling and UT-like clock are explicit limitations, not independently observed contact calculations.

The source has a nonzero latitude even at its own opposition: **+26.634′**, above its 22.538′ totality threshold there. At Swiss opposition the source latitude is **+22.560′**, versus Swiss **+6.339′**, while source phase has already advanced +0.796°. This separates phase and latitude as contributing diagnostics; it does not uniquely assign the cause to lunar mean motion, a pāta phase or rate, historical clock, inclination, reference plane or an implementation error. The [previous counterfactual](SS_2018_LAHIRI_FRAME_CHECK.md) confirms that reference inputs can change classification but they are mixed-model sensitivity tests, not SS-derived fixes.

## Tests and disposition

The new structured trace logs mean positions, manda corrections, node, source and Swiss relative angles, latitude, root residuals, shadow thresholds and the clock sensitivity. Automated checks recompute angular identities, phase roots and shadow thresholds; they also reproduce the published JSON. These validate the traced arithmetic and selected interfaces, **not** all SS readings, physical frame equivalence, or observational accuracy. A source-grounded worked example that fails at a specific stage, or independently timed and calibrated geometry, is still required to justify a code correction. The 2018 totality mismatch is not claimed as resolved.

```sh
PYTHONPATH=optimized SS_SWISS_EPHE_PATH=/path/to/ephe python benchmarks/ss-2018-lahiri-stage-trace.py --log /tmp/ss-2018-stage-fresh.jsonl --output /tmp/ss-2018-stage.json
PYTHONPATH=optimized python -m unittest discover -s tests -p 'test_ss_2018*py'
```

Use a fresh log path; the [machine-readable trace](SS_2018_LAHIRI_STAGE_TRACE.json) records all three sample instants and assumptions.
