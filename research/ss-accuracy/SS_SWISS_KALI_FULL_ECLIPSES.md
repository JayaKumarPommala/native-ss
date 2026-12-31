# Swiss-at-Kali five-state eclipse test

**Result: this initialization does not pass the 2000–2026 eclipse checks.** This experiment initializes mean solar and lunar phases, solar and lunar apsides, and lunar mean node at the existing nominal Kali 0, propagates unchanged SS rates, and compares source syzygies with Swiss eclipse maxima. It does not prove that 3102 BCE was an observed conjunction, nor certify contact times, global solar visibility, or future eclipses.

## Starting state and provenance

The cached Swiss 2.10.03 files `seplm36.se1` and `semom36.se1` cover Kali 0. The files `sepl_18.se1` and `semo_18.se1` cover 2000–2027. Their SHA-256 checksums and links to the upstream file distribution are recorded in [the preceding pilot](SS_SWISS_KALI_PILOT.md). Calls check the returned SWIEPH flag and reject Moshier fallback, but **this does not prove the Swiss lunar mean node and mean apogee are derived from those files**: Swiss documents separate analytical routines for these points, whose stated adjustment range does not cover 3102 BCE. Their ancient extrapolation is not independently certified. The mean solar apogee is obtained by `nod_aps_ut` with mean mode; that function does not return a backend flag, so its underlying backend is not independently attested by this script. Swiss eclipse-search APIs likewise do not report backend flags, though the relevant Swiss files are present. See [initialization sensitivity trace](SS_SWISS_KALI_INIT_TRACE.md).

The source epoch JD 6355425127/10800 is assumed UT-like. Swiss ecliptic-of-date apparent values are mapped to the source longitude origin by a common +55.482044° rotation, choosing the source's native epoch mean-solar longitude as the arbitrary true-Sun origin. This is an engineering alignment; a common zero shift does not prove the planes or apsidal definitions coincide. Swiss mean apogees are mapped to SS mandoccas, and Swiss mean node to SS pāta; these representational equivalences are assumptions. Mean Sun and Moon are inverted through the existing selected SS jyā manda equation to reproduce the shifted Swiss true longitudes. Initial longitude residuals are below 10⁻⁷°. Historical ΔT, reference plane, source clock and apparent/geometric conventions are unresolved.

State offsets in degrees: Sun mean −2.091737; Moon mean +4.282970; solar mandocca −5.271899; lunar mandocca +10.417069; lunar pāta +22.566524. These are experiment-only initial-condition offsets, not altered SS constants or a change to the native Kali baseline. The SS fixed lunar-latitude amplitude is not changed; matching the node and Moon does not guarantee a matching initial latitude.

## Comparison: 2000–2026

The run searched each year's source new and full moons, then paired each Swiss eclipse maximum with its nearest same-year source phase. All 121 Swiss events found a same-year phase within two days; that is only a matching-window result, not a successful eclipse prediction. Comparing phase root to greatest eclipse is not an equivalent observable and includes geometric displacement as well as timing and model differences.

| Reference cases | Count | SS phase minus Swiss maximum: mean | RMS | Source classification at paired phase |
|---|---:|---:|---:|---|
| Swiss solar eclipses | 60 | −767.4 min | 779.8 min | 52 outside source instantaneous conjunction envelope; 8 not excluded |
| Swiss lunar eclipses | 61 | −771.8 min | 785.0 min | 60 no source umbral overlap at opposition; 1 source partial or contained overlap |

Of the 61 Swiss lunar events, 40 are umbral and 21 penumbral. **None of the 40 Swiss umbral events has source umbral overlap at its paired SS opposition.** The one source overlap is paired with a Swiss penumbral eclipse. The source algorithm does not test penumbral lunar eclipses. The solar result is only an instantaneous conjunction bound, not a complete global solar shadow/visibility search; outside that bound at conjunction does not alone rule out contact at another time.

The source checks also fail all four 2026 Swiss cases: the February and August solar cases lie outside the SS instantaneous conjunction bound, and the March and August lunar cases have no SS umbral overlap at the paired opposition. NASA independently lists the same four 2026 eclipse types in its calculated [2026 catalog](https://eclipse.gsfc.nasa.gov/OH/OH2026.html). This is a calendar/type cross-check, not observed contact data.

## Source candidates for 2027

| SS source phase, nominal UT-like | Source result | Lunar latitude |
|---|---|---:|
| 7 Mar 18:46 | New Moon: not excluded by instantaneous solar envelope | −5.05′ |
| 31 Aug 07:14 | New Moon: not excluded by instantaneous solar envelope | +7.72′ |

These are **candidates, not predicted solar eclipses**; a global moving-shadow intersection and visibility calculation have not been demonstrated. No source lunar umbral candidates were found for 2027. The run has no penumbral classifier and cannot predict or rule out the three penumbral lunar eclipses in [NASA's 2027 predicted catalog](https://eclipse.gsfc.nasa.gov/OH/OH2027.html). NASA also predicts solar eclipses on 6 February and 2 August. The paired SS phases for those dates lie outside the instantaneous envelope, and occur respectively about 939 and 611 minutes before the Swiss greatest eclipses; this is not a contact-time comparison.

## Reproduce

```sh
PYTHONPATH=optimized SS_SWISS_EPHE_PATH=/path/to/ephe python benchmarks/ss-swiss-kali-full-eclipses.py --log /tmp/ss-swiss-kali-full.jsonl --output /tmp/ss-swiss-kali-full.json
PYTHONPATH=optimized python -m unittest discover -s tests -p 'test_ss_swiss_kali_full_eclipses.py'
```

The [machine-readable result](SS_SWISS_KALI_FULL_ECLIPSES.json) contains each reference maximum, paired SS phase, phase residual, source latitude, candidate list, flags and state offsets. JSONL diagnostics trace source root and intersection stages. Two focused tests passed: experiment offsets preserve source rates/baseline and the phase solver respects the offsets. Swiss files are not committed. The validation does not establish observational accuracy, and no arbitrary post-epoch fitting has been applied.
