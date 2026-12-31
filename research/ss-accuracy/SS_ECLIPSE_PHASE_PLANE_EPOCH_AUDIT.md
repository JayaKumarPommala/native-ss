# Eclipse phase: source epoch, manda and reference-plane controls

**Result: the Kali-forward mean-phase arithmetic closes for the five tested eclipse windows, but that does not establish the epoch or the correctness of the source's physical model.** The source's signed Sun and Moon manda corrections vary substantially across the windows. The remaining true-phase residual results from their combination with the remaining mean-versus-reference-true proxy; this accounting does not identify a unique faulty parameter. SS constants, source epoch, predictions and baseline were not changed.

## Source trail and what was actually checked

- The existing source engine declares Kali 0 at nominal JD `6355425127/10800`; it initializes mean Sun and Moon at 0°, solar mandocca at 77.13°, lunar mandocca at 90° and lunar pāta at 180°. [SS I.29–58](https://vishvasa.github.io/jyotiSham/observation/history/hindu/sUrya-siddhAntaH/sarva-prastutiH/01/) and the commentary discussion in the [earlier epoch audit](SS_KALI_DRIFT_HOLDOUT.md) are the source trail. This checks the implementation's **declared** source initialization, not independent authentication of the epoch, phases or UT instant.
- [SS II.29–33 and II.34–46 in Burgess](https://indike.org/pramana/in.astro.siddhanta.early.suryasiddhanta~en-burgess.2) address anomaly, sine interpolation and true-place corrections; [Raṅganātha II.57](https://indike.org/pramana/in.astro.siddhanta.early.suryasiddhanta!ranganatha.2.57) discusses lunar latitude and pāta. The commentary treats the lunar pāta as obtained in the mean computation, distinguishing it from planetary node corrections; it does not justify adding a planetary śīghra correction to the Moon.
- For each sample, the engine's mean Sun–Moon phase was independently reconstructed from its declared initial phases and its exact rational daily rates. The numerical difference from `Core.reduced` was under 10⁻⁷°. This is an internal arithmetic check with shared source constants; it does not compare against a historical observation or prove the revolution counts.
- Source true phase is reconstructed as mean phase plus `(lunar manda − solar manda)`. Its circular residual relative to Swiss true phase equals the listed **proxy** plus the source manda term. The proxy is SS mean phase minus Swiss *true* phase; it contains Swiss periodic corrections and all frame/clock/mean-state differences. It is not an independently measured mean-motion error.

## Five-window phase trace

All entries are degrees at the same nominal numerical instant. The 2019 flash and 2022 crater entry are measured events; the other centers are Swiss calculated. See [prior event provenance](SS_PHASE_NODE_CLOCK_TRACE.md).

| Window | SS solar manda | SS lunar manda | Lunar minus solar manda | Mean vs Swiss true proxy | SS true minus Swiss true |
|---|---:|---:|---:|---:|---:|
| Jan 2019 | +0.702 | −1.956 | −2.657 | +2.278 | −0.380 |
| May 2021 | +1.338 | +0.402 | −0.936 | +0.535 | −0.402 |
| Nov 2022 | −1.773 | +4.947 | +6.720 | −6.287 | +0.433 |
| Mar 2026 | +1.878 | +5.016 | +3.137 | −2.970 | +0.168 |
| Aug 2026 | −1.779 | −4.590 | −2.811 | +3.263 | +0.452 |

The large alternating proxy and manda terms largely cancel at these selected eclipse windows. This is an accounting identity, not evidence that either term is erroneous or that the manda sign should be inverted. Opposition timing residuals range approximately −55 to +44 minutes in the [prior phase/root trace](SS_PHASE_NODE_CLOCK_TRACE.md); they cannot be inferred by treating any one correction in isolation.

## Reference-plane and apparent-place controls

Swiss geocentric apparent positions in the ecliptic of date were recalculated with its J2000 ecliptic flag and, separately, with its true-position flag, using Swiss ephemeris data and nutation disabled. Both are **within-Swiss controls**. They do not derive the SS plane, epoch or sidereal longitude origin.

- Across these five windows, J2000 minus date changes the Swiss Sun–Moon phase by approximately **−0.00001° to +0.00003°** and lunar latitude by approximately **−0.138′ to +0.158′**.
- Swiss true-position minus apparent phase is approximately **−0.0054° to −0.0056°**.
- These tested convention changes are small relative to the observed **model-to-model** phase residuals of 0.168°–0.452°. This does not bound an unknown SS-plane difference, ancient ΔT, source day origin, or an arbitrary historical frame error.

The separately tested modern TT−UT hypothesis shifts the source phase only about 0.01° in these windows. That checks one clock interpretation, not the actual ancient clock. The earlier [pāta/phase/clock trace](SS_PHASE_NODE_CLOCK_TRACE.md) found approximately +4.1°–4.6° source-minus-Swiss node−Sun differences under its stated relative-angle definitions. Neither a common zero rotation nor a change between these two Swiss planes identifies a specific error in the SS node count or epoch.

## Observations and limitations

The [2019 MIDAS lunar impact flash](https://arxiv.org/abs/1905.04487) was timed to ±0.01 s, but that uncertainty applies to the flash, not to U2 or to a measured node. The [2022 Louisville crater-entry report](https://alpo-astronomy.org/content/Eclipse/Reports/2022-11-08/Crater_Timings_Teske.pdf) provides observation times without quantified clock or shadow-edge uncertainty. Neither measures Sun/Moon longitudes or the node. The [2026 NASA catalog](https://eclipse.gsfc.nasa.gov/OH/OH2026.html) gives reference **predictions**, not independently timed observations.

These controls narrow several concrete software/convention hypotheses but do not independently validate the 3102 BCE epoch, resolve eclipse contacts, or demonstrate that SS must match Swiss. Distinguishing source epoch from rate or periodic effects needs source-grounded reference-plane/time conventions and independent, uncertainty-qualified observations across epochs and anomalies. No fitting was applied.

## Reproduce

```sh
PYTHONPATH=optimized SS_SWISS_EPHE_PATH=/path/to/ephe python benchmarks/ss-eclipse-phase-plane-epoch-audit.py --log /tmp/ss-plane-new.jsonl --output /tmp/ss-plane-new.json
PYTHONPATH=optimized python -m unittest discover -s tests -p 'test_ss_eclipse_phase_plane_epoch_audit.py'
```

Use a fresh structured-log filename. The [complete JSON](SS_ECLIPSE_PHASE_PLANE_EPOCH_AUDIT.json) records the epoch input, source-state and all phase components, Swiss flag-specific positions, arithmetic closures and limitations.
