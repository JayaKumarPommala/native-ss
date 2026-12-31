# Kali 0 → 2018 and reverse: SS and Swiss Lahiri

**Result: reverse engineering can force the 2018 sample to agree in a diagnostic, but it does not identify a justified SS correction.** The source forward path closes exactly under the selected Kali origin and revolution laws. The inferred starting offsets depend on holding the source apsides, rates and nominal clock fixed and on treating the 2018 Swiss state as the target. They are not independent evidence of the actual Kali 0 states. No offset, constant or inferred rate was applied to the baseline.

## Sources and clock

The calculation uses the existing `R94_NOMINAL_JD` origin, creation-derived source phases, `UNVE_R94_DECLARED` jyā for both manda and lunar latitude, and the SS rates already present in `exact.py`. Source rules are SS I.29–44, I.53–58 and II.34–58; [Raṅganātha II.57](https://indike.org/pramana/in.astro.siddhanta.early.suryasiddhanta!ranganatha.2.57) says to use the calculated lunar node as obtained and describes the Moon–node jyā and radius for lunar latitude. [Raṅganātha IV.15](https://indike.org/pramana/in.astro.siddhanta.early.suryasiddhanta!ranganatha.4.15) discusses iterating Moon and node motion at eclipse contacts. These readings do not establish a clock mapping or supply the three reverse-engineered offsets below.

The test instant is the [ESA eclipse photograph](https://www.esa.int/About_Us/ESAC/Lunar_eclipse_27_July_2018), 27 July 2018 23:03 CEST = 21:03 UTC. Its source nominal JD is assumed numerically UT-like. Swiss uses Lahiri, geocentric `FLG_SWIEPH | FLG_NONUT | FLG_SPEED | FLG_SIDEREAL`; fallback to a non-Swiss ephemeris is rejected. SS and Swiss reference planes and the historical civil-time interpretation of Kali 0 are not independently established as identical. Swiss positions and mean node are model results, not direct measurements; ESA's photograph is not a measured U1–U4 contact.

## Forward path from the declared Kali 0

The code's nominal origin is JD **6355425127/10800**, with **1,869,862.087546** elapsed nominal days to the ESA sample. The source initial phases and exact rate-based forward calculation give:

| Source parameter | Kali 0 mean | Rate, °/day | 2018 mean |
|---|---:|---:|---:|
| Sun | 0.000° | +0.985602655 | 101.037201° |
| Moon | 0.000° | +13.176352147 | 281.330937° |
| Lunar pāta | 180.000° | −0.052984812 | 105.708195° |
| Solar mandocca | 77.130° | +0.00000008829 | 77.295097° |
| Lunar mandocca | 90.000° | +0.111382910 | 280.681293° |

The source mean Sun and Moon coincide at Kali 0; their **true** source positions need not coincide because the two manda corrections differ. In this implementation they are 2.120902° and 5.046038°, respectively, at the nominal epoch. Source mean phase reduction closes to numerical precision at 2018 for each listed parameter; this verifies arithmetic consistency, not the historical epoch or observational accuracy.

For context, Swiss Lahiri at the **same numerical JD** gives true Moon−Sun +9.298427°; the source true difference is +2.925136°. This is not a measurement of the ancient sky or proof against an epoch: Swiss models TT−UT at that date as about **78,561 seconds**, and ancient clock, ΔT, plane and calendar assumptions materially affect the comparison. The two true-position quantities must not be compared with mean conjunction as if they had the same definition.

## Reverse engineering the 2018 state

At the ESA time, the calculation numerically inverts the **existing SS manda function** to find the mean Sun and Moon that would reproduce Swiss Lahiri's true longitudes, while holding the SS solar and lunar apsides at their unmodified 2018 values. It then subtracts the unchanged SS mean motions over the entire elapsed interval. The node is similarly back-propagated from Swiss's modeled mean node using the existing SS node rate.

| Parameter | Actual source Kali mean | Inferred effective Kali mean | Diagnostic offset |
|---|---:|---:|---:|
| Sun | 0.000000° | 0.532466° | +0.532466° |
| Moon | 0.000000° | 359.683312° | −0.316688° |
| Lunar pāta | 180.000000° | 176.067485° | −3.932515° |

Forward replay reproduces the target Sun and Moon to better than 10⁻⁷° by construction. This is **an inverse solution using the same 2018 target**, not a successful independent forecast. The inferred effective initial values need not equal Swiss's actual reconstructed Kali positions; apsis, historical epoch, clock, mean-node convention, rate and entire-revolution ambiguity can produce other solutions. At one endpoint, a phase offset is mathematically interchangeable with an appropriate rate offset on a selected circular branch; neither can be identified independently from this event alone.

## Controlled substitutions at the ESA time

The following are counterfactuals only. Each uses the unchanged source shadow and Moon diameters fixed at the unmodified source opposition; the calculations do not alter production constants or predict contact times. The three offsets are derived from the same event that is being tested.

| Diagnostic change at source initialization | Phase from opposition | Source latitude | Fixed-geometry result at image time |
|---|---:|---:|---|
| None | +1.124° | +20.884′ | No umbral overlap |
| Pāta offset only | +1.124° | +2.368′ | No umbral overlap |
| Sun and Moon offsets only | +0.321° | +22.237′ | Partial overlap |
| All three offsets | +0.321° | +3.727′ | Total at this single sample |

The totality result in the last row is conditioned on the Swiss event positions and cannot validate the SS model. The table shows why a node-only change does not solve the source's observed-time phase problem, and why a phase-only adjustment does not repair the source latitude in this setup. The SS jyā latitude after all three substitutions is still not identical to Swiss latitude: its source latitude rule and the Swiss reference model differ. The historical source clock and physical ecliptic plane remain unverified.

## Disposition and reproducibility

No SS-backed implementation defect or historically authenticated correction emerged. The event is unresolved, despite a successful algebraic inversion. The prior [Lahiri stage trace](SS_2018_LAHIRI_STAGE_TRACE.md) records the unmodified 103.6-minute phase difference and 4.0′ totality-threshold margin. A meaningful next gate would independently test the same unmodified path against a time- and plane-qualified historical worked calculation and multiple held-out eclipse observations; changing constants or fitting this eclipse cannot establish a historical root cause.

The logger records the forward phases, reverse estimates, each counterfactual and failures. An argument-name collision found in the new diagnostic logger was fixed during development; it was not a production eclipse bug.

```sh
PYTHONPATH=optimized SS_SWISS_EPHE_PATH=/path/to/ephe python benchmarks/ss-2018-kali-lahiri-reverse.py --log /tmp/ss-kali-reverse-fresh.jsonl --output /tmp/ss-kali-reverse.json
PYTHONPATH=optimized python -m unittest discover -s tests -p 'test_ss_2018*py'
```

Both modern and approximately 3102 BCE Swiss ephemeris files must be available in the supplied directory; a fresh log path is required. Full stage values and uncertainty qualifications are in [SS_2018_KALI_LAHIRI_REVERSE.json](SS_2018_KALI_LAHIRI_REVERSE.json).
