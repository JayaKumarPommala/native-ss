# Kali-origin phase root and SS IV shadow window: 2026

## Outcome

The 2026 discrepancies remain **open**. A source phase root and its shadow geometry were traced from the repository's Kali axis using the SS revolution counts and explicitly selected jyā readings. NASA is an external comparison only; neither its reference state nor its sizes were fed into the source. The source constants and the baseline are unchanged, no observer location or Swiss ephemeris was used, and no fresh manuscript collation is claimed. NASA's eclipse sheets are model predictions, not measured contact records. R94's nominal time axis is treated as UT-like for comparison and has not been independently established as a historical time conversion.

A separate concrete source-search limitation was identified and addressed with an **opt-in bounded window audit**: non-overlap at opposition and IV fixed-point `NO_SEED` do not imply that no contact exists later. This new search uses existing IV.18–20 source geometry and IV.14–15 latitude propagation. It supplements rather than changes the legacy source stream. Its finite grid is not a global absence certificate: off-grid tangencies, multiple minima, contacts outside the window or multiple roots inside one grid cell can be missed.

## Trace from Kali 0

Under the repository's creation-count convention, Kali 0 gives mean Sun 0°, mean Moon 0°, solar mandocca 77.13°, lunar mandocca 90° and lunar pāta 180°. With the selected `UNVE_R94_DECLARED` jyā manda calculation, the modeled true Moon-minus-Sun separation is approximately 2.925136°, not zero. These are model initial conditions, not proof of a physical conjunction or independently verified epoch date. SS I discusses mean conjunction and the different apsis/node treatment; SS II.44–45 describes the single manda step for luminaries. See [SS I with Burgess translation](https://www.swaveda.com/texts/surya-siddhanta/1/) and [SS II.44–45](https://indike.org/pramana/in.astro.siddhanta.early.suryasiddhanta.2.44).

For each 2026 source opposition, the audit computes each exact rational mean phase by both `(creation days + elapsed since Kali) × source rate` and `Kali phase + elapsed × source rate`. All five phase pairs match exactly under the implementation's own count laws. The mean Moon–Sun difference plus the separate selected lunar and solar manda corrections matches the true-longitude difference. The phase root is also checked by a separate local bracket on the corrected Sun/Moon longitudes; its root agrees with the session root within 0.01 seconds in the two samples. This is an internal software and arithmetic consistency check using the same source model, not an independent astronomical certification.

## Shadow geometry and NASA reference

The source model uses selected II.47–49 source daily motions, source IV.1–5 lunar and shadow diameters, IV.14–15 node/latitude propagation and IV.18–20 planar shadow geometry. Its minimum is a locally refined minimum bracketed by a 5-minute grid across ±6 hours. NASA's August reported axis and radii apply to NASA's predicted greatest-eclipse instant and its own shadow convention, not exactly the same geometry or time as the source minimum.

| Event | Source opposition − NASA conjunction | Source outer contacts | Source inner contacts | NASA |
|---|---:|---|---|---|
| 3 March 2026 | −19m 33s | 09:26:19–13:10:21 | 10:29:09–12:07:31 | Total lunar eclipse |
| 28 August 2026 | −55m 17s | 01:30:27–05:14:35 | 02:33:36–04:11:25 | Partial lunar eclipse |

All source labels are nominal UT-like; NASA is UT. For August, the source local minimum separation is 3.634′ and its source inner containment threshold is 24.280′. Thus the source predicts totality at its own event. NASA's sheet reports axis 0.4647° (27.882′), umbral radius 0.6840° and lunar semidiameter 15′18.2″ at its predicted greatest eclipse, placing its axis outside its inner threshold of about 25.737′. This describes *where the models disagree*, not a proof that a particular source constant or formula is wrong. See [NASA's March prediction](https://eclipse.gsfc.nasa.gov/LEplot/LEplot2001/LE2026Mar03T.pdf), [NASA's August prediction](https://eclipse.gsfc.nasa.gov/LEplot/LEplot2001/LE2026Aug28P.pdf) and [SS IV with Burgess translation](https://indike.org/pramana/in.astro.siddhanta.early.suryasiddhanta.4).

## Contact-search limitation and opt-in improvement

An explicit **synthetic** source-geometry case uses lunar diameter 32′, shadow diameter 78′, source lunar longitude 168.22°, node 0°, lunar motion 13°/day, node retrograde 0.053°/day, and relative motion 720′/day. These values are test inputs, not replacements for any SS constant and not an observation. At opposition the latitude is 55.122′ while the external threshold is 55′, so IV.10–11 reports no overlap and the prior fixed-point routine returns `NO_SEED`. Nevertheless, the bounded IV.20 source window finds two post-opposition contact offsets of approximately 0.151 and 0.612 ghati. This verifies that skipping a whole event solely from an opposition-only screen is unsafe. It does **not** show that a 2026 eclipse was missed, and the bounded search may still miss sufficiently narrow events.

The new `r94_workflows.lunar_window_audit` accepts a **source opposition JD**, checks its source phase residual, and returns sampled external and internal roots, sampled-local minimum, thresholds and explicit limitations. It keeps the legacy `eclipse_pipeline` behavior unchanged. With `SS_II_47_49` and the jyā witness selected, its 2026 contact labels reproduce the prior source fixed-motion contacts to the reported second. Consequently this particular numerical change does not cure the 2026 discrepancies.

The broader phase-rate, reference-frame and node disagreement and the differences between the SS sūcī shadow and NASA's Danjon shadow conventions remain unresolved. No source-authenticated rule in the inspected material establishes that the numerical difference should be erased by changing an SS constant.

## Reproduce

```sh
PYTHONPATH=optimized python benchmarks/ss-kali-root-window-2026.py \
  --log /tmp/ss-kali-root-window.jsonl > /tmp/ss-kali-root-window.json
PYTHONPATH=optimized python -m unittest discover -s tests -p 'test_ss_lunar_window.py'
```

The detailed log path must not exist. It includes model dates and positions. Stored deterministic results: `SS_KALI_ROOT_WINDOW_2026.json`. Prior selected source workflow results: `SS_LUNAR_WORKFLOW_READINGS_2026.md`.
