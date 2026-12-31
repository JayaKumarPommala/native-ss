# Lunar latitude crossings in observed eclipse cases

The unchanged SS pipeline and Swiss predict same-direction geocentric lunar latitude zero crossings several hours apart in four eclipse windows. These are **model-computed node crossings**, not directly observed crossing times. The results are not sufficient to attribute the difference to a particular SS constant or to certify the Kali epoch. The source time axis is nominal UT-like and the historical physical frame and clock remain unresolved.

| Eclipse window | Evidence used to locate window | SS crossing (UT-like) | Swiss crossing (UT) | SS minus Swiss |
|---|---|---|---|---:|
| 2019 Jan 21, ascending | Seville impact flash | Jan 21 05:34:41 | Jan 20 22:48:23 | +6.77 h |
| 2021 May 26, descending | Canberra shadow estimate; Swiss maximum used to center search | May 27 04:21:42 | May 26 19:36:59 | +8.75 h |
| 2022 Nov 8, ascending | Louisville crater entry | Nov 8 12:58:26 | Nov 8 06:07:33 | +6.85 h |
| 2026 Mar 3, descending | Swiss modeled opposition | Mar 3 11:28:36 | Mar 3 04:35:11 | +6.89 h |

The eclipses provide independently reported observational context for the first three rows, not independent measurements of the tabulated zero crossings. The fourth search center is a Swiss calculation. SS uses its own corrected Moon, Rahu and existing jyā-based latitude rule, with source maximum latitude unchanged. Swiss uses geocentric apparent lunar latitude, ecliptic of date, no nutation, and SWIEPH; fallback is rejected. Each root is bracketed in a ±5-day window and classified from its latitude slope. A switch of common longitude zero cancels in Moon-minus-node, but this does not prove that the SS and Swiss physical planes, clocks, or mean and instantaneous nodes match. The model is not refitted to these observations.

The 2019 and 2022 ascending crossing offsets differ by only 0.076 h; the 2021 and 2026 descending offsets differ by −1.855 h. These are differences of selected crossing offsets, not independent estimates of a constant node rate: lunar phase, plane, clock, periodic perturbations and branch selection all enter. The results therefore do not support claiming the pāta revolution count alone is responsible.

## Phase, shadow and clock context

The [preceding clock and frame decomposition](SS_ECLIPSE_CLOCK_FRAME_DECOMPOSITION.md) checked Swiss UT/TT and coordinate conversion internally, but did not authenticate the ancient SS clock or physical plane. The measured 2019 impact flash has a stated ±0.01 s uncertainty for the flash, not for eclipse U2. The 2022 crater-entry report gives no quantitative timing/edge uncertainty. The 2021 observers' umbral diameter estimate 8,800 km comes with a subjective 8,030–9,651 km range; an alternative reduction gives 10,034 km. Converting the SS angular shadow using Swiss distance gives approximately 9,652 km at Swiss maximum, a mixed-model comparison, not an observational certification. These records do not individually determine Sun–Moon phase, node, clock and shadow size.

SS II.56–58 and the available commentary ground the lunar latitude and node calculations; IV and V govern lunar and solar eclipses, including shadow and observer geometry. A specific undocumented historical plane or clock is not asserted to follow from them. No source formula, baseline, or constant was modified, and there is no claim that the remaining discrepancies have been resolved.

## Sources

- [Burgess, *Translation of the Sûrya-Siddhânta*, with notes](https://www.wilbourhall.org/pdfs/suryaenglish.pdf), II.56–58, III and IV–V. This published translation and commentary are not a collation of all manuscript readings.
- [Madiedo et al., observed 2019 lunar flash](https://arxiv.org/abs/1905.04487); the flash precision does not apply to totality contacts.
- [Teske, observed 2022 crater entries](https://alpo-astronomy.org/content/Eclipse/Reports/2022-11-08/Crater_Timings_Teske.pdf).
- [Lonsdale et al., 2021 umbral-diameter estimates](https://britastro.org/journal_contents_ite/using-a-lunar-eclipse-to-measure-the-diameter-of-the-earths-shadow).
- [NASA 2026 eclipse overview](https://eclipse.gsfc.nasa.gov/OH/OH2026.html), independent catalog context, not measured contact times.

## Reproduce

Install pyswisseph and SciPy and obtain the Swiss ephemeris files for these years. Run with a **new log filename**; the logger deliberately refuses to overwrite existing logs.

```sh
PYTHONPATH=optimized SS_SWISS_EPHE_PATH=/path/to/ephe python benchmarks/ss-observed-eclipse-node-crossings.py --log /tmp/ss-nodes-new.jsonl --output /tmp/ss-nodes-new.json
PYTHONPATH=optimized python -m unittest discover -s tests -p 'test_ss_observed_eclipse_node_crossings.py'
```

The accompanying [JSON](SS_OBSERVED_ECLIPSE_NODE_CROSSINGS.json) retains root times, slopes, residuals and caveats. Future work requires time-calibrated independent contact measurements or reduced geocentric lunar positions, with frame and uncertainty, and a source-grounded historical time mapping before assigning a unique cause.
