# Four eclipse timing and frame controls

**Result: timing and historical frame remain unresolved.** For this run, changing only the lunar node branch does not change the computed opposition time; independently switching the two available jyā witnesses changes it by less than 10 seconds across these four events. The previously reported tens-of-minutes differences therefore cannot be removed by either tested change alone. No SS constant, baseline or physical frame was adjusted, and no source-supported implementation defect was found in these controls.

## Source and frame

[SS I.53–58](https://indike.org/pramana/in.astro.siddhanta.early.suryasiddhanta.1) gives mean motion, apsides and node rules; [II.34–39](https://indike.org/pramana/in.astro.siddhanta.early.suryasiddhanta.2) gives manda correction; [III.9–12](https://indike.org/pramana/in.astro.siddhanta.early.suryasiddhanta.3) relates ayana-corrected positions to equinox/solstice geometry. [Raṅganātha III.10](https://indike.org/pramana/in.astro.siddhanta.early.suryasiddhanta!ranganatha.3.10) discusses the ecliptic and equatorial intersection. These texts support the traditional geometrical relationships; they do not uniquely identify the NASA J2000 or 2023 trial plane with the SS physical plane.

Applying the **same additive longitude-zero change** to both the source Moon and Sun cancels from their difference. The program checks this source identity with the existing source ayana in every sampled state. This is an algebraic frame check, **not** proof that two differently tilted reference planes agree or that the SS-to-UT clock is authenticated. The [V2 frame guard](SS_FRAME_GUARD_FOUR_ECLIPSES.md) detects a nonzero reference solar latitude inconsistent with the caller's stated uncertainty; zero solar latitude is necessary but does not certify the full frame.

## Phase decomposition at NASA opposition

The source reference anchor is the existing 28 October 2023 **NASA-model-derived**, Sun-aligned trial state. The NASA 2023 Saros reference supports the ascending branch, not an independent measured SS branch. Four NASA times select the event windows; the source is initialized only at the earlier reference state and all SS rates remain unchanged. NASA eclipse and 2023 anchor states are related calculated products, not independent observations. Source nominal JD is assumed UT-like only for comparison. The target opposition geometry, physical frame and apparent/geometric conventions remain qualified.

At each NASA-predicted opposition the existing SS arithmetic satisfies:

`true Moon − true Sun − 180° = (mean Moon − mean Sun − 180°) + Moon manda − Sun manda` (modulo 360°).

| Event | Mean phase − 180° | Moon manda | Sun manda | True phase − 180° | Source opposition − NASA |
|---|---:|---:|---:|---:|---:|
| 2024-09-18 | -0.8285° | -1.6123° | -2.1086° | -0.3323° | +35.97 min |
| 2025-03-14 | -0.8632° | +3.4895° | +2.0503° | +0.5760° | -73.12 min |
| 2025-09-07 | +2.6075° | -4.5766° | -1.9786° | +0.0095° | -1.07 min |
| 2026-08-28 | +3.2938° | -4.5925° | -1.7788° | +0.4801° | -58.89 min |

The net phase residual changes sign and magnitude across the events. The component identity is a consistency check; NASA does not supply separate, directly comparable SS mean and manda components, so this table cannot identify which term causes the model–reference difference. A source root agreement is not a measurement of actual sky accuracy.

## Finite controls

| Test | Result in the four sampled events | Meaning |
|---|---|---|
| Ascending versus descending latitude branch, same earlier phase input | Opposition-time difference **0 seconds** | In this implementation node initialization affects latitude and eclipse geometry, not the Sun–Moon longitude phase root. This does not establish which branch is physical. |
| Declared Raṅganātha versus GRETIL jyā witnesses, each initialized from the same earlier reference state | Opposition-time differences about **2.58, 5.15, 6.23 and 9.49 seconds** | These two particular source table choices alone do not erase the larger discrepancies. They are not a full manuscript or rounding audit. |
| Evaluate source at ±74–75 seconds, the NASA sheets' rounded ΔT scale | True relative phase changes by at most **0.684′** | This is a source sensitivity experiment, not a physical conversion from SS nominal time to UT or proof of the actual time-scale uncertainty. |
| Apply the same source ayana to both luminaries | Relative phase unchanged to numerical tolerance | A common in-plane zero shift cannot change the opposition root. A tilted plane is a different issue. |

No permanent alternative branch, clock offset, modified source rate, NASA-derived constant or new eclipse formula is installed. The NASA-reference input changes runtime initial phase and node as documented in the guarded workflow; this is not a Kali-origin-only prediction and is not independently observed.

## What would settle the remaining question

A separate measured geocentric anchor with a validated time scale, frame and lunar direction is still needed to establish whether the runtime state is physical. An independent, fully specified SS/commentary worked phase example could identify a demonstrated implementation error. Without such evidence we cannot say that the residual is caused by a particular SS rule, or guarantee that the four modern eclipse times can be reproduced without changing the model or its inputs. The bounded acceptance status remains open; this control does not restart an unconstrained search.

The four NASA reference sheets are [2024 Sep 18](https://eclipse.gsfc.nasa.gov/LEplot/LEplot2001/LE2024Sep18P.pdf), [2025 Mar 14](https://eclipse.gsfc.nasa.gov/LEplot/LEplot2001/LE2025Mar14T.pdf), [2025 Sep 07](https://eclipse.gsfc.nasa.gov/LEplot/LEplot2001/LE2025Sep07T.pdf), and [2026 Aug 28](https://eclipse.gsfc.nasa.gov/LEplot/LEplot2001/LE2026Aug28P.pdf). They are predictions, not measured contact times.

## Reproduction

```sh
PYTHONPATH=optimized python benchmarks/ss-frame-timing-four-controls.py --log /tmp/ss-frame-timing-four-new.jsonl
PYTHONPATH=optimized python -m unittest discover -s tests -p 'test_ss_frame_timing_four_controls.py'
```

The [JSON output](SS_FRAME_TIMING_FOUR_CONTROLS.json) includes each input, component, source time and control difference. The diagnostic log records each branch and witness. No Swiss data or observer site is used.
