# SS 2026 lunar phase and shadow trace: coverage and limitations

## Outcome

The discrepancies remain unresolved. This audit follows both the native Kali state and a separate March NASA-reference-initialized state. It changes no source constant, baseline file, or observer location. It uses NASA as an external reference and does not use Swiss Ephemeris. NASA publishes model predictions, not measured contact observations; its 2009 eclipse sheets use a specified Danjon shadow rule. The source's Julian-date axis is nominal and its direct identification with UT is a comparison assumption.

All 14 chapters, every commentary reading and all conditions have **not** been independently authenticated for this active eclipse calculation. Executable bindings or tests elsewhere do not establish that a rule is called by this workflow, nor that its manuscript interpretation and astronomical accuracy are certified. The following is a scoped call-path audit, not a claim of exhaustive textual collation.

## What this workflow actually uses

| Stage | Active implementation and source context | Coverage and limitation |
|---|---|---|
| Epoch and mean motion | `r94_workflows.Core.reduced` and `phase_from_creation`; SS I epoch and revolution interpretation | Kali-derived nominal phases and fixed mean rates; an independently established physical Kali epoch and nominal-UT mapping are not demonstrated. The diagnostic anchored scenario adds March reference phase offsets and is not an independent epoch validation. |
| Solar/lunar mandocca and manda | `Core.corrected` and `Core.manda_correction`; selected `UNVE_R94_DECLARED` jyā witness | Both luminaries and their source apsides enter; sampled daily true motion uses centered finite differences. Internal routine agreement is not independent manuscript verification, and other readings are not exhausted. |
| Syzygy | `Session.events('FULL_MOON')`, Moon–Sun separation 180°; SS IV.7–8 | Bounded sign-bracket root on the source axis; monotonicity is checked only at its sampling grid. NASA's ecliptic conjunction and greatest eclipse are different instants and must not be compared interchangeably. |
| Lunar pāta and vikṣepa | `Core.corrected('Rahu')`, `lunar_latitude_for_core`; SS I.68–70 and II.57 | True Moon minus source node and selected jyā enter. The 270′ maximum and fixed source rate are unchanged. The NASA-reference rotation into an SS plane is an approximation. |
| Disk and umbral size | `ss_geometry_disks.disks`; SS IV.1–5 | Uses source true/mean solar and lunar motion, sūcī, taper, and mean diameters. The NASA Danjon shadow and source umbra need not represent identical definitions. |
| Eclipse overlap | `point` and `_lunar_classification`; SS IV.10–11 geometry | At arbitrary times uses planar center distance; classification at a particular instant is not the classification of the entire event. Tangency conventions are explicit computational interpretations. |
| Contact search | `lunar_contacts`; compare `ss_source_eclipse_rules.refine_durations` IV.12–15 | Sampled ±4-hour sign-bracket search (5-minute grid) and existing IV fixed-point implementation agreed in the previous four cases. Search can miss off-grid tangencies; no sampled contacts does not prove absence globally. IV fixed-point callback interpretation is not uniquely authenticated. |
| Other rules | IV.18–26 and chapter V local solar circumstances are available separately | Not all are called by this geocentric lunar audit. Penumbral contacts, observational visibility, arbitrary locations, solar global classification and all commentary variants are not established here. |

## Results

Values below use each NASA sheet's greatest-eclipse instant for the snapshot. Signed inner clearance is the source-plane center separation minus (umbra radius − lunar radius); a negative number means inner containment *at that instant*. NASA clearance is computed from its published axis and angular radii, subject to its sheet rounding. Source and NASA geometry are not identical conventions.

| Scenario | Eclipse | Source opposition − NASA ecliptic conjunction | Source inner clearance at NASA greatest | NASA inner clearance | Source totality contacts |
|---|---|---:|---:|---:|---|
| Native Kali | 3 March | −19.552 min | −17.409′ | −4.705′ | 10:29:08–12:07:32 nominal |
| Native Kali | 28 August | −55.283 min | +0.681′ | +2.145′ | 02:33:37–04:11:25 nominal |
| March reference initialized | 3 March | −0.402 min | −3.700′ | −4.705′ | 11:08:12–11:59:28 nominal |
| March reference initialized | 28 August | −36.150 min | +6.571′ | +2.145′ | No inner roots in sampled window |

The native August snapshot at NASA's greatest eclipse is partial in this construction even though its earlier source-calculated event has totality; this is a same-instant versus own-event distinction, not a resolution of the false totality. March initialization forces agreement with a NASA-derived March state by construction. Its August predicted conjunction is 36.15 minutes early; its U1 and U4 are 35.37 and 34.63 minutes early. Subtracting the conjunction-time difference from those contact residuals leaves +0.78 and +1.52 minutes respectively, an arithmetic comparison, not a correction applied to source output.

The March-initialized source has a 25.273′ inner radius versus 26.281′ from NASA-published sizes at greatest eclipse. Holding the source latitude and relative speed fixed while substituting NASA sizes only in a diagnostic chord calculation changes totality from 52.00 to 59.15 minutes, compared with NASA's 58.32 minutes. This sensitivity uses external values and is **not** an SS derivation, a change to the constants, or evidence that shadow size alone has been proven to cause the whole error. The actual source contact iteration gives 51m16s. NASA's shadow convention, frame, phase, speeds and time scales remain relevant.

The logger emits four `eclipse.phase_shadow.audit` records containing mean and manda contributions, time comparisons, geometry, thresholds and contact results. Logger payloads contain derived dates and positions. The run initially exposed a reserved `event` field collision in the new benchmark's own diagnostic record; the benchmark now nests its record under `audit`, and a test requires all four records to be valid JSON. This fix has no effect on source astronomy.

## Reproduction and evidence

```sh
PYTHONPATH=optimized python benchmarks/ss-phase-shadow-audit-2026.py \
  --log /tmp/ss-phase-shadow-2026.jsonl > /tmp/ss-phase-shadow-2026.json
PYTHONPATH=optimized python -m unittest discover -s tests -p 'test_ss_phase_shadow_audit_2026.py'
```

The log path must not already exist. A deterministic output snapshot is `SS_PHASE_SHADOW_AUDIT_2026.json`. Previous detailed sensitivity results are in `NASA_MANDA_SHADOW_TRACE_2026.json` and `SS_IV_CONTACT_AUDIT_2026.md`.

Sources: [SS IV Sanskrit and Burgess translation](https://indike.org/pramana/in.astro.siddhanta.early.suryasiddhanta.4), [SS II Sanskrit and Burgess translation](https://indike.org/pramana/in.astro.siddhanta.early.suryasiddhanta.2), [NASA March eclipse sheet](https://eclipse.gsfc.nasa.gov/LEplot/LEplot2001/LE2026Mar03T.pdf), [NASA August eclipse sheet](https://eclipse.gsfc.nasa.gov/LEplot/LEplot2001/LE2026Aug28P.pdf). The SS links are electronic editions, not a new manuscript collation.
