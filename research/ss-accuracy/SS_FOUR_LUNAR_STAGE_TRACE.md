# Four recorded lunar eclipses: source-stage trace

## Result

The four classification disagreements remain **unresolved**. The selected SS implementation's lunar node and mandocca clocks, single manda correction, jyā latitude, lunar diameter and umbral diameter are internally consistent with independently invoked source-rule functions at the same source-model opposition. The checks use shared source constants and a shared table: they test wiring, arithmetic and signs, not independent astronomical accuracy or every possible interpretation of the text.

No code or source-authenticated reading was found in this audit that justifies changing the received constants or forcing a match to the photographs. The Kali origin, baseline and existing source calculation are unchanged. NASA-published event reports and photographs are external classification evidence; NASA's predicted greatest-eclipse times select search windows only. No modern ephemeris initializes or corrects source state.

## Source chain and source-model values

The source chain uses [SS I](https://indike.org/pramana/in.astro.siddhanta.early.suryasiddhanta.1) for the mean revolution clocks, [SS II.34–45 and II.57](https://indike.org/pramana/in.astro.siddhanta.early.suryasiddhanta.2) for the single lunar manda correction and Moon–node latitude, and [SS IV.1–15](https://indike.org/pramana/in.astro.siddhanta.early.suryasiddhanta.4) for eclipse geometry. [Raṅganātha II.57](https://indike.org/pramana/in.astro.siddhanta.early.suryasiddhanta!ranganatha.2.57) treats the lunar node as obtained and uses the radius in the lunar latitude calculation; [Raṅganātha IV.15](https://indike.org/pramana/in.astro.siddhanta.early.suryasiddhanta!ranganatha.4.15) explains the node's contrary motion and repeated contact calculations. This is one declared electronic/source witness, not fresh manuscript authentication.

The trace uses the existing `UNVE_R94_DECLARED` tabular-jyā witness, its original rates and Kali-zero phases: lunar pāta 180° and lunar mandocca 90°. Values are source-model values at each **source opposition**, in its own longitude frame; they are not observed node, apsis or latitude measurements.

| Event | Source lunar pāta | Source mandocca | Source manda correction | Signed nearest-node distance | Source latitude |
|---|---:|---:|---:|---:|---:|
| 18 Sep 2024 | 346.797° | 170.653° | −1.585° | −15.922° | −74.047′ |
| 14 Mar 2025 | 337.413° | 190.380° | +3.532° | −7.825° | +36.771′ |
| 7 Sep 2025 | 328.007° | 210.152° | −4.577° | −7.485° | −35.189′ |
| 28 Aug 2026 | 309.230° | 249.624° | −4.573° | +0.774° | +3.647′ |

“Nearest-node distance” folds the Moon–pāta argument about either node to −90°…+90°. Latitude sign depends on the actual node branch, so opposite branches with the same folded sign can have opposite latitude signs. The versioned JSON additionally records lunar mean and true longitudes, solar position, jya, corrected epicycle, bhujāphala, true motions, corrected solar diameter, Earth's corrected diameter and the shadow taper. No values are inserted from NASA.

Each source row checks (1) node and apsis from Kali-zero phase plus their source rates, (2) the single manda equation against the separately invoked SS II correction, (3) mean plus manda against true longitude, (4) lunar latitude against the separately invoked II.57 rule, and (5) disk/shadow diameters against the separately invoked IV.1–5 functions. Maximum residual is below `0.00001` in the units recorded in JSON; floating arithmetic and shared implementations mean these are internal consistency tests, not validation against the sky.

## Where the source result crosses its own boundary

At source opposition, IV.10–12 compares latitude with the half-sum and half-difference of the source Moon and shadow diameters. Applying SS II.33 inverse jyā to these thresholds yields source nearest-node distances. The final column is the **minimum change in absolute nearest-node distance to reach the stated boundary, with all other source values frozen**. It is an illustrative sensitivity, not a required physical correction, a proposal to change a node/constant, an independently derived observation, or a proof of the entire event classification.

| Event | Reported type / source type | Inner boundary | Outer boundary | Held-fixed distance to relevant boundary |
|---|---|---:|---:|---:|
| 2024-09-18 | Partial / no umbral overlap | 6.065° | 13.542° | 2.380° toward outer boundary |
| 2025-03-14 | Total / partial | 4.822° | 11.245° | 3.002° toward inner boundary |
| 2025-09-07 | Total / partial | 5.709° | 12.844° | 1.776° toward inner boundary |
| 2026-08-28 | Partial / total | 5.159° | 11.781° | 4.385° toward inner boundary |

These values explain which source threshold is crossed incorrectly relative to each external classification. They do not separate an error in Moon longitude from an error in node longitude: only their difference enters the latitude rule. Nor do they establish whether source shadow size, source time reference, or reference-plane differences contribute. The preceding [bounded contact-window audit](SS_RECORDED_LUNAR_2024_2026.md) gives the source minima and identifies the photographs. The 2024 source minimum was outside its outer boundary in its ±3-hour search; the other three source minima retained their stated partial or total classifications. The search can miss off-window cases and exact tangencies.

## Tests and reproducibility

```sh
PYTHONPATH=optimized python benchmarks/ss-four-lunar-stage-trace.py \
  --log /tmp/new-four-lunar-trace.jsonl > /tmp/four-lunar-trace.json
PYTHONPATH=optimized python -m unittest discover -s tests -p 'test_ss_four_lunar_stage_trace.py'
```

The JSONL path must be new. The [complete stage output](SS_FOUR_LUNAR_STAGE_TRACE.json) records all intermediate values, identity residuals, boundary inversions and qualifications. The test checks all four log entries, source identity residuals and forward/inverse jyā consistency. No Swiss data, reference-derived source initialization, observer location, altered constants or new eclipse formula were used. Evidence needed to identify a unique correction remains outstanding: independently timed/positioned lunar data in a reconciled frame and an SS/commentary reading that actually specifies the correction.
