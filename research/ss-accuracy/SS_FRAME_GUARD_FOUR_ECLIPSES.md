# Frame guard for the observation-initialized lunar workflow

**Result:** The new `SS_OBSERVATION_HOLDOUT_V2` entry point prevents an initializer from silently using a reference Sun whose latitude is inconsistent with zero in the caller-declared source ecliptic. The earlier 24° sensitivity input is now rejected before source state initialization. This fixes a missing input-consistency guard; it does **not** establish the physical SS reference frame, validate the 2023 anchor as a measurement, or resolve the four eclipse timing discrepancies. SS constants and the baseline are unchanged.

## Source rule and software boundary

[SS II.28](https://indike.org/pramana/in.astro.siddhanta.early.suryasiddhanta.2) gives maximum-declination jyā 1397. The selected source table inversely associates it with 24°. [SS II.57 and Raṅganātha's commentary](https://indike.org/pramana/in.astro.siddhanta.early.suryasiddhanta!ranganatha.2.57) compute lunar latitude in relation to the source ecliptic and lunar pāta. The software's zero-Sun-latitude check is an engineering safeguard based on that model assumption; neither the modern vector preprocessing nor the API is represented as an independently authenticated SS procedure.

The V2 caller must supply, at the same exact anchor time and in the same explicitly declared frame:

- The existing Moon–Sun longitude difference, signed Moon latitude and node branch.
- The reference Sun's signed latitude, its uncertainty, its provenance and input type.
- The frame, time and uncertainty declarations required by the V1 holdout workflow.

When `abs(sun latitude) > declared uncertainty`, V2 returns `FRAME_INCONSISTENT`, no events and no initialized state. Missing solar evidence, mismatched instants or frame declarations, invalid values and invalid provenance are rejected. A result consistent with zero returns `ZERO_CONSISTENT_NOT_FRAME_CERTIFIED`: this is **one necessary condition only**. A plane through the Sun is not uniquely determined by the Sun alone; its alignment with the historical SS ecliptic, the source-to-UT mapping, provenance and uncertainty remain unverified. The requested uncertainty is caller-declared and is not propagated into the predictions.

To preserve earlier clients, the existing V1 APIs remain callable with their prior behavior; their API envelopes explicitly report `NOT_CHECKED_LEGACY_PROFILE_USE_SS_OBSERVATION_HOLDOUT_V2`. The lower-level historical functions remain available for compatibility, and do not claim that a frame guard has run. New integrations should use V2. The existing Kali-origin baseline and all source parameters remain untouched.

## 2023 reference-frame checks

The pilot uses the same 28 October 2023 [NASA eclipse sheet](https://eclipse.gsfc.nasa.gov/LEplot/LEplot2001/LE2023Oct28P.pdf), which supplies **modeled** Sun/Moon equatorial coordinates. Its Saros 146 series is classified by [NASA](https://eclipse.gsfc.nasa.gov/LEsaros/LEsaros146.html) as an ascending-node series. This is a reference-based branch, not an independently measured SS-frame branch.

The trial reference-plane construction uses the modeled Sun and the equatorial x-axis; its tilt is approximately 23.4383°. This is a reference-side geometrical construction, **not** a substituted SS obliquity. The alternative rotates the same reference vectors using the source table's 24° inverse. Both use an **assumed 0.05′ engineering uncertainty** solely to exercise the guard; this is not a measured uncertainty or an SS constant.

| Reference input | Reference Sun latitude | Reference Moon latitude | V2 decision |
|---|---:|---:|---|
| Sun-aligned trial plane | 0.000′ by construction | +55.914′ | Zero-consistent; physical frame not certified |
| 24° reference projection | +19.401′ | +36.555′ | **Rejected before initialization** |

In the 24° projection, treating +36.555′ as the Moon's latitude while silently forcing the reference Sun to zero mixes frames. The reference Moon and opposite-Sun directions instead remain separated by about **56.181′** in three dimensions, independent of an orthogonal coordinate rotation. No correction is made by simply replacing the Moon's latitude with a fitted number.

## Four eclipses: guarded trial

Using the **Sun-aligned reference trial** as input, the NASA ascending-branch reference and four NASA-selected event windows, the unmodified source model produces the following. NASA's 2023 coordinates and the later NASA outcomes are related modeled reference products; this is not independent measurement validation. The window selection is not a blind search of all eclipses, and the source nominal clock is only assumed UT-like. The source minimum is bounded to ±3 hours and can miss off-window minima or tangencies.

| Eclipse | NASA classification | Guarded SS bounded result | SS opposition − NASA |
|---|---|---|---:|
| 2024-09-18 | PARTIAL | PARTIAL_OR_CONTAINED_OVERLAP | +35.97 min |
| 2025-03-14 | TOTAL | TOTAL_UMBRAL_OVERLAP | -73.12 min |
| 2025-09-07 | TOTAL | TOTAL_UMBRAL_OVERLAP | -1.07 min |
| 2026-08-28 | PARTIAL | PARTIAL_OR_CONTAINED_OVERLAP | -58.89 min |

All four categories match in this conditional reference pilot. `PARTIAL_OR_CONTAINED_OVERLAP` is mapped to NASA partial only after checking the calculated umbra is not smaller than the Moon. The source phase offsets remain sizeable for March 2025 and August 2026. Passing the solar-zero check does not solve the historical frame, timing, node rate, observational uncertainty or shadow-convention questions. The earlier invalid 24° sensitivity's classifications are not presented as valid predictions.

NASA references: [2024 Sep 18](https://eclipse.gsfc.nasa.gov/LEplot/LEplot2001/LE2024Sep18P.pdf), [2025 Mar 14](https://eclipse.gsfc.nasa.gov/LEplot/LEplot2001/LE2025Mar14T.pdf), [2025 Sep 07](https://eclipse.gsfc.nasa.gov/LEplot/LEplot2001/LE2025Sep07T.pdf), [2026 Aug 28](https://eclipse.gsfc.nasa.gov/LEplot/LEplot2001/LE2026Aug28P.pdf).

## Reproduce

The [V2 API example](../../examples/ss_reference_lunar_holdouts_v2.json) uses `EPHEMERIS_REFERENCE`, not `MEASURED`; its uncertainty is a demonstration assumption. Real users must provide same-frame, same-time solar evidence and a documented uncertainty. The [JSON trace](SS_FRAME_GUARD_FOUR_ECLIPSES.json) contains both frame results, source phase, node, latitude and decisions.

```sh
PYTHONPATH=optimized python benchmarks/ss-frame-guard-four-eclipses.py --log /tmp/ss-frame-guard-new.jsonl
PYTHONPATH=optimized python -m unittest discover -s tests -p 'test_ss_frame_guard_four_eclipses.py'
```
