# Lunar phase, pāta and clock: five eclipse windows

**Result: the discrepancies require both relative phase and Moon–node geometry in the tested implementation; these data do not uniquely identify a faulty SS constant or historical epoch.** The source model and constants remain unchanged. We measured phase roots independently of node-latitude crossings and checked two 2026 lunar eclipses as well as three earlier observation-context windows. No reference values were fitted or installed in SS.

## Source and comparison conventions

Burgess's translation and notes identify the true-position, manda, sine-interpolation, node and latitude procedures in [SS II](https://indike.org/pramana/in.astro.siddhanta.early.suryasiddhanta~en-burgess.2), particularly II.29–33, II.34–46 and II.56–58. See also the [Raṅganātha II.57 transcription](https://indike.org/pramana/in.astro.siddhanta.early.suryasiddhanta!ranganatha.2.57) and the earlier [historical clock and commentary review](SS_ECLIPSE_CLOCK_FRAME_DECOMPOSITION.md). These references do not by themselves certify a transformation from the SS plane and historical day count to Swiss ecliptic-of-date UT.

At each same numerical nominal UT-like instant, calculate the following circular residuals, SS minus Swiss, with the existing source formulae and jyā witness:

- **Phase:** Moon − Sun.
- **Axis:** mean lunar node − Sun.
- **Lunar node angle:** Moon − mean lunar node = phase − axis, modulo 360°.

A common longitude-zero rotation cancels from these differences, but a physical tilt of the reference planes does not. Swiss's analytical mean node and SS mean pāta are models with different definitions and are not measured node coordinates. The optional source ayana `SUBTRACT` reading is used for the separate absolute-node diagnostic; its physical equivalence to the Swiss frame is not established. Swiss geocentric apparent longitudes, ecliptic of date with nutation disabled, and Swiss ephemeris files are used as reference.

## Results

The sample times are the 2019 impact flash, the Swiss maximum associated with the 2021 Canberra shadow observation, a 2022 observed crater entry, March 2026 Swiss opposition, and August 2026 Swiss greatest eclipse. Only the flash and crater-entry times are directly observed events; they are not independent phase or node measurements. For each case, both models' nearest opposition roots are separately solved over a guarded ±1-day interval.

| Window | Phase residual | Node−Sun residual | Moon−node residual | SS opposition minus Swiss |
|---|---:|---:|---:|---:|
| Jan 2019 | −0.380° | +4.145° | −4.525° | +43.79 min |
| May 2021 | −0.402° | +4.133° | −4.535° | +42.97 min |
| Nov 2022 | +0.433° | +4.464° | −4.030° | −53.11 min |
| Mar 2026 | +0.168° | +4.064° | −3.897° | −19.64 min |
| Aug 2026 | +0.452° | +4.583° | −4.131° | −55.40 min |

All signs are SS minus Swiss. Differences sampled at a crater entry or greatest eclipse are not necessarily differences exactly at opposition. The near +4° axis difference and the smaller, alternating phase differences both contribute algebraically to the roughly −4° Moon–node discrepancy. Within the declared frame hypothesis, the absolute SS-minus-Swiss mean-node difference ranges +2.607° to +2.635°; this number cannot be interpreted as an independently established pāta epoch error.

As a counterfactual at the *same sample time*, evaluating the unmodified SS latitude rule with the Swiss Moon−mean-node angle changes August 2026 latitude from **+5.73′** to **+25.16′**, versus Swiss latitude **+27.74′**. Replacing Swiss mean node with Swiss true node in that hybrid calculation gives **+23.59′**. These are ordered mixed-model sensitivity inputs, not alternate SS predictions, observations, or separate additive physical causes. The trial indicates why the Moon–node argument matters; it does not prove that changing the SS mean pāta would correct the eclipse or identify which component caused the argument mismatch.

The time-reference check evaluates the same source axis at nominal UT + Swiss-model TT−UT as a hypothetical TT interpretation. At the five modern windows Swiss's model gives about **68.8–69.3 seconds**, changing the source phase by approximately **0.0094–0.0107°**. In these examples, this particular modern time-scale choice alone is much smaller than the sampled 0.168–0.452° phase residuals. It does **not** establish the SS ancient clock, bound its uncertainty, or rule out a larger epoch/day-origin error.

## Observational boundary

- The 2019 Seville paper records the impact flash at 04:41:38.09 UT ±0.01 seconds, during totality. Its precision is for the flash, not for U2; the earlier [event-state trace](SS_NODE_PARAMETER_IDENTIFIABILITY.md) contains the conditional source and Swiss comparison.
- Teske's 2022 report provides observed lunar crater shadow-entry times but no quantitative clock or edge uncertainty. Crater entry is not a U1/U2/U3/U4 whole-limb contact. The earlier trace flags cases occurring within the source model's global totality interval; visibility and shadow-edge qualifications remain.
- The 2021 Canberra shadow estimate is observer-derived. Its angular comparison uses Swiss Moon distance and is discussed in the [clock/frame and observation audit](SS_ECLIPSE_CLOCK_FRAME_DECOMPOSITION.md).
- NASA's 2026 catalog predicts a total lunar eclipse on 3 March and partial lunar eclipse on 28 August. These catalog classifications are independent reference predictions, not observed contact measurements. The earlier [four-event acceptance report](SS_OBSERVATION_FOUR_HOLDOUT.md) retains the August mismatch.

Thus neither the node rate nor mean-node epoch can be uniquely isolated here. A useful next discriminator is independent time-calibrated signed geocentric Sun/Moon positions and eclipse contacts with plane and uncertainty, at several anomalies and on both node branches, plus an authenticated source worked example fixing the SS clock and frame. A constant change would be an unsupported fit with the present evidence.

## Reproduce

```sh
PYTHONPATH=optimized SS_SWISS_EPHE_PATH=/path/to/ephe python benchmarks/ss-phase-node-clock-trace.py --log /tmp/ss-phase-trace-new.jsonl --output /tmp/ss-phase-trace-new.json
PYTHONPATH=optimized python -m unittest discover -s tests -p 'test_ss_phase_node_clock_trace.py'
```

Use a fresh log path because the structured logger deliberately rejects overwrites. [JSON results](SS_PHASE_NODE_CLOCK_TRACE.json) preserve sampled instants, opposition roots, mean/true-node and latitude counterfactuals, clock sensitivity, source links and limitations. Both Swiss and SS stages must complete for a case to be written.
