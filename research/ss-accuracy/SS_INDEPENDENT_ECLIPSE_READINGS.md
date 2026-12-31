# Independent eclipse observations: 2019 lunar astrometry and 2025 contacts

**Yes, independent readings exist.** A visually checked 2025 observers' report supplies U1–U4 times, and a 2019 study derives the Moon's geocentric position and distance from multi-site eclipse images. They are measurements and measurement-derived estimates with important limitations, not new SS constants. This audit compares the unchanged SS Kali-origin pipeline and Swiss against the reported data without initializing or fitting to them.

## 14 March 2025: independently reported U1–U4

[Robert H. Hays Jr.'s ALPO observer form](https://alpo-astronomy.org/content/Eclipse/Reports/2026-08-28/ALPO_Lunar_Eclipse_Report_Robert_H_Hays_Jr_2025-03-14.pdf), first page, reports telescope observations from Worth, Illinois. The four values were transcribed and visually checked against the form. The methodology field is blank; clock calibration, UT realization, visual-edge definition and numerical uncertainties are not supplied. Seconds in the written values do not establish second-level accuracy. Crater immersion/emersion timings are supplied on page 2, but are not interchangeable with whole-limb U1–U4.

| Contact | Reported observation, UT | Swiss, UT | Swiss − reported | SS, nominal UT-like | SS − reported |
|---|---|---|---:|---|---:|
| U1 | 05:09:15 | 05:09:38 | +23.8 s | 04:31:49 | −37.43 min |
| U2 | 06:26:05 | 06:26:06 | +1.5 s | Not computed | — |
| U3 | 07:31:35 | 07:31:26 | −8.5 s | Not computed | — |
| U4 | 08:47:50 | 08:47:53 | +3.6 s | 07:11:24 | −96.42 min |

Swiss values are modeled geocentric contacts, not independent measurements. Rounded displays use seconds; residuals are calculated from unrounded JD values. Comparisons with SS are conditional on treating its nominal numerical JD as UT-like and identifying its global shadow geometry with the observed visual edge. No statistical significance is claimed without uncertainties.

The existing source IV pipeline labels the event **partial at syzygy**. Its inner-contact solver returns `NO_SEED` for U2 and U3 (negative radicand at syzygy). **The solver explicitly says this is not a global exclusion:** the source does not compute inner contacts, so the status is unresolved, not a proven global impossibility. The observer reported both U2 and U3. SS U1 and U4 differ from the written times under the stated clock hypothesis. This is an actionable validation case; it does not on its own identify a specific wrong pāta, phase, shadow size or epoch.

At the midpoint of reported U2 and U3 (a sampling choice, **not** a measured opposition), source-minus-Swiss phase is +0.549°, node−Sun +4.046°, Moon−mean-node −3.497°, source latitude +33.81′, Swiss latitude +18.93′. The angular identity closes. Swiss's mean node is a computed model; neither node nor phase is directly measured by the visual U1–U4 form. Plane and clock equivalence are not authenticated.

## 21 January 2019: measured-image reduction of lunar position

[Zuluaga et al., MNRAS 492, 1432–1449, appendix A](https://doi.org/10.1093/mnras/stz3531), fit parallax to eclipse images taken from multiple sites at the lunar impact flash. Their reported J2000 geocentric **Moon-center** result is right ascension **8.16674 h**, declination **+20.43615°**, distance **357,046 km**. The reduction uses calibrated image positions, observer locations, reference stars and a geometrical model. This does not compare or identify Vedic stars. The source describes approximate order-of-arcsecond angular precision and about 200 km for a general distance-precision argument but gives no complete covariance or specific confidence interval for this fitted Moon-center state. Its decimal places are not an uncertainty.

At 04:41:38.09 UT, Swiss ephemeris in an explicitly declared equatorial J2000 non-nutated apparent convention gives RA **8.166887 h**, declination **+20.435063°**, and distance **357,744 km**. Swiss minus the image-derived value is about **+7.95 arcseconds of RA coordinate** (before multiplying by cos declination), **−3.91 arcseconds declination**, and **+698 km**. These are conditional comparisons; the quoted generic distance precision does not supply a complete event-specific uncertainty budget or permit a formal goodness-of-fit test. The paper itself quotes a separate SPICE reference RA of 8.16604 h and distance 357,745 km; its RA is not reproduced by the Swiss convention above. That convention or transcription difference remains unresolved and should not be silently treated as common-frame agreement.

This is one observed-derived lunar astrometric state, not a measured Sun–Moon phase, mean pāta, or two-epoch rate. Its data reduction relies on astrometric reference catalogues and model assumptions. SS's own physical plane and its transform into the J2000 equator remain unverified, so a numerical SS-versus-J2000 angular residual has not been asserted as a physical error. The previous claim that no appropriate independent lunar coordinates had been located is **superseded** by this source; complete Sun/Moon/node state with uncertainties is still missing.

## Source boundaries

SS [II.29–33, 34–46 and 56–58](https://indike.org/pramana/in.astro.siddhanta.early.suryasiddhanta~en-burgess.2), [Raṅganātha II.57](https://indike.org/pramana/in.astro.siddhanta.early.suryasiddhanta!ranganatha.2.57), and IV underpin the existing source mean, manda, latitude and shadow code. The independent observations are external validation data; neither Swiss nor the observations initialize SS or adjust its constants. Source-plane/time mapping and the distinction between a `NO_SEED` solver outcome and actual no-contact geometry remain open.

## Reproduce

```sh
PYTHONPATH=optimized SS_SWISS_EPHE_PATH=/path/to/ephe python benchmarks/ss-independent-eclipse-readings.py --log /tmp/ss-independent-readings-new.jsonl --output /tmp/ss-independent-readings-new.json
PYTHONPATH=optimized python -m unittest discover -s tests -p 'test_ss_independent_eclipse_readings.py'
```

Use a new log filename. The [machine-readable results](SS_INDEPENDENT_ECLIPSE_READINGS.json) include transcribed contacts, model outputs, source status, conditional frame assumptions, midpoint diagnostics and complete provenance.
