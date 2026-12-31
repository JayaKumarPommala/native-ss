# Four lunar eclipses: relative longitude and pāta reference audit

## Outcome

All four source classification discrepancies remain **unresolved**. The audit compares the Kali-initialized source with independently published NASA *model-predicted* geocentric Sun–Moon coordinates at the NASA-predicted greatest eclipse. It does not use NASA to initialize, shift or calibrate the source. It isolates relative phase and a conditional latitude proxy; it cannot uniquely separate Moon longitude from lunar pāta or establish a source-authenticated correction.

Using the SS II.28 declination-jyā ratio `1397/3438` to rotate the NASA coordinates into an **assumed** SS plane, and using the SS II.57 jyā latitude law to invert a shadow-latitude proxy, the branch nearest the source has an argument 3.17°–4.69° greater than the source across these four events. This is a pattern in a conditional proxy, **not a measured node error, a fitted parameter, a new rule or an authorized phase adjustment**. There are two inverse branches; choosing the nearest one is only a diagnostic, not proof that this branch is physically correct.

## Source and reference data

The source model retains the exact Kali-origin phases and revolution rates and the declared `UNVE_R94_DECLARED` jyā witness. [SS II.57](https://indike.org/pramana/in.astro.siddhanta.early.suryasiddhanta.2) and [Raṅganātha II.57](https://indike.org/pramana/in.astro.siddhanta.early.suryasiddhanta!ranganatha.2.57) supply the chosen Moon–node latitude reading. [SS IV.6–15](https://indike.org/pramana/in.astro.siddhanta.early.suryasiddhanta.4) describes opposition, latitude and eclipse geometry. The selected electronic commentarial reading is not a fresh manuscript collation.

NASA's printed right ascension and declination at predicted greatest eclipse were visually transcribed from the primary NASA sheets for [2024 Sep 18](https://eclipse.gsfc.nasa.gov/LEplot/LEplot2001/LE2024Sep18P.pdf), [2025 Mar 14](https://eclipse.gsfc.nasa.gov/LEplot/LEplot2001/LE2025Mar14T.pdf), [2025 Sep 7](https://eclipse.gsfc.nasa.gov/LEplot/LEplot2001/LE2025Sep07T.pdf), and [2026 Aug 28](https://eclipse.gsfc.nasa.gov/LEplot/LEplot2001/LE2026Aug28P.pdf). These printed coordinates are rounded predictions from NASA's stated ephemeris, **not measured node longitudes**. The separate photographic sources and their limitations are in [the recorded-eclipse audit](SS_RECORDED_LUNAR_2024_2026.md). No stars or Swiss values are compared.

As a transcription check, the angular distance between the NASA Moon and the anti-Sun direction was calculated directly from the printed equatorial coordinates and compared to the NASA sheet's printed shadow-axis distance. All four differ by at most 0.012 arcminute; rounded coordinates and the printed axis constrain, but do not eliminate, transcription or frame error.

## Comparison at the same nominal clock label

The source is evaluated at the NASA sheet's greatest-eclipse UT label **as if** the source nominal JD were UT. That equivalence is not independently certified. NASA equatorial coordinates are rotated to a plane using only the stated SS declination ratio; the NASA equator and the source reference frame are assumed compatible, not proven identical. Reference phase is the Moon–Sun longitude difference less 180°. The reference shadow-latitude proxy is projected Moon latitude plus projected Sun latitude; it approximates latitude relative to the antisolar shadow axis, not the Moon's exact source-plane latitude or its node.

| Event | Source − reference relative phase | Source latitude − reference shadow-latitude proxy | Nearest conditional inverse-jyā argument minus source argument |
|---|---:|---:|---:|
| 18 Sep 2024 | −21.71′ | −15.56′ | +3.415° |
| 14 Mar 2025 | +33.08′ | +14.86′ | +3.169° |
| 7 Sep 2025 | −1.26′ | −18.91′ | +4.029° |
| 28 Aug 2026 | +26.84′ | −22.05′ | +4.690° |

In September 2025, the source's relative phase is near the projected reference phase at this label, but its latitude still differs from the proxy. That rules out treating a small relative-phase residual as sufficient evidence of agreement; it does not rule out other time, frame or model errors.

The assumed plane is a material limitation: NASA's projected solar latitude is approximately −2.4′, +3.4′, −8.1′ and −13.7′ respectively. Thus projected Moon latitude alone is not equivalent to the reference's Moon-versus-shadow latitude, and even their sum is only a local proxy. Neither the table nor the inverse estimates an observed physical node.

## Why Moon and node remain coupled

In the selected source latitude rule the argument is `u = longitude(Moon) − longitude(pāta)`. Even under a hypothetical perfectly aligned frame and an exact reference `u`, an argument difference would satisfy `Δu = Δlongitude(Moon) − Δlongitude(pāta)`. One relative difference cannot uniquely solve both unknowns. The proxy further has two inverse-jyā branches and depends on the assumed fixed SS latitude amplitude; a source-compatible crossing time, independent lunar position/velocity information in a reconciled frame, or an authenticated commentary example is needed before attributing a correction to either component.

The four positive nearest-branch differences are recorded as a **sensitivity observation** only. No common offset was fitted, substituted or applied to the SS source. The source's absolute longitude zero is also not identified by relative phase alone. Its reference-plane, epoch and clock limitations remain open.

## Reproduce

```sh
PYTHONPATH=optimized python benchmarks/ss-four-lunar-relative-reference.py \
  --log /tmp/new-four-relative-reference.jsonl > /tmp/four-relative-reference.json
PYTHONPATH=optimized python -m unittest discover -s tests -p 'test_ss_four_lunar_relative_reference.py'
```

The JSONL path must be new. [Transcribed input](NASA_FOUR_LUNAR_GEOCENTRIC_INPUT.json) includes all NASA-sheet references and precision; [full machine-readable output](SS_FOUR_LUNAR_RELATIVE_REFERENCE.json) records both inverse branches, projected solar latitude, source state and axis checks. Regression tests verify both inverse branches and the angular transcription check. No SS constant, epoch, baseline, observer location, or source state was changed. Source calculations remain separate from all reference inputs.
