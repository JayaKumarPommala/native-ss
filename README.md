# Native Sūrya Siddhānta

Precision-first development branch. The immutable baseline and data trees remain unchanged; new source operations are opt-in.

## Research atlas homepage

[Native Sūrya Siddhānta research atlas](https://jayakumarpommala.github.io/native-ss/) · [Classic source ledger](https://jayakumarpommala.github.io/native-ss/source-ledger.html)

The static homepage gives searchable, mutually exclusive main-menu navigation for all 14 complete chapter records, 125 unique source formula groups organized in 14 chapters (132 chapter-formula links, including shared formulas), atomic rules, parameters, native epoch and geometry audits, birth workflows, 27 JSON examples, manuscript workspace, historical benchmark data and the full reference library. It is built from the committed source ledgers; no astronomical constants or calculations change.

## Recover a pāta from an observation

[Input JSON](examples/ss_pata_inverse.json) · [Method and limitations](research/ss-accuracy/PATA_INVERSE.md) · [Swiss comparison](benchmarks/ss-pata-inverse/comparison.json)

Run the opt-in source operation for the Moon or one of the five planets. The example uses a simulated Venus observation. The response lists the possible ascending nodes and reports an ambiguity if the reading cannot distinguish the solutions.

```sh
python optimized/solver_v4.py --input examples/ss_pata_inverse.json --output pata.json
```

For Mercury and Venus, [trace a failed inversion](research/ss-accuracy/PATA_INVERSE.md#diagnosing-mercury-and-venus) or run the [neighboring-longitude example](examples/ss_pata_mercury_series.json). The workflow preserves the direct result and reports estimates separately with residuals.

## Lunar accuracy status

[Matched-anomaly results and stopping rule](research/siddhantic-obliquity/LUNAR_LOOP.md) · [Run the loop](benchmarks/ss-lunar-loop/run.py) · [Atlas](https://jayakumarpommala.github.io/native-ss/#obliquity-instant-speed)

The [solar trace](research/siddhantic-obliquity/LUNAR_LOOP.md#where-the-sun-enters-the-calculation) shows that Sun–Moon elongation changed in all 38,016 matched pairs. At fixed lunar anomaly the longitude correction never changed. SS II.46 separately adjusts for apparent solar time. The 38,160-date replay leaves the approximately 1.274° evection term unresolved. Run `python benchmarks/ss-lunar-loop/run.py --trace 2> lunar-trace.jsonl` to reproduce both stages and [trace formula inputs and errors](research/siddhantic-obliquity/LUNAR_LOOP.md#trace-a-calculation).

## Instantaneous lunar speed

[Derivation and commentaries](research/siddhantic-obliquity/INSTANT_SPEED.md) · [SS calculations](benchmarks/ss-instant-speed/native.json) · [Swiss replay](benchmarks/ss-instant-speed/comparison.json) · [Interactive atlas](https://jayakumarpommala.github.io/native-ss/#obliquity-instant-speed)

The local II.47–49 rate gives 1.155971° per day of ordinary angular speed variation. Centering the daily change explains the half-day phase offset. Neither calculation generates the independent solar elongation dependence needed for evection.

## Orbital, transverse and radial lunar motion

[Derivation and sources](research/siddhantic-obliquity/LUNAR_VELOCITY.md) · [SS velocity](benchmarks/ss-lunar-velocity/native.json) · [Swiss comparison](benchmarks/ss-lunar-velocity/comparison.json) · [Research atlas](https://jayakumarpommala.github.io/native-ss/#obliquity-lunar-velocity)

Independent velocity and position integrals agree for both lunar rotations. At evection the SS terms vanish. The external check separates changes in orbital speed from the smaller effects of latitude and radial motion.

## Manda-karṇa, angular correction and lunar distance

[Derivations and sources](research/siddhantic-obliquity/KARNA_MOTION.md) · [Native results](benchmarks/ss-karna-motion/native.json) · [Swiss checks](benchmarks/ss-karna-motion/comparison.json) · [Research atlas](https://jayakumarpommala.github.io/native-ss/#obliquity-karna-motion)

The triangle and inverse-speed readings give opposite signs for the smaller rotation at the ordinary anomaly. Neither generates the two evection rotations. The separate Swiss check measures the effect of using inverse speed as a distance estimate while holding longitude fixed.

## Joint angular and radial displacement of mandocca

[Derivation and source references](research/siddhantic-obliquity/JOINT_APSIS.md) · [Native trials](benchmarks/ss-joint-apsis/native.json) · [Swiss comparison](benchmarks/ss-joint-apsis/comparison.json) · [Research atlas](https://jayakumarpommala.github.io/native-ss/#obliquity-joint-apsis)

The full Moon-axis experiment predicts 0.30117° of lunar evection, compared with 1.27401° in Swiss. It violates the SS size interval in 94.4% of the phase grid and reverses the distance variation at apogee. The received rules and engine remain unchanged.

## Variable mandocca relative to the Sun

[Proof and source references](research/siddhantic-obliquity/MANDOCCA.md) · [Frozen inputs](benchmarks/ss-mandocca/freeze.json) · [795 modeled apogees](benchmarks/ss-mandocca/apogees.csv) · [Research atlas](https://jayakumarpommala.github.io/native-ss/#obliquity-mandocca)

An angular shift driven only by the Sun–apogee angle multiplies both rotation magnitudes by the same factor. The SS geometry cannot reproduce the two Swiss magnitudes this way. The experiment includes structured logs, integrity checks and offline failure tests.

## Two rotations in the lunar epicycle

[Source rules and derivation](research/siddhantic-obliquity/LUNAR_TURNS.md) · [Swiss comparison](benchmarks/ss-lunar-turns/comparison.json) · [Research atlas](https://jayakumarpommala.github.io/native-ss/#obliquity-lunar-turns)

The received lunar calculation produces both rotations at the ordinary anomaly period. At the evection period they cancel within each motion class. The independent size bound, separate five-planet controls and fresh Swiss replay explain what the tested rules can recover.

## Can a solar projection explain both lunar signals?

[Derivation and source limits](research/siddhantic-obliquity/LUNAR_REFLECTION.md) · [Paired tests](benchmarks/ss-lunar-reflection/comparison.json) · [Research atlas](https://jayakumarpommala.github.io/native-ss/#obliquity-lunar-reflection)

A proposed reflection of the apogee and node using SS rates gives about 24% of the Swiss evection amplitude and 80% of its pole variation. The ordinary manda oscillation also has a different ratio of longitude to range. The hypothesis and its controls stay in the benchmarks.

## Reverse engineering the lunar signals

[Equations and controls](research/siddhantic-obliquity/LUNAR_INVERSE.md) · [52 test decades](benchmarks/ss-lunar-inverse/decades.csv) · [Research atlas](https://jayakumarpommala.github.io/native-ss/#obliquity-lunar-inverse)

The inverse benchmark reconstructs two angular semiamplitudes from Swiss range and direction data on 189,926 dates. Only the range conversion uses a Swiss calibration interval. Running the same calculation on SS inputs yields almost zero. The empirical coefficient stays outside the engine.

## Sun–Moon geometry and lunar motion

[Derivation and references](research/siddhantic-obliquity/LUNAR_COUPLING.md) · [Comparison](benchmarks/ss-lunar-coupling/summary.json) · [Interactive atlas](https://jayakumarpommala.github.io/native-ss/#obliquity-lunar-coupling)

The apogee, node, lunar distance and solar direction generate both target periods in the Moon’s squared distance from the Sun–Earth line. Recovering the angles shows why those terms alone cannot supply physical evection or inclination corrections. Run `PYTHONPATH=optimized python -S benchmarks/ss-lunar-coupling/compare.py --ss-only` to reproduce the independent controls and native results over 14,841 dates.

## Lunar tilt discrepancy and the 54 resampled fits

[Derivation and results](research/siddhantic-obliquity/LUNAR_RESAMPLING.md) · [All 54 comparisons](benchmarks/ss-lunar-phases/refits.csv) · [Summary](benchmarks/ss-lunar-phases/resampling.json)

Two Swiss methods agree on the original dates. SS uses a fixed lunar latitude scale. Adding SS-derived dates separates the signals in all 54 reruns while preserving the ambiguous original fits. Historical measurements remain unavailable. Run `PYTHONPATH=optimized python -S benchmarks/ss-lunar-phases/resample.py --ss-only` to reproduce the 27 native fits without Swiss.

## Can the historical record separate lunar evection and tilt variation?

[Source review and phase analysis](research/siddhantic-obliquity/LUNAR_PHASES.md) · [14 evidence checks](benchmarks/ss-lunar-phases/evidence.csv) · [96 fit decisions](benchmarks/ss-lunar-phases/diagnostics.csv) · [Swiss comparison](benchmarks/ss-lunar-phases/summary.json)

The historical amplitudes remain unknown. An experiment with 5,937 SS-selected times shows why quarter phases alone cannot identify both signals. The eight-phase control separates the tested terms. Run `PYTHONPATH=optimized python -m unittest discover -s tests -p 'test_ss_lunar_phases.py'` for offline replay.

For a diagnostic run with pyswisseph installed, use `PYTHONPATH=optimized python benchmarks/ss-lunar-phases/compare.py --log-level DEBUG --log-file lunar-phases.log`. The four-phase expanded fit now reports inclination independently of the ambiguous evection signal. [Log fields and results](research/siddhantic-obliquity/LUNAR_PHASES.md#diagnosing-a-fit)

## Parameśvara’s manda-karṇa and the Moon

[Atlas](https://jayakumarpommala.github.io/native-ss/#obliquity-manda-karna) · [Derivation and references](research/siddhantic-obliquity/MANDA_KARNA.md) · [Print checks](benchmarks/ss-manda-karna/readings.csv) · [Swiss comparison](benchmarks/ss-manda-karna/summary.json)

Run `PYTHONPATH=optimized python -m ss_accuracy.manda_karna examples/ss_manda_karna.json`. The diagnostic keeps the printed count variants separate. The distance rule predicts disk changes with lunar anomaly. The reviewed text leaves the independent evection and inclination amplitudes undetermined.

## Why the lunar disk inversion misses 49.02% of evection

[Atlas](https://jayakumarpommala.github.io/native-ss/#obliquity-lunar-reverse) · [Derivation and references](research/siddhantic-obliquity/LUNAR_REVERSE.md) · [Evidence register](benchmarks/ss-lunar-reverse/evidence.csv) · [Swiss comparison](benchmarks/ss-lunar-reverse/summary.json)

Run `PYTHONPATH=optimized python -m ss_accuracy.lunar_reverse examples/ss_lunar_reverse.json`. The opt-in analysis checks the literal SS equations at matched lunar anomalies. It can recover both harmonics from supplied daily directions. The comparison uses 21,913 Swiss samples in three windows. Independent historical amplitudes remain undetermined.

## Lunar amplitudes from eclipse geometry

[Atlas](https://jayakumarpommala.github.io/native-ss/#obliquity-lunar-amplitudes) · [Derivation and references](research/siddhantic-obliquity/LUNAR_AMPLITUDES.md) · [1860 example](examples/ss_lunar_amplitudes.json) · [Benchmark](benchmarks/ss-lunar-amplitudes/summary.json)

Run `PYTHONPATH=optimized python -m ss_accuracy.lunar_amplitudes examples/ss_lunar_amplitudes.json`. The inverse uses SS IV.1–5, VI and their commentary. It reconstructs local inclination from contact geometry. Both independent amplitudes remain undetermined. The separate Swiss comparison covers 819 umbral eclipses and 7,305 daily samples.

## Evection and lunar inclination

[Atlas](https://jayakumarpommala.github.io/native-ss/#obliquity-lunar-axes) · [Derivations and references](research/siddhantic-obliquity/LUNAR_AXES.md) · [Example](examples/ss_lunar_axes.json) · [Swiss measurements](benchmarks/ss-lunar-axes/summary.json)

Run `PYTHONPATH=optimized python -m ss_accuracy.lunar_axes examples/ss_lunar_axes.json`. The opt-in study uses SS IV–VI, XII–XIII and commentary to derive candidate periods and reconstruct tilt from supplied directions. Swiss provides external measurements only. The native lunar orbit and its constants remain unchanged.

## Lunar orbit and tithi

[Atlas](https://jayakumarpommala.github.io/native-ss/#obliquity-lunar) · [Sources and bounds](research/siddhantic-obliquity/LUNAR_ORBIT.md) · [JSON input](examples/ss_lunar_orbit.json) · [Comparison](benchmarks/ss-lunar-orbit/summary.json)

Run `PYTHONPATH=optimized python -m ss_accuracy.lunar_orbit examples/ss_lunar_orbit.json`. The opt-in trace separates the moving apsis, retrograde node, signed latitude, traditional relative speed and next-day angular travel. Both linear and refined tithi estimates are returned. The native orbit remains independent of Swiss.

## Solar clock and relative motion

[Source derivation](research/siddhantic-obliquity/SOLAR_CLOCK.md) · [Example](examples/ss_solar_clock.json) · [Swiss comparison](benchmarks/ss-solar-clock/summary.json) · [All 1,062 solstices](benchmarks/ss-solar-clock/solstices.csv)

Run `PYTHONPATH=optimized python -m ss_accuracy.solar_clock examples/ss_solar_clock.json`. The optional workflow compares the literal II.59–63 clock with geometric inversions and traces Earth-centred relative motion. The moving estimate requires a measured turning-point time. The Swiss comparison uses simulated timings at 24° N. It measures reconstruction accuracy only.

## Gold pin and kapāla

[Atlas](https://jayakumarpommala.github.io/native-ss/#obliquity-kapala) · [Derivation and references](research/siddhantic-obliquity/KAPALA.md) · [Input](examples/ss_kapala.json) · [Results](research/siddhantic-obliquity/KAPALA.json)

Run `PYTHONPATH=optimized python -m ss_accuracy.kapala examples/ss_kapala.json` or use the solver. This opt-in calculation tests the pin and vessel specifications and compares day and night counts while allowing a common unknown clock rate. It keeps the force, torque and physical tilt law open.

## Laṅkā, gnomon and Chapter XIII instruments

[Atlas](https://jayakumarpommala.github.io/native-ss/#obliquity-instruments) · [Derivation, references and reading format](research/siddhantic-obliquity/INSTRUMENTS.md) · [Input](examples/ss_instruments.json) · [Results](research/siddhantic-obliquity/INSTRUMENTS.json)

Run `PYTHONPATH=optimized python -m ss_accuracy.instruments examples/ss_instruments.json` or use the solver. The calculation links the globe, water clock and noon shadows to the Laṅkā rising times. The example contains no historical measurements. A separate [synthetic input](examples/ss_instruments_synthetic.json) exercises the dated reading workflow with two simulated sets of measurements.

## SS-only motion, force and tilt

[Atlas](https://jayakumarpommala.github.io/native-ss/#obliquity-ss-inference) · [SS derivations and commentary references](research/siddhantic-obliquity/SS_INFERENCE.md) · [Input](examples/ss_inference.json) · [Results](research/siddhantic-obliquity/SS_INFERENCE.json)

Run `PYTHONPATH=optimized python -m ss_accuracy.ss_inference examples/ss_inference.json` or use the solver. The calculation tests the eight motion classes against latitude and apparent disk size, compares two SS radius readings, checks conditional solar and lunar moment directions, and independently inverts Laṅkā rising times. Physical force, torque and secular tilt remain undetermined.

## Planetary motion, orbital inclination and the lunar limit

[Atlas](https://jayakumarpommala.github.io/native-ss/#obliquity-gati) · [Primary passages and derivations](research/siddhantic-obliquity/GATI.md) · [Input](examples/ss_gati.json) · [Results](research/siddhantic-obliquity/GATI.json)

Run `PYTHONPATH=optimized python -m ss_accuracy.gati examples/ss_gati.json` or send the example to the solver. This optional comparison implements Kamalākara’s eight motions, separates latitude coefficients from epicycle angles and finds the Moon’s declination limits at each node. The three physical quantities remain undetermined.

## Gravity, solar and lunar moments, and obliquity

[Atlas](https://jayakumarpommala.github.io/native-ss/#obliquity-dynamics) · [Derivations and primary references](research/siddhantic-obliquity/DYNAMICS.md) · [Example](examples/ss_dynamics.json) · [Results](research/siddhantic-obliquity/DYNAMICS.json)

Run `PYTHONPATH=optimized python -m ss_accuracy.dynamics examples/ss_dynamics.json` or submit the example to the solver. This opt-in audit compares three geometric constructions, computes conditional lever arms and checks the 24° envelope across native epochs. The physical magnitudes and secular tilt law remain unknown.

## Earth’s attraction and planetary motion

[Obliquity atlas](https://jayakumarpommala.github.io/native-ss/#obliquity-attraction) · [Research and references](research/siddhantic-obliquity/ATTRACTION.md) · [Example](examples/ss_attraction.json) · [Motion disagreements](benchmarks/ss-attraction/disagreements.csv)

Run `PYTHONPATH=optimized python -m ss_accuracy.attraction examples/ss_attraction.json` or send the same request to the solver. This opt-in diagnostic combines central direction, seven native motion traces, plumb-line or inverse observations, and interval tests for four candidate relationships. The example is synthetic. Force magnitude, external torque and physical tilt evolution remain undetermined.

## Chapter-wise Sanskrit and source references

[500 verses](https://jayakumarpommala.github.io/native-ss/#corpus) · [Chapter-wise formulas](https://jayakumarpommala.github.io/native-ss/#formulas) · [Reference status](https://jayakumarpommala.github.io/native-ss/#library) · [Unavailable and incomplete documents](https://jayakumarpommala.github.io/native-ss/#reference-gaps) · [Translation and evidence provenance](site/VERSE_READER.md)

All 500 numbered records display Devanagari, IAST, an English reading, direct or contextual formula links, commentary references and textual evidence status. The translation register includes 478 unproofread OCR drafts, 9 continuity-reviewed OCR readings and 13 working Sanskrit translations at scan-damaged loci; none claims critical textual certification. The 47-source reference register distinguishes audited or partial evidence, catalogue-only underlying manuscripts, and discovery tools. Source data and the frozen astronomical baseline are not modified.

## Interactive static sector clock

[Live sector clock](https://jayakumarpommala.github.io/native-ss/sector-clock.html) · [14-chapter source reader](https://jayakumarpommala.github.io/native-ss/) · [Browser scope and validation](site/README-sector-clock.md)

Rotate the native graha needles, project the SS stellar catalogue, compare obliquity interpretations, inspect correction traces, and screen a date range using compatible JSON constraints. The static browser implementation is checked against source-engine output; the full Python workflow remains separate.

## SS-OBLIQUITY-HISTORY-01 — historical shadow inference and all native epochs

[Source audit](research/ss-accuracy/OBLIQUITY_HISTORY_V1.md) · [Evidence register](research/ss-accuracy/OBLIQUITY_EVIDENCE_V1.csv) · [Input JSON](examples/ss_obliquity_history.json) · [Native obliquity](https://jayakumarpommala.github.io/native-ss/#obliquity-ss)

Independent opposite-solstice signed shadows recover tilt and latitude without assuming the SS maximum, using III.8 and III.13–18. The 24° fixed value is independently confirmed textually by XII.68 (360°/15). The current kalpa's 11,945 native epoch boundaries and all 600,000 mathematical ayana cycles are covered; pre-creation boundaries have no sky inference. The 15-entry audit contains no qualified independently dated solstice observation, so no historical tilt law is introduced. All previous engine constants and baseline are unchanged.

## SS-OBLIQUITY-INVERSE-01 — native-only amplitude and phase reconstruction

[SS-only inverse atlas](https://jayakumarpommala.github.io/native-ss/#obliquity-ss-inverse) · [Derivations](research/ss-accuracy/OBLIQUITY_INVERSE_V1.md) · [Input JSON](examples/ss_obliquity_inverse.json) · [Executed synthetic result](research/ss-accuracy/OBLIQUITY_INVERSE_FIXTURE.json)

New research inversion of SS II.28, II.58, II.60–63 and III.8–20, based exclusively on the native source rules and their commentaries. Invert signed shadows, daylight, or independent graha declination/latitude; solve maximum-declination jyā jointly with the exact 7200-year native ayana clock using piecewise-linear table geometry and rational interval intersections. Recover all feasible amplitude/phase regions and flag conflicts; no fitted constants or external astronomical data. The independent observed tilt remains a separate candidate, not an engine constant or a physical secular law.

Run `PYTHONPATH=optimized python -m ss_accuracy.obliquity_inverse examples/ss_obliquity_inverse.json` or pass the same JSON to the opt-in `solver_v4.py` dispatcher. The original engine and baseline calculations are unchanged.

## SIDDHANTIC-OBLIQUITY-02 — historical observations and geometry

[Obliquity menu — astronomer-by-astronomer atlas](https://jayakumarpommala.github.io/native-ss/#obliquity) · [Derived models and comparisons](https://jayakumarpommala.github.io/native-ss/#obliquity-derived) · [Evidence and outstanding gates](https://jayakumarpommala.github.io/native-ss/#obliquity-evidence)

The atlas has a dedicated mutually exclusive Obliquity menu with individual pages for the historical researchers, including Āryabhaṭa, Parameśvara, Nīlakaṇṭha, Bhūdhara, Raṅganātha, Kamalākara and Jagannātha, plus separate native and external model pages. Each page distinguishes author/source evidence, our derived geometry, nominal Swiss comparisons where available, and reference links. Inherited values are not counted as additional observations.

[Comparative Siddhantic report](research/siddhantic-obliquity/REPORT.md) · [Evidence and references](research/siddhantic-obliquity/EVIDENCE.json) · [Benchmark summary](research/siddhantic-obliquity/SUMMARY.json) · [Annual comparison](research/siddhantic-obliquity/ANNUAL_COMPARISON.csv)

Bhūdhara, an SS commentator (1572), distinguishes 24° and 23°30′17″ in a separate quadrant treatise. Delhi's reported 23°28′ (Śaka 1651) provides a second result family. A separate two-point historical secant gives −47.079″/nominal century and 28.362″ RMSE against 531 Swiss annual mean-tilt values (1500–2030). It does not authenticate raw observation campaigns or identify a physical law; later years are explicitly extrapolation. Solar and lunar inverse methods plus planetary projection identifiability are tested. Native constants and prior physical model remain unchanged.

## EXTERNAL-PHYSICAL-OBLIQUITY-01 — time-dependent law versus Swiss

[Physical law, benchmark and references](research/physical-obliquity/PHYSICAL_OBLIQUITY_V1.md) · [Full metric archive](research/physical-obliquity/COMPARISON_SUMMARY.json) · [Input JSON](examples/physical_obliquity_research.json) · [Live geometry](https://jayakumarpommala.github.io/native-ss/#geometry)

Separate opt-in external research, not an SS-native correction. Laskar (1986) is evaluated from the published physical secular coefficients without fitting Swiss; the 531 annual 1500–2030 comparisons give 0.047937″ RMSE and 0.095884″ maximum deviation, while 7,030 annual 5000 BCE–2030 CE comparisons give 0.689411″ RMSE and 0.983213″ maximum. The reduced La2004 long-period law is exploratory only. Actual Swiss 2.10.03 mean data use TT and Vondrák 2011; the models have related scientific lineage and are not independent observations. All 11,945 native boundaries are accounted for, with physical outputs only in declared model domains. Baseline and SS constants unchanged.

## SS-GEOMETRY-FRAME-01 — obliquity, kakṣā and explicit projections

[Source audit and references](research/ss-accuracy/GEOMETRY_FRAME_AUDIT_V1.md) · [Standalone geometry trace](examples/ss_geometry_trace.json) · [Synthetic 24-constraint request](examples/birth_workflow_source_geometry.json)

SS II.28 with inverse jyā interpolation yields exactly 24° obliquity
for both named witnesses. The continuous interpretation of the same
1397/3438 ratio (23.9751819°) is explicit and remains available. Neither
is an epoch-sensitive tilt. Legacy explicit caller values are preserved.
New obliquity observations test model compatibility, not age.

The geometry trace distinguishes mean and śīghrocca kakṣā, native
vikṣepa, the final already-geocentric śīghra triangle, SS additive
declination, spherical projection and longitude frame. An explicitly
named declination basis is supported in inverse requests. Input origin
is declared or marked legacy-assumed geocentric. No constants or
baseline/data are changed. The historical Mercury printed circumference
discrepancy is retained and logged.

## SS-NATIVE-EPOCH-AUDIT-01 — native source-phase verification

[Epoch, revolution, manda/śīghra audit and SS references](research/ss-accuracy/NATIVE_EPOCH_AUDIT_V1.md)

The exact mean helper now preserves signed fractional civil days and the 90°
Kali lunar apsis. An independent SS I–II source audit checks creation-derived
rotors, epoch coordinates, epicycle parameters and every true-position
correction stage for both source witnesses, including the uncorrected 1860
SS worked arithmetic. This verifies source arithmetic, not observed-sky
certification. It does not tune or replace any astronomical constant.

```sh
PYTHONPATH=optimized python -m ss_accuracy.native_epoch_audit --output /tmp/native_epoch_audit.json
```

## SS-BIRTH-DIAGNOSTICS-01 — error and rejection tracing

[Logger events, numerical guards and fault-injection tests](research/ss-accuracy/BIRTH_WORKFLOW_DIAGNOSTICS_V1.md)

Enable `"solver":{"strategy":"SECTOR_CLOCK","trace_diagnostics":true}`
to emit first-exclusion counts, certified rejection margins, and bounded
rational source-stage replays even for a completed no-match search.
Use CLI `--log-level DEBUG --log-file birth_workflow.log` for mean,
manda, śīghra and source comparison values. Nonfinite values and real
source replay mismatches fail loudly, while a completed no-match is
reported separately from software faults and incomplete search budgets.

## SS-SECTOR-CLOCK-01 — coupled celestial clock inversion

[Sector-clock algorithm, sources and validation](research/ss-accuracy/SECTOR_CLOCK_WORKFLOW_V1.md) · [Complete 23-constraint sector-clock JSON](examples/birth_workflow_sector_clock.json)

An optional inverse strategy analytically intersects native mean-rotation
families for the observed sectors before applying the existing true-position
interval and source-replay checks. Nine graha needles, auxiliary mean motions,
Earth's local clock and the stellar geometry share one native time variable.
Enable with `"solver":{"strategy":"SECTOR_CLOCK"}` and `"geometry":true`.
Multiple windows, unresolved boundaries and no matches are reported honestly;
a date is not imposed. The original interval strategy remains the default.

## SS-SKY-GEOMETRY-01 — geometry-first birth workflow

[Three-shell workflow and references](research/ss-accuracy/SKY_GEOMETRY_WORKFLOW_V1.md) · [Date-free geometry JSON](examples/sky_geometry_observations.json) · [Full birth JSON with geometry](examples/birth_workflow_geometry.json)

Earth-centered rays cross normalized Earth, graha and stellar shells.
Observed neighbor relationships and angle bands provide conservative
relative-longitude prefilters, while Sun/Moon directions yield conditional
nakṣatra and reconstructed SS Chapter VIII star candidates. Missing grahas,
lunar latitude and epoch remain unknown until evidence or a model candidate
resolves them. Add `"geometry":{"nearest_count":3}` to an existing birth
request, or use `mode: sky_geometry` for date-free projection.

## SS-BIRTH-WORKFLOW-02 — Gregorian, Julian and time-zone conversions

[Conversion documentation](research/ss-accuracy/BIRTH_TIME_CONVERSIONS_V1.md) · [Complete 23-constraint request](examples/birth_workflow_complete_23_constraints.json) · [Birth request with all time zones](examples/birth_workflow_all_timezones.json) · [Standalone historical conversion](examples/time_conversion_historical.json)

The birth workflow now accepts Julian and Gregorian input dates, fixed offsets,
named IANA time zones, and local mean time, and returns requested formats together
with the native Ahargaṇa. It distinguishes repeated/skipped civil times, handles
recorded historical offsets and recurring DST rules, and labels ancient named-zone
extrapolations explicitly. The pinned TZDB is a presentation/input layer, not a
change to the SS astronomical model. The independent `mode: time_conversion`
endpoint converts an instant without a birth search.

The complete synthetic JSON example covers all nine grahas, Lagna, all 14
constraint types, all three calendars and sixteen clock representations.
It searches 5000 BCE–2026 CE and recovers one confirmed candidate window
near 1200 BCE August 19, 04:37 local mean time; all 23 constraints match.
Run it directly:

```sh
python optimized/solver_v4.py --input examples/birth_workflow_complete_23_constraints.json --output /tmp/birth-complete.json
PYTHONPATH=optimized python -m unittest discover -s tests -p 'test_ss_birth_workflow_complete.py' -v
```

The fixture is synthetic, not evidence of a historical birth or physical sky accuracy.

## SS-BIRTH-WORKFLOW-01 — inverse birth year and local time

[Workflow documentation](research/ss-accuracy/BIRTH_WORKFLOW_V1.md) · [Full synthetic request](examples/birth_workflow_request.json) · [Partial-observation request](examples/birth_workflow_partial.json)

Opt in with `mode: birth_workflow`. Supply any combination of graha longitudes,
rāśi, nakṣatra/pāda, tithi, star references, relative positions, literal commutation
states, horizon observations or local clock bands, with location, fixed obliquity
and a historical search range. The engine returns all discovered candidate windows
(with pagination), exact-source replay checks and diagnostic coverage. No missing
input is invented, and ambiguous dates or budget exhaustion are explicitly reported.

```sh
python optimized/solver_v4.py --input examples/birth_workflow_request.json --output /tmp/birth.json
```

The 7,026-year synthetic blind search recovers the planted 1200 BCE local time in
an approximately 86-second candidate window. This is numerical recovery within
the source model, not independent physical astronomical or manuscript certification.

## SS-ACCURACY-20 — independent chapters and event consistency

[Validation report](research/ss-accuracy/ACCURACY20_REPORT.md) · [Chapter assertions](research/ss-accuracy/CHAPTER_REFERENCE_20.csv) · [Station audit](research/ss-accuracy/STATION_AUDIT_20.csv) · [Native events](research/ss-accuracy/NATIVE_EVENTS_20.csv) · [Formula scope](research/ss-accuracy/FORMULA_SCOPE_20.csv)

The new opt-in SS_SOURCE_RULES_V20 endpoint differentiates the existing position model, distinguishes knot sign changes, retains both traditional motion variants, computes native longitude-sector crossings and solves the coupled local contact geometry. Representative independent arithmetic spans 14 chapters; physical sky measurements and manuscript certification remain separate gates.

## SS-ACCURACY-19 — independent SS reference

[Independent calculation report](research/ss-accuracy/INDEPENDENT_ACCURACY_19.md) · [Precision comparison](research/ss-accuracy/INDEPENDENT_ACCURACY_19.csv) · [Motion consistency](research/ss-accuracy/MOTION_CONSISTENCY_19.csv) · [Station comparisons](research/ss-accuracy/STATION_CONSISTENCY_19.csv)

A separate high-precision SS I–II reference validates arithmetic and exposes differences between traditional daily motion, threshold-based retrogression and the derivative of its longitude. No empirical sky accuracy is claimed.

## SS-ACCURACY-18

[Report](research/ss-accuracy/ACCURACY18_REPORT.md) · [Operation review](research/ss-accuracy/LINK_REVIEW_18.csv) · [Proofs](research/ss-accuracy/SOURCE_PROOFS_18.json) · [Whish inventory](research/ss-accuracy/WHISH_VERSES_18.csv)

## SS-ACCURACY-17

[Results](research/ss-accuracy/ACCURACY17_REPORT.md) · [26-link disposition](research/ss-accuracy/LINK_REVIEW_17.csv) · [Whish authentication queue](research/ss-accuracy/WHISH_VERSES_17.csv)

## SS-ACCURACY-16

[Results and reproduction](research/ss-accuracy/ACCURACY16_REPORT.md) · [26 flagged links](research/ss-accuracy/LINK_REVIEW_16.csv) · [Trace](research/ss-accuracy/DIAGNOSTICS_16.jsonl)

## Historical SS-ACCURACY-15 diagnostics

[Run the logger and review findings](research/ss-accuracy/DIAGNOSTICS_15.md) · [Recorded trace](research/ss-accuracy/DIAGNOSTICS_15.jsonl)

## SS-ACCURACY-15

[Midnight reconciliation](research/ss-accuracy/ACCURACY15_REPORT.md) · [47 sources](research/ss-accuracy/REFERENCES_15.md) · [Whish leaf sides](research/ss-accuracy/FOLIOS_15.csv) · [500 verse records](research/ss-accuracy/WHISH_VERSES_15.csv)

The 6 February 1860 Washington start is Kali day 1,811,981. The 14 elapsed tithis printed in the calculation give 1,811,982 at the reference meridian. The source discrepancy is retained. The Whish catalogue supports six excerpt comparisons and reports an additional closing passage. Full transcription and observational certification remain open.

## SS-ACCURACY-14

[Results](research/ss-accuracy/ACCURACY14_REPORT.md) · [44 references](research/ss-accuracy/REFERENCES_14.md) · [Whish MS 12 scan](https://archive.org/details/raswhish12-12) · [Chapter evidence](research/ss-accuracy/CHAPTER_EVIDENCE_14.csv)

The Whish scan has 304 indexed pages. The 1860 printed day count differs by one day from the engine for 6 February. The dated examples test calculations. Full manuscript collation and observational certification remain open.

## SS-ACCURACY-13

[Audit report](research/ss-accuracy/ACCURACY13_REPORT.md) · [39 document and access references](research/ss-accuracy/REFERENCES_13.md) · [Evidence for each chapter](research/ss-accuracy/CHAPTER_EVIDENCE_13.csv)

All 14 chapters were reviewed. The reader links catalogue variants to their sources. The dated comparison from Parameśvara on III.11 tests a calculation under explicit assumptions. Complete manuscript collation and independent observational certification remain open.

## SS-ACCURACY-12

The [manuscript and observation audit](research/ss-accuracy/ACCURACY12_REPORT.md) links 29 selected passages in chapters I–IV to Penn manuscript images and records a further catalogue variant at XI.23. The [14-chapter matrix](research/ss-accuracy/CHAPTER_EVIDENCE_12.csv) distinguishes direct readings from missing observations. Full manuscript authentication and independent observational certification remain open in all chapters.

[Manuscript images by verse](research/ss-accuracy/PENN_LINKS_12.csv) · [Numerical comparisons](research/ss-accuracy/NUMERICAL_EVIDENCE_12.csv) · [Observation review](research/ss-accuracy/OBSERVATION_REVIEW_12.csv) · [Validation log](research/ss-accuracy/VALIDATION_12.log)

## SS-ACCURACY-11 (historical)

All 74 outstanding verses now have source-located working readings at 150 disputed sites. The other 426 records retain their earlier normalized agreements or edition decisions. These choices preserve the alternatives and do not establish a unique critical text. The numerical engine and baseline remain unchanged.

[Report](research/ss-accuracy/ACCURACY11_REPORT.md) · [Verse decisions](research/ss-accuracy/VERSE_ADJUDICATION_11.csv) · [Individual variants](research/ss-accuracy/LOCUS_EVIDENCE_11.csv) · [Reading impact](research/ss-accuracy/READING_IMPACT_11.csv) · [Tests](research/ss-accuracy/VALIDATION_11.log)

## SS-ACCURACY-10 (historical)

The V9 engine passed the 14 new chapter boundary tests and the existing registered fixtures. All 76 outstanding verses were reviewed at 153 variant sites. SS I.33 and V.10 have new edition-level decisions. Of 500 records, 426 now have normalized agreement or an edition decision. The remaining 74 include 56 with competing or mixed readings and 18 with incomplete evidence. Critical authentication and independent observational certification remain open.

[Report](research/ss-accuracy/ACCURACY10_REPORT.md) · [Variant evidence](research/ss-accuracy/LOCUS_EVIDENCE_10.csv) · [Pending readings](research/ss-accuracy/TEXT_REVIEW_QUEUE_10.csv) · [Validation log](research/ss-accuracy/VALIDATION_10.log)

## SS-ACCURACY-09 (historical)

- All 14 chapters, 500 Sanskrit verse records, 125 formula groups, 40 atomic rules and 171 parameters.
- All 145 active API operations tested; 162 explicit operator fixture assertions, 170/170 chapter-group-operation links and 40/40 atomic source-rule routes passed.
- V9 reports attempted, resolved and operation-specific coverage separately; guards unresolved dependency references. All prior numerical operations and V8 remain unchanged.
- All 77 V8 outstanding Sanskrit records re-reviewed using the Tattvāmṛta edition and derivative text/apparatus cross-checks. One further edition-level decision; 76 open (53 competing/mixed and 23 incomplete). Reading-specific interpretation gates are recorded. No critical text or independent observational certification.
- Frozen baseline/data/benchmark trees remain unchanged. Precision-first; no performance tuning or fitted parameters.

[Accuracy-09 report](research/ss-accuracy/ACCURACY09_REPORT.md) · [Formula ledger](research/ss-accuracy/MASTER_FORMULA_LEDGER.csv) · [Verse ledger](research/ss-accuracy/MASTER_VERSE_LEDGER.csv) · [Reading adjudication](research/ss-accuracy/VERSE_ADJUDICATION_09.csv) · [Reading impact](research/ss-accuracy/READING_IMPACT_09.csv) · [Remaining readings](research/ss-accuracy/TEXT_REVIEW_QUEUE_09.csv) · [Operation validation](research/ss-accuracy/CHAPTER_OPERATION_VALIDATION_09.csv) · [All-operation request](examples/ss_accuracy09_all_operations.json) · [Static source reader](https://jayakumarpommala.github.io/native-ss/)

## Run

Python 3.12, NumPy, SciPy, PyArrow and a C++17 compiler.

```sh
python -m pip install -r requirements.txt
bash run_ss_only_checks.sh
```

Source-only JSON request through optimized/solver_v4.py:

```json
{"mode":"source_accuracy","profile":"SS_SOURCE_RULES_V9","operation":"eclipse_magnitude","arguments":{"eclipsed_arcmin":"32","occulter_arcmin":"80","latitude_arcmin":"24"}}
```

To execute the complete declared-input example:

```sh
PYTHONPATH=optimized python -c 'import json; from ss_accuracy.api import run_accuracy_request; print(json.dumps(run_accuracy_request(json.load(open("examples/ss_accuracy09_all_operations.json"))), ensure_ascii=False))'
```

Use `chapter_manifest` to list registered groups, `chapter_execute` to run one chapter, or `engine_execute` to evaluate explicitly ordered chapter steps. Declare dependencies with `{"$result":"previous-step-id","path":["field"]}`. Missing groups and unresolved source results are returned, not inferred.

Specify a named SS jyā witness when requested. RANGANATHA_RECURRENCE and GRETIL_NUMBER_WORDS remain separate. No automatic choice of a contested text reading or absolute epoch axis.

## Repository layout

- baseline/ and data/: frozen original engine and archived inputs; never update them during the source-accuracy phase.
- optimized/ss_accuracy/: exact source-specific arithmetic, geometry, and numerical procedures.
- optimized/ss_recovered/: SS source-derived IV–VI modules, with explicit source dependency conventions.
- research/ss-accuracy/: Sanskrit text, ledgers, source audit, research report and tests.
- tests/: source-specific and baseline parity checks.
- benchmarks/: previous SS engine timings and parity records; performance is not the current target.
- site/: responsive static chapter reader generated by GitHub Actions.

Historical mixed-profile code and reports have been removed from the current tree; prior Git history remains intact. Unrelated legacy public endpoints were retired as part of this scope change; this does not change the frozen baseline or the existing optimized inverse/trajectory kernel.

### Opt-in source tracing

`optimized/solver_v4.py` can write a new structured JSONL trace without changing a request or its response:

```sh
PYTHONPATH=optimized python optimized/solver_v4.py \
  --input examples/ss_eclipse_intersections_2026.json \
  --output /tmp/ss-result.json --log-file /tmp/ss-run.log \
  --trace-json /tmp/ss-trace.jsonl --trace-detail
```

Omit `--trace-detail` for request and registered chapter-step boundaries without numerical eclipse-stage fields. Detailed traces may contain event times and intermediate positions; handle them accordingly. Trace files are created exclusively and never overwritten. Structured tracing permits one active session per process; unrelated thread contexts are not automatically included. Internal stage coverage is presently deepest for the R94 luminary and eclipse paths; other routed modes receive request-level tracing, and V9 chapter operations receive step-level tracing. See `research/ss-accuracy/STRUCTURED_TRACE_AUDIT_2026.md` for the 2026 NASA comparison, logging limitations and the two diagnostic fixes.
