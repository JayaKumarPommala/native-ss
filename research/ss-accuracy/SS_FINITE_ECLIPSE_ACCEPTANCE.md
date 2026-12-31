# Finite eclipse acceptance test: final disposition

**Overall: NOT ACCEPTED for independently validated eclipse prediction.** The three gates below were run once, with the existing SS constants, Kali-origin baseline and source formulas unchanged. This finishes the agreed finite test; it does not claim the astronomical discrepancies are resolved.

## Gate 1 — reproduce a published SS calculation

The [Burgess 1860 lunar eclipse replay](SS_FINAL_ECLIPSE_ACCEPTANCE.md) uses an existing transcription of the visually checked reprint, not a new manuscript collation. Strict replay stops at a one-day calendar conflict: its elapsed calendar inputs produce Kali day 1,811,982 while the example prints 1,811,981. Under the explicit printed-day assumption, the replay records 26 passing stages, six conditional passes and two disagreements (inner half-durations). The printed inner-duration work also contains a separately documented square arithmetic discrepancy; changing the engine to reproduce that printed number would not be a justified fix.

**Disposition: BLOCKED / conditional replay only.** The example is not a complete unconditional validation. No new implementation defect was established in this gate.

## Gate 2 — Kali-origin engine versus observed eclipses and Swiss

The source engine was initialized only by its existing Kali-origin model. Each known event date selected a four-day prediction window; source classification uses the existing source-only ±6-hour, five-minute sampled shadow window with local minimum refinement. This is not a blind search or a global-exclusion certificate. Swiss and the observing reports are external comparisons. The source nominal time is assumed UT-like; historical clock and physical ecliptic alignment are not certified.

| Eclipse | Independent observation context | SS Kali-origin bounded class | Swiss class | Agreement with reported event type |
|---|---|---|---|---|
| 21 Jan 2019 | Timed lunar impact flash during totality | Total | Total | Yes |
| 8 Nov 2022 | Observer report and crater timings | Total | Total | Yes |
| 14 Mar 2025 | Observer reports U1–U4 and totality | Partial | Total | **No** |
| 28 Aug 2026 | Post-event images of partial eclipse | Total | Partial | **No** |

The photographs and reports are evidence of an event or eclipse appearance; the 2026 partial-versus-total label also uses the catalog and has not been independently reduced from calibrated images here. The 2019 flash precision is not an independently measured U2 precision, and the 2022 crater times are not whole-Moon contacts. The [2025 observer](https://alpo-astronomy.org/content/Eclipse/Reports/2026-08-28/ALPO_Lunar_Eclipse_Report_Robert_H_Hays_Jr_2025-03-14.pdf) reports U1–U4, but gives no quantitative clock/visual-edge uncertainty. Under the nominal-UT assumption, source U1 and U4 are 37.43 and 96.42 minutes early; the source fixed-point inner-contact seed is unavailable. A separate source bounded-window test did not find inner contacts; its limitations are in [the 2025 trace](SS_2025_INNER_CONTACT_WINDOW.md).

**Disposition: 2/4 event categories match; timing/geometry acceptance fails for 2025.** These are selected events, not an all-eclipse success rate.

## Gate 3 — earlier measured-Moon hybrid, later holdouts

The 2019 [multi-site image reduction](https://doi.org/10.1093/mnras/stz3531) supplies a geocentric lunar-center RA and declination in the reported J2000 convention. It does **not** supply the complete independently observed Sun–Moon relative state, signed ecliptic-latitude branch, clock and covariance required by the existing initializer. To make the available experiment concrete, the measured-derived Moon is combined with the **Swiss-modeled Sun** at the flash, projected onto a trial plane constructed from the Sun and J2000 x-axis. The Sun has zero latitude in this plane *by construction*; passing the V2 zero-latitude guard is therefore **not** physical SS-frame verification. The input is explicitly marked `EPHEMERIS_REFERENCE`, not `MEASURED`. Both possible node branches are retained and no result is fed back to change an anchor, constant or baseline.

The 2022, 2025 and 2026 windows are after the 2019 anchor; dates and event labels were already known when this retrospective analysis was designed. Their types were compared after running both branches. This is a **hybrid, retrospective model experiment**, not an independent, fully observed initializer or a blind preregistered holdout.

| Later event | Reported type | Ascending branch | Descending branch |
|---|---|---|---|
| 8 Nov 2022 | Total | Total | Partial |
| 14 Mar 2025 | Total | Total | No umbral overlap |
| 28 Aug 2026 | Partial | Partial | Total |

The ascending branch matches all three selected types; the descending branch matches none. This difference makes the unresolved branch important but does not make the 3/3 match an independently established solution. Critically, the ascending hybrid's **2025 predicted U1–U4 are approximately 109–115 minutes early** compared with the reported contact times, assuming the nominal source axis is UT-like. Its U1 error is larger than the Kali-origin U1 error. A successful event category is therefore not accurate timing. The descending branch produces no 2025 source eclipse event in its bounded window and hence no contacts.

**Disposition: FAIL for timing; incomplete as a measurement-only initializer.** The reported-category pattern warrants no new constant or phase-rate calibration, and the branch was not independently measured in the declared trial plane.

## Decision and evidence boundaries

1. The published example cannot be accepted unconditionally while its calendar and printed-duration discrepancies remain.
2. The unchanged Kali-origin model fails two of the four selected event categories and fails the 2025 contact comparison.
3. The available hybrid initializer can change the later classifications, but its apparent 3/3 category match does not deliver acceptable 2025 times and does not meet the promised fully independent input standard.
4. The physical cause is not uniquely established. Source phase, latitude/pāta, clock, shadow geometry and physical frame can contribute; no new formula, SS constant or fitted epoch was installed.

This test is the stopping point, not a claim that every SS rule is authenticated. Further work needs new evidence or a changed objective: for example, an independently timed earlier Sun–Moon state with signed lunar latitude, independently established branch and uncertainties in a documented plane, plus later holdout contact measurements. The existing 2025 contacts already supply one later observation. A decision to use modern calibrated corrections would be a different model and would need explicit authorization.

### References and reproducibility

- [Burgess worked-example acceptance and sources](SS_FINAL_ECLIPSE_ACCEPTANCE.md); [Raṅganātha IV.15](https://indike.org/pramana/in.astro.siddhanta.early.suryasiddhanta!ranganatha.4.15).
- [2019 observed flash](https://arxiv.org/abs/1905.04487) and [2019 image-based lunar astrometry](https://doi.org/10.1093/mnras/stz3531).
- [2022 observed crater timings](https://alpo-astronomy.org/content/Eclipse/Reports/2022-11-08/Crater_Timings_Teske.pdf); [2025 observer U1–U4 form](https://alpo-astronomy.org/content/Eclipse/Reports/2026-08-28/ALPO_Lunar_Eclipse_Report_Robert_H_Hays_Jr_2025-03-14.pdf); [2026 eclipse-image gallery](https://alpo-astronomy.org/Gallery/Home/List/255?pg=1&section=Eclipse).
- [Full 2019/2025 observed readings](SS_INDEPENDENT_ECLIPSE_READINGS.md) and [machine-readable gate results](SS_FINITE_ECLIPSE_ACCEPTANCE.json).

```sh
PYTHONPATH=optimized SS_SWISS_EPHE_PATH=/path/to/ephe python benchmarks/ss-finite-eclipse-acceptance.py --log /tmp/ss-finite-acceptance-new.jsonl --output /tmp/ss-finite-acceptance-new.json
PYTHONPATH=optimized python -m unittest discover -s tests -p 'test_ss_finite_eclipse_acceptance.py'
```

Use a new log path. The diagnostic logs replay status, each source window, both hybrid branches and the outcome; no runtime offsets are promoted to the Kali-origin baseline.
