# Kali-origin lunar pāta, mandocca and phase: August 2026

## Outcome

The native Kali-derived source model still predicts a total lunar eclipse on 28 August 2026, while NASA predicts partial. The trace separates phase and source-plane latitude at the same comparison instant, but does **not** establish a unique missing rule or an authorized fixed-constant correction. The SS constants, baseline, source phase/epoch and observer-free scope remain unchanged; no NASA state initializes the source and no Swiss data are used.

NASA's 2009 eclipse sheet contains model predictions and rounded coordinates, not direct geocentric observations. The SS R94 nominal JD labels are assumed comparable with UT for this diagnostic; the time mapping is not independently certified. The NASA equatorial coordinates rotated into the fixed SS plane do not guarantee a shared, physically exact reference frame. No fresh manuscript collation is claimed.

## Kali-origin checkpoints

Source positions are generated from the repository's exact full revolution-count law, not adjusted by NASA. The year rows are 00:00 on January 1 of the stated proleptic Gregorian year in the declared nominal coordinate. The August row is the source's own true opposition. Angles are in degrees in the source model's frame; entries are not NASA positions.

| Source time | Mean Sun | Mean Moon | Solar mandocca | Lunar mandocca | Lunar pāta |
|---|---:|---:|---:|---:|---:|
| Kali 0 | 0.000 | 0.000 | 77.130 | 90.000 | 180.000 |
| 1800-01-01 | 259.513 | 321.582 | 77.288 | 28.886 | 15.532 |
| 1900-01-01 | 257.664 | 254.668 | 77.291 | 137.035 | 240.315 |
| 2000-01-01 | 255.816 | 187.754 | 77.294 | 245.185 | 105.098 |
| Source opposition, 2026-08-28 03:23:09 nominal | 131.782 | 314.577 | 77.295 | 249.624 | 309.230 |

At the source opposition the Sun's manda correction is −1.778° and the Moon's is −4.573°. The resulting true Moon is 0.774° past the source node, giving source lunar latitude +3.647′ with the selected jyā. This is not a comparison of a source node with a separately measured NASA node. SS II.57 states the Moon-minus-node latitude relationship, while [Raṅganātha's IV.15 commentary](https://indike.org/pramana/in.astro.siddhanta.early.suryasiddhanta!ranganatha.4.15) describes advancing the node oppositely in contact iteration. The linked [SS II](https://indike.org/pramana/in.astro.siddhanta.early.suryasiddhanta.2) and [SS IV](https://indike.org/pramana/in.astro.siddhanta.early.suryasiddhanta.4) electronic witnesses include Burgess's historical translation.

## Source and NASA at NASA's greatest-eclipse time

At 04:12:49 UT, NASA's predicted greatest eclipse, the source is evaluated at the same nominal clock label. NASA's published geocentric Sun/Moon right ascension and declination are rotated into the fixed SS plane using the source jyā ratio `1397/3438`. `NASA relative latitude proxy` is rotated lunar latitude plus rotated solar latitude: an approximation to Moon versus antisolar axis, **not** an actual measured node or direct lunar ecliptic latitude. The solar latitude in this assumed plane is −0.228°, illustrating that the planes are not automatically identical.

| Coordinate at the shared label | Source | NASA-derived proxy | Source − proxy |
|---|---:|---:|---:|
| Moon–Sun longitude offset from opposition | +24.296′ | −2.547′ | +26.843′ |
| Latitude relative to shadow plane | +5.720′ | +27.773′ | −22.053′ |

At that label the NASA proxy's planar distance is approximately 27.89′, close to NASA's printed 27.882′ axis; this is an approximate cross-check, not a claim that the SS and NASA reference planes coincide. [NASA's August sheet](https://eclipse.gsfc.nasa.gov/LEplot/LEplot2001/LE2026Aug28P.pdf) reports partial eclipse and its own shadow/axis convention. Source versus reference components cannot uniquely distinguish node initialization, Moon longitude, rates, epoch, time convention or plane differences. The source's ±6-hour search finds its minimum close to its own earlier opposition, not at NASA's time.

## Source threshold check

At source opposition the fixed-source inner threshold is 24.280′ and the Moon-node distance is 0.774°. Inverting the same source jyā and fixed 270′ maximum latitude gives an instantaneous threshold of **5.159°** node distance; a change of **4.385°** in the argument would reach that threshold under these held-fixed assumptions. This is a diagnostic boundary, **not** a derived physical pāta, an instruction to shift a node, a proof of event-wide absence of totality or an adjustment to a constant. The Moon–node argument depends on both the corrected Moon and the pāta.

NASA's separate axis and radii are based on its own time and Danjon-shadow convention. The different source and reference longitude and latitude components show why removing the approximately 55-minute root lead alone is not evidence that the source latitude and shadow geometry will agree. No single cause is authenticated or corrected by this comparison.

## Reproduce

```sh
PYTHONPATH=optimized python benchmarks/ss-kali-august-pata-trace.py \
  --log /tmp/ss-kali-august-pata.jsonl > /tmp/ss-kali-august-pata.json
PYTHONPATH=optimized python -m unittest discover -s tests -p 'test_ss_kali_august_pata_trace.py'
```

The JSONL file must not exist and contains derived dates and positions. Reproducible data: `SS_KALI_AUGUST_PATA_TRACE_2026.json`. This report uses NASA only as a post-hoc external reference; prior source root and contact-window limits are in `SS_KALI_ROOT_WINDOW_2026.md`.
