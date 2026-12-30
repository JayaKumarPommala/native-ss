# Sun–Moon phases, pāta and time conventions: March–August 2026

## Outcome

The prior ~35-minute August contact difference is primarily an opposition-timing difference in the March-reference-initialized model. It is **not resolved** here. Comparing intermediate NASA SKYCAL predictions finds a pronounced alternating pattern: all six intervening new moons in this sample are late in the source model, while the full moons after initialization are early. This contradicts an explanation consisting solely of a constant clock shift or a simple one-direction accumulated timing drift. It does not uniquely identify an erroneous SS rule, constant, or physical term.

Pāta, lunar mandocca, mean positions, true longitudes, true daily motion and source lunar latitude are included in every phase row. Fourteen actual source latitude-zero crossings are compared with NASA SKYCAL's lunar node events. NASA listings are **model predictions at minute resolution**, not measured observations. The March state is initialized from NASA's predicted equatorial coordinates and an approximate SS-plane mapping, so no result here independently validates a Kali epoch. No observer location, external ephemeris software, changed SS constant, or baseline modification is used. Historical references below are to electronic texts and an existing historical translation; no new manuscript collation is claimed.

## SS rules and commentary

* **Mean and true motion:** SS I and II give the revolution clock and manda-based corrected positions; the report records both mean and true quantities and daily motions. SS IV.2–5 uses true/mean daily motion in the apparent Moon and shadow sizes, tying motion to totality geometry.
* **Pāta and vikṣepa:** SS II.56–58 and IV.6–15 make the Moon–pāta relation and latitude relevant to eclipse geometry. Raṅganātha's electronically transcribed commentary on II.56–58 says the lunar pāta is to be taken as obtained in this context, distinguishing it from the planetary corrections discussed there. This supports tracing the received lunar node under this witness; it does not prove that every historical observation is reproduced.
* **Time:** SS II.46 and Burgess describe an equation-of-time component involving the Sun's bāhuphala. The code tests it as a *conditional* source-time interpretation. Its relation to the R94 nominal axis and NASA UTC has not been authenticated; applying it unconditionally could double-count a correction.

## Phase trace

Times below are SS nominal label minus NASA SKYCAL UTC, in minutes. SKYCAL's input is rounded to the nearest minute. The first row is near zero by construction, not independent validation. Source roots are computed with jyā manda and the existing March-initialized source core.

| NASA event, 2026 | Type | SS − NASA |
|---|---|---:|
| March 3 | Full | −0.60 |
| March 19 | New | +23.70 |
| April 2 | Full | −43.05 |
| April 17 | New | +34.47 |
| May 1 | Full | −65.65 |
| May 16 | New | +54.31 |
| May 31 | Full | −65.33 |
| June 15 | New | +67.98 |
| June 29 | Full | −54.72 |
| July 14 | New | +62.12 |
| July 29 | Full | −47.30 |
| August 12 | New | +35.48 |
| August 28 | Full | −35.71 |

The August 28 SKYCAL time is 04:18 UTC at minute resolution; NASA's detailed eclipse plot gives 04:18:26 UT, explaining the 26-second difference from the prior report. The sign-alternating pattern indicates phase-dependent differences in this comparison. It is consistent with a relative Sun–Moon motion mismatch but does not by itself locate the discrepancy in the Sun, Moon, mean rates, manda, or reference/time conventions.

In the implemented dependency graph, changing only the node phase changes latitude but **does not change the Sun–Moon opposition root**; a regression test verifies this. It follows that a pāta-only change cannot remove the August timing difference in this implementation. That does not establish that latitude, pāta or other physical effects are unimportant to contacts.

## Lunar latitude crossings

Source crossings are roots of the source latitude rule, searched with two-hour brackets over ±48 hours around each NASA event and checked for matching ascending/descending direction. Different ecliptic planes and longitude phase errors affect these crossing comparisons. In particular, they are **not direct measurements of a node-longitude error** or evidence for changing the node revolution count.

| NASA crossing, 2026 | Direction | Source crossing minus NASA |
|---|---|---:|
| March 3 | Descending | −1.20 h |
| April 13 | Ascending | −6.62 h |
| May 23 | Descending | +3.85 h |
| June 19 | Descending | +6.73 h |
| July 4 | Ascending | −0.02 h |
| August 27 | Ascending | −1.41 h |

All 14 crossings, source coordinates and latitudes are in `NASA_PHASE_NODE_TRACE_2026.json`. No assumption has been made that the NASA ecliptic of date and the source plane are identical.

## Time and reference-plane controls

A conditional application of the existing II.46 bāhuphala rule to both source luminaries shifts the March full-moon root **−7.51 minutes** and the August full-moon root **+7.11 minutes** relative to their respective nominal roots. Applied as a numerical sensitivity without reinitialization, the August comparison changes from −35.71 to **−28.60 minutes**; March also changes from −0.60 to −8.11 minutes. It is not an authorized UTC conversion or a correction of the prediction. Its changing effect cannot on its own reconcile the sampled pattern, and March anchoring must be reconsidered before any physical interpretation of the alternative clock.

As a reference-only geometry sensitivity, the equatorial coordinates NASA prints for March and August greatest eclipses were each rotated about the same assumed equinox into planes differing by ±1° around the declared SS-plane tilt. The reference March-to-August relative-longitude change varied from −0.688′ to −0.528′, versus the existing source/reference change residual of approximately +17.478′. This narrow, specified rotation cannot account for that residual in this experiment. It is not a complete frame-uncertainty bound, does not change the SS obliquity constant or plane used to predict, and does not resolve all frame or time-scale conventions. A common longitude-origin rotation cancels from a Moon–Sun difference only when applied equally to both bodies.

## March totality remains open

The previous source-rule check found source totality of 51m 16s against NASA's 58m 19s. SS IV.2–5 determines both the lunar disk and shadow disk from daily motions; the source shadow is smaller and Moon larger at the reference instant, leaving the totality threshold 1.009′ smaller than the printed NASA threshold. An illustrative source IV.12–13 fixed-state chord calculation showed the difference was of the correct magnitude to affect totality, but it neither changes the SS disk constants nor uniquely attributes the discrepancy. Pāta, latitude, true motion, changing shadow size and the reference plane remain material. See `NASA_LUNAR_CONTACT_TRACE_2026.md`.

## Reproduce and verify

```sh
PYTHONPATH=optimized python benchmarks/ss-nasa-phase-node-trace-2026.py --debug
PYTHONPATH=optimized python -m unittest discover -s tests -p 'test_nasa*.py'
```

Inputs: `NASA_SKYCAL_MAR_AUG_2026.json`. Results: `NASA_PHASE_NODE_TRACE_2026.json`. The logger `ss.audit.phase_node_2026` records each phase residual, source latitude and node-crossing offset. The source trace uses fixed constants, and the alternative II.46 and reference-only plane rotations are explicitly labelled controls.

## Sources

1. [NASA SKYCAL, 2026](https://eclipse.gsfc.nasa.gov/SKYCAL/SKYCAL.html?cal=2026). Sky Events Calendar by Fred Espenak and Sumit Dutta (NASA's GSFC). Times rounded to minutes; source prediction, not observation.
2. [NASA, 2026 March 3 lunar eclipse](https://eclipse.gsfc.nasa.gov/LEplot/LEplot2001/LE2026Mar03T.pdf) and [August 28 lunar eclipse](https://eclipse.gsfc.nasa.gov/LEplot/LEplot2001/LE2026Aug28P.pdf).
3. [Sūrya Siddhānta II with Burgess translation](https://indike.org/pramana/in.astro.siddhanta.early.suryasiddhanta.2), [II.46 and Burgess commentary](https://indike.org/pramana/in.astro.siddhanta.early.suryasiddhanta.2.46), [Raṅganātha on chapter II](https://indike.org/pramana/in.astro.siddhanta.early.suryasiddhanta!ranganatha.2).
4. [Sūrya Siddhānta IV.1–15 and Burgess translation](https://indike.org/pramana/in.astro.siddhanta.early.suryasiddhanta.4).
