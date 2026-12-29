# SS 2026 Sun–Moon phase root audit

## Scope and reproduction

`SS_PHASE_ROOT_AUDIT_2026.json` traces all 25 source new/full moon roots in 2026 for both the continuous R94 baseline and the opt-in `UNVE_R94_DECLARED` jyā-manda path. Reproduce using:

```sh
PYTHONPATH=optimized python benchmarks/ss-phase-root-audit-2026.py --ephe-path /path/to/swiss/files
```

`--debug` logs each phase type, source root, reference timing residual and root-control difference to stderr; JSON remains on stdout. Missing Swiss files or backend fallback are errors. No observer location, star identity, fitted offset, constant change or baseline modification is involved.

The calculations use SS mean revolution counts and creation-derived Kali phases with the existing II.34–39 manda reconstruction; see [SS I.53–58](https://vishvasa.github.io/jyotiSham/observation/history/hindu/sUrya-siddhAntaH/sarva-prastutiH/01/) and [II.34–43](https://vishvasa.github.io/jyotiSham/observation/history/hindu/sUrya-siddhAntaH/sarva-prastutiH/02/). Swiss is a geocentric true-position, no-nutation computational reference, not an observation. The R94 Julian-date axis is nominal and its historic relationship to UT is an assumption. Longitudes are compared through Moon minus Sun at matching instants; this removes a common zodiac-zero rotation but not necessarily differing planes or time scales.

## Where the difference enters

At any instant the source phase relative to conjunction/opposition is the mean Moon–Sun phase plus lunar manda minus solar manda. Each term is in the JSON. At the baseline SS phase root:

| 2026 event | SS mean phase (°) | Lunar manda (°) | Solar manda (°) | Swiss phase at the same SS instant | SS minus Swiss phase time |
| --- | ---: | ---: | ---: | ---: | ---: |
| Feb 17 new Moon | +6.5524 | −4.9871 | +1.5652 | −0.593′ | −1.17 min |
| Mar 3 full Moon | −3.1377 | +5.0162 | +1.8784 | −10.500′ | −20.50 min |
| Mar 19 new Moon | +6.9184 | −4.8177 | +2.1007 | +2.073′ | +3.84 min |
| Aug 12 new Moon | −4.8927 | +3.5022 | −1.3905 | +8.798′ | +15.68 min |
| Aug 28 full Moon | +2.7966 | −4.5754 | −1.7788 | −27.484′ | −55.90 min |
| Sep 11 new Moon | −6.6960 | +4.6715 | −2.0245 | −12.523′ | −23.57 min |

The source terms sum to approximately zero by construction. The Swiss residual is the phase angle at that same instant and its independent root is bracketed within one day. A positive/negative residual does not uniquely identify which body is wrong: source longitude zero and individual solar/lunar errors cannot be separated from relative elongation alone. The phase bias changes sign over the year; neither a single fixed clock offset nor an ayana-only change accounts for these six values.

The pure longitude-based bracketing control reproduces the R94 event stream to within 0.001 seconds for all 25 roots in both runs; the algebraic source phase identity closes to numerical precision. The control calls the same source state through another path, so it tests functional consistency, not physical accuracy or historical source fidelity. A unit test also verifies that changing only the lunar node leaves Sun–Moon opposition unchanged. Therefore an improvement from a node-only experiment cannot by itself repair these phase times.

## Source jyā, time scale, and contacts

At the March 3 and August 28 full-moon roots, explicitly selecting the existing jyā manda table moves the R94 roots by approximately +12.4 seconds and −9.6 seconds relative to continuous manda. The residuals remain approximately −20.29 and −56.06 minutes against Swiss. Table/rounding authentication and the remaining phase model remain open.

Swiss `calc_ut` accepts UT and internally uses its time-scale conversion. Independently rooting Swiss UT and TT functions gives TT − UT about 68.8–68.9 seconds across the 2026 samples. This is a property of the particular Swiss model/version and is not a correction to SS; its size is much smaller than the August difference. NASA's [2026 eclipse catalogue](https://eclipse.gsfc.nasa.gov/OH/OH2026.html) states a different assumed ΔT, about 75 seconds. Neither the reference phase opposition time nor the NASA greatest-eclipse time is an observed contact measurement, and maximum shadow alignment is not identical to ecliptic longitude opposition.

In the earlier conditional node sensitivity experiment, the tabular source model produced March partial contact roots about 09:29–13:00 UT and August roots about 01:38–05:00 UT, while NASA's calculated reference partial intervals are 09:50–13:17 and 02:34–05:52. That node shift is **not a validated Parameśvara correction**: the underlying full-count SS model already contains the corresponding short-yuga fractional quantities. It must not be presented as a resolved eclipse. See `MANDA_JYA_AND_FRACTIONAL_AUDIT.md` for the correction and source fraction identity.

## Outcome and remaining uncertainty

The numerical syzygy root method and forward source phase algebra passed the checks. Jyā selection and TT/UT handling are too small to account for the reported August difference. The discrepancy is already in the source Sun–Moon phase relative to the Swiss reference, but these controls cannot uniquely distinguish initial conditions, accumulated mean rates, reconstructed manda, coordinate/time conventions, or model limitations. A complete three-dimensional shadow calculation and independent observations would still be needed to certify contacts or global solar eclipses. No source constants were adjusted and the 2026 timing discrepancy is not claimed resolved.
