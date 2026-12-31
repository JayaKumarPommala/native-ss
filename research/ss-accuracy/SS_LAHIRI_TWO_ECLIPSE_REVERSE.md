# Two-eclipse reverse trace: Swiss Lahiri and SS

**Result: the 2018 and 2022 Swiss opposition states reverse to similar effective SS lunar-node origins, but different effective Sun/Moon mean origins.** Using either event to initialize the unchanged SS model gives a total *candidate window* for the other event, yet misses the other event's recorded total-eclipse image time. This is a two-point diagnostic, not an authenticated Kali epoch or a correction to SS.

## Exact comparison setup

Positions below are evaluated at **Swiss modeled true opposition**, not observed greatest eclipse or observed contact. Swiss uses geocentric `SIDM_LAHIRI`, `FLG_SWIEPH | FLG_NONUT | FLG_SPEED | FLG_SIDEREAL`; fallback from Swiss planetary/lunar files is rejected. Its lunar node and mean apogee are analytical mean model points, not direct ancient observations. The solar apogee is explicitly converted from tropical to Lahiri using the matching ayanāṃśa.

The SS source is `UNVE_R94_DECLARED` for lunar latitude and manda jyā, with `R94_NOMINAL_JD` treated as UT-like. A common physical ecliptic/longitude frame and SS mean node ↔ Swiss mean-node comparability are assumed for the comparison, not authenticated. The epoch and SS revolution counts remain as implemented. The Swiss model and [Raṅganātha II.57](https://indike.org/pramana/in.astro.siddhanta.early.suryasiddhanta!ranganatha.2.57) are used for their separate roles: the former supplies a reference state; the latter describes the calculated lunar node and the jyā-based latitude method.

## Swiss Lahiri and SS at the same instants

### 27 July 2018, Swiss opposition **20:20:21 UTC**

| Quantity | Swiss Lahiri | Original SS baseline | Lahiri-at-Kali SS experiment |
|---|---:|---:|---:|
| Sun true longitude | 100.635133° | 100.121285° | 89.080349° |
| Moon true longitude | 280.635133° | 280.917353° | 276.904719° |
| Lunar mean pāta | 101.777249° | 105.709764° | 119.436826° |
| Moon−pāta | +178.857884° | +175.207588° | +157.467893° |
| Lunar latitude | +6.339′ | +22.560′ | +103.410′ |
| Moon−Sun−180° | approximately 0° | +0.796068° | +7.824370° |

The Swiss mean lunar apogee is 274.841655° and solar mean apogee is 79.154723°. The [ESA photograph](https://www.esa.int/About_Us/ESAC/Lunar_eclipse_27_July_2018) at 21:03 UTC is an independent total-eclipse image, not a measured opposition or contact time.

### 16 May 2022, Swiss opposition **04:14:09 UTC**

| Quantity | Swiss Lahiri | Original SS baseline | Lahiri-at-Kali SS experiment |
|---|---:|---:|---:|
| Sun true longitude | 31.134469° | 30.973629° | 19.960307° |
| Moon true longitude | 211.134469° | 210.716733° | 205.777913° |
| Lunar mean pāta | 28.206929° | 32.149411° | 45.876473° |
| Moon−pāta | −177.072460° | +178.567322° | +159.901440° |
| Lunar latitude | −15.407′ | +6.751′ | +92.711′ |
| Moon−Sun−180° | approximately 0° | −0.256896° | +5.817606° |

The Swiss mean lunar apogee is 69.310710° and solar mean apogee is 79.295711°. The NASA/USGS Landsat image time 04:22:38 UTC is an independent image state, not a measured opposition or Earth-centered limb contact.

## Reverse to the declared Kali 0

For each event **separately**, invert the existing SS manda calculation using the Swiss true Sun/Moon and **hold the original source solar/lunar mandoccas** at that event. Propagate the resulting mean Sun/Moon backward using the unchanged SS rates. Propagate Swiss's modeled mean node backward with the existing SS node rate. This produces an *effective* SS mean starting state that would reproduce that event's target longitudes; the output depends on the held apsides, assumed clock and common frame. Inverse/forward closure is below 10⁻⁷° by construction.

| Effective Kali 0 mean | Inferred from 2018 | Inferred from 2022 | 2022 minus 2018 |
|---|---:|---:|---:|
| Sun | 0.532346° | 0.165079° | −0.367267° |
| Moon | 359.690248° | 0.391253° | +0.701005° |
| Lunar pāta | 176.067485° | 176.057518° | −0.009967° |

Angles in the last column are wrapped to −180°…+180°. The two effective pāta origins differ by about **0.60′**, while effective Sun and Moon means differ by 0.37° and 0.70°. This is a local two-event consistency result using the same mean-node model and source rate. It does **not** prove the physical node at Kali 0 or uniquely distinguish rate, clock, reference-plane and apsis effects over five millennia.

## Cross-test without changing SS constants

Set the three effective starting offsets derived from the first opposition in an **isolated experimental core**, keep source rates and source apsides unchanged, then evaluate the other event:

| Reverse anchor → holdout | SS opposition minus Swiss holdout opposition | SS window | At reported holdout image time |
|---|---:|---|---|
| 2018 → 2022 | +121.60 minutes | Total candidate | No umbral overlap |
| 2022 → 2018 | −129.27 minutes | Total candidate | No umbral overlap |

The ±6-hour source window uses opposition-fixed diameters, local source relative longitude speed and dynamically recomputed Moon–node latitude; a candidate is not a measured contact or global-visibility certificate. The 2018→2022 image-time outer-margin is only **+0.259′**, so that individual image-state classification is close to the threshold and not robust to unquantified geometry and clock uncertainty. The 2022→2018 outer-margin is +27.537′. The opposition comparisons, image times, and eclipse maximum are distinct quantities.

The cross-test demonstrates that matching one event does not reproduce the recorded state of the other under these assumptions. It does not show which particular SS parameter or reading is incorrect. The 2018 case remains unresolved; no source constant, production initialization or baseline was changed, and none of these event-derived offsets was promoted.

## Reproduce

```sh
PYTHONPATH=optimized SS_SWISS_EPHE_PATH=/path/to/ephe python benchmarks/ss-lahiri-two-eclipse-reverse.py --log /tmp/two-eclipse-reverse-fresh.jsonl --output /tmp/two-eclipse-reverse.json
PYTHONPATH=optimized SS_SWISS_EPHE_PATH=/path/to/ephe python -m unittest discover -s tests -p 'test_ss_lahiri_two_eclipse_reverse.py'
```

The [JSON](SS_LAHIRI_TWO_ECLIPSE_REVERSE.json) records both full same-time states, exact inverse offsets, cross-tests and qualifiers. Swiss files are required for the Kali and modern windows and fallback is rejected; log filenames must be fresh.
