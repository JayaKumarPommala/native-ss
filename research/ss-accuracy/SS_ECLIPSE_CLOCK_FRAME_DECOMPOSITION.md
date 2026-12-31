# Eclipse clock, frame and independent-observation audit

**Result: Swiss UT/TT conversion and Swiss's own coordinate transformation close in the tested modern cases. The physical SS-to-UT clock, SS-to-Swiss frame equivalence and responsible SS parameter remain unresolved.** The source baseline, epoch, phases and constants are unchanged. Mixed-input comparisons below are diagnostic substitutions, never production initializations or fitted corrections.

## Independent observations and their uncertainties

* **Seville, 21 January 2019:** the MIDAS team [recorded a lunar impact flash](https://arxiv.org/abs/1905.04487) at 04:41:38.09 UT ± 0.01 s during a lunar eclipse. The paper reports the flash occurred shortly after totality began. The ±0.01 s is the flash timing uncertainty, **not a measured U2-contact uncertainty**.
* **Ipswich, same eclipse:** the [Orwell Astronomical Society observing report](https://www.oasi.org.uk/archive/observations/20190121_LE/20190121_LE.php) contains independent observing accounts, images and image labels including 05:01 UT. It does not state a timestamp uncertainty. Its U1–U4 table explicitly comes from an astronomical handbook; those are not treated here as independently measured contacts. We did not perform a calibrated image-edge reduction.
* **Louisville, 8 November 2022:** [Teske's observed crater crossings](https://alpo-astronomy.org/content/Eclipse/Reports/2022-11-08/Crater_Timings_Teske.pdf) give 24 entries but no quantified clock/edge uncertainty or UT1-versus-UTC designation. Crater crossings are not U1–U4 whole-limb contacts.
* **Canberra, 26 May 2021:** [Lonsdale and colleagues](https://britastro.org/journal_contents_ite/using-a-lunar-eclipse-to-measure-the-diameter-of-the-earths-shadow) estimated the physical umbral diameter from images. Their subjective tangent method reports **8,800 km**, with a stated **8,030–9,651 km range**; a separate method using a Tycho light curve and an assumed lunar speed yields **10,034 km**. The source does not give a confidence level or complete clock, calibration and model uncertainty for these derived diameters. The methods concern the same eclipse and are not independent samples.

These records add genuine observation context but do **not** supply complete independent, uncertainty-qualified Sun/Moon/node coordinates or measured U1–U4 times. No source claims those missing measurements were retrieved.

### Comparing the 2021 shadow estimate

The SS IV angular shadow diameter was calculated at the Swiss-model U1, greatest eclipse and U4 instants. To compare the published **physical** diameter with that angle without choosing a physical SS yojana, this diagnostic uses Swiss's geocentric lunar distance as an external conversion. At Swiss greatest eclipse the distance is approximately **357,463 km**, the SS angular shadow diameter is **92.822′**, and the corresponding physical diameter under that Swiss-distance conversion is approximately **9,652 km**. The observer-reported 8,030–9,651 km range converts to approximately **77.22′–92.81′** at the same Swiss distance; the other method gives approximately **96.49′**.

The source value sits very close to the upper endpoint of the subjective range, and below the other derived estimate. This is **not a pass/fail accuracy certification**: the reported endpoints are rounded, the photographic timestamps and full error budget are unavailable, the two observing methods use different geometric assumptions, and the conversion borrows a Swiss reference distance. Source values at Swiss U1 and U4 are recorded separately in the JSON; no claim is made that those times match the individual photographs. No shadow constant was adjusted.

## Clock experiment

For the same modern physical instants, Swiss `calc_ut(UT)` and `calc(TT = UT + ΔT)` agree to better than 10⁻⁵ arcseconds in the three checked Moon positions. This checks a **Swiss functional time conversion**; it does not determine the SS epoch. At the 2019 flash Swiss's modeled TT−UT is 69.23 seconds.

The original source U2 is 05:09:36 on its nominal axis. Two explicit interpretations of the **same numerical axis** give:

| Source-clock interpretation | Source U2 expressed as UT | U2 after measured flash |
|---|---|---:|
| Numeric JD treated as UT-like | 05:09:36 | +27.97 min |
| Numeric JD treated as TT and converted to UT | 05:08:26 | +26.81 min |

Both apply the same interpretation consistently to the whole source axis. At Kali 0, the same numerical JD interpreted as UT or TT would refer to *different physical instants*; the two cases are not merely two labels for a verified historical instant. Swiss's ancient ΔT model gives approximately 21.82 hours at that nominal date, but that extrapolated value is neither an SS rule nor a measured uncertainty. We do not choose an interpretation by fitting an eclipse.

For Teske's 2022 report, **20 of the 24 reported crater entries** fall within the SS native model's calculated totality interval under either of the two numerical-axis interpretations. This comparison is conditional on the source clock and the unquantified visual-edge/time uncertainty; it does not make crater entries equivalent to measured U2/U3 limb contacts. Swiss's modeled interval contains none, as documented in [the independent-event check](SS_NODE_PARAMETER_IDENTIFIABILITY.md).

## Reference-frame and declination closure

Swiss's own ecliptic-of-date longitude and latitude transformed with Swiss's mean obliquity reproduce its own equatorial declination within 0.001′ for the three tested instants. This resolves a **software-level Swiss reference transformation check**. It does not prove that the SS sidereal/ayana plane is the same physical plane as Swiss's ecliptic of date.

To inspect the discrepancy without changing the SS engine, start with the SS opt-in commentary `SUBTRACT` ayana branch and fixed SS 24° declination rotation. Sequentially substitute Swiss longitude, then Swiss latitude, then Swiss obliquity. These are **ordered, mixed-model sensitivities**, not an assertion that the steps are independent physical causes. A different replacement order changes the allocation. The absolute SS-to-Swiss longitude comparison also assumes a common physical plane and zero whose historical validity remains unproven.

| Instant | SS source declination | Longitude step | Latitude step | Obliquity step | Swiss declination |
|---|---:|---:|---:|---:|---:|
| 2019 measured-flash instant | +20.886° | −24.67′ | +22.58′ | −28.39′ | +20.378° |
| 2022 Swiss opposition | +16.520° | +25.15′ | +18.56′ | −23.25′ | +16.861° |
| 2026 Swiss opposition | +7.357° | −29.60′ | −19.58′ | −9.26′ | +6.384° |

The 2026 source-to-reference longitude, latitude and obliquity terms all matter under this *specific* substitution order. In 2019 the longitude and latitude steps partly cancel. These results rule out treating the declination residual as a single observed obliquity error, but do not establish the cause of the underlying longitude or latitude differences. SS III.9–16, II.56–58 and IV.6–17 remain the governing source passages; no Swiss value replaces an SS constant.

## Parameter status

The [parameter sensitivity test](SS_NODE_PARAMETER_IDENTIFIABILITY.md) already demonstrates that common zero rotation is unobservable from the tested relative angles and that source solar phase, lunar phase and clock signatures are correlated. A clock interpretation alone does not remove the modern measured-event mismatch in the two hypotheses tested. The new frame closure identifies no unique faulty SS parameter: source ecliptic/zero alignment, source historical clock, mean versus osculating node, physical lunar latitude and observational shadow edge remain entangled.

To identify a parameter rather than fit it, obtain uncertainty-qualified contemporaneous angular positions or calibrated eclipse imagery with documented clock, site, reference plane, lunar orientation and shadow-edge model; authenticate the relevant SS/commentary convention and verify against independent held-out events. No available record located here supplies the complete set.

## Reproduce

```sh
PYTHONPATH=optimized SS_SWISS_EPHE_PATH=/path/to/ephe python benchmarks/ss-eclipse-clock-frame-decomposition.py --log /tmp/ss-clock-frame.jsonl --output /tmp/ss-clock-frame.json
PYTHONPATH=optimized python -m unittest discover -s tests -p 'test_ss_eclipse_clock_frame_decomposition.py'
```

The [JSON result](SS_ECLIPSE_CLOCK_FRAME_DECOMPOSITION.json) contains reference flags, timed-observation provenance, the clock hypotheses and each ordered step; the log records every case. Tests validate coordinate closure, additive decomposition, UT/TT equivalence and uncertainty labels. Constants and the native baseline remain unchanged.
