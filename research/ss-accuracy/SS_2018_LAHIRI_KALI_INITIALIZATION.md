# Swiss Lahiri values at the declared Kali epoch and forward test

**Result: with the selected Swiss Lahiri initialization and unchanged SS rates, the 2018 and 2022 lunar eclipse windows both miss the umbra.** This is an experimental change of initial state, not a change to the SS constants or baseline. The result is sensitive to the assumed ancient time scale and does not certify the Kali epoch or identify a unique historical error.

## Epoch and values

The selected `R94_NOMINAL_JD` source origin is JD **6355425127/10800 = 588465.289537037**. If this numeric JD is interpreted as UT and converted using the proleptic Julian calendar, it corresponds to astronomical year **−3101, February 17, 18:56:56**, i.e. **3102 BCE** (there is no year zero in BCE notation). The UT interpretation is an experiment, not an independently established historical time.

The following are Swiss Ephemeris **geocentric Lahiri** outputs for this numeric JD under that UT hypothesis. `FLG_SWIEPH | FLG_NONUT | FLG_SPEED | FLG_SIDEREAL` is used for Sun, Moon and lunar points; fallback from Swiss files is rejected. Sun and Moon are apparent true longitudes, while the node and apsides are mean modeled points. The solar apsis is explicitly derived from its tropical output minus the matching Lahiri ayanāṃśa.

| Quantity | Swiss Lahiri value |
|---|---:|
| Sun true longitude | 351.160537° |
| Moon true longitude | 0.458964° |
| Lunar geocentric latitude | +66.126′ |
| Mean lunar pāta | 193.727062° |
| Mean lunar apogee | 91.577607° |
| Mean solar apogee | 63.018638° |

For reproducibility, the mean solar-apogee tropical value is 16.376056° and the Lahiri ayanāṃśa is 313.357418°; `(16.376056 − 313.357418) mod 360 = 63.018638°`. In this installed Swiss binding, solar `nod_aps` returned the same value with and without `FLG_SIDEREAL`. The new diagnostic explicitly requests tropical output and applies the matching Lahiri rotation, preventing a mixed-frame initialization. This is a correction in the experimental diagnostic, not a verified defect in the production SS engine.

The Swiss mean lunar node and apogee are calculated analytical quantities, not measured ancient positions; an SWIEPH flag is not proof that those mean points are directly computed from the planetary/lunar files. The solar mean apogee is treated here as analogous to SS solar mandocca, and the lunar mean apogee as lunar mandocca. The common physical ecliptic, equivalence of mean apsides and historical SS mandoccas, and the historical time origin are assumptions, not verified facts. Swiss documents its node and apsis calculations in the [programmer's reference](https://www.astro.com/swisseph/swephprg.htm).

## Initializing the unchanged SS laws

Using the Swiss node and mean apsides as the initial node and mandoccas, the existing SS jyā manda formula is numerically inverted to recover mean Sun **349.068800°** and mean Moon **355.443507°** that reproduce the selected Swiss **true** longitudes. Epoch Sun and Moon true-longitude replay residuals are below 10⁻⁷°. This is a mathematical closure check, not independent observation.

The initialized SS lunar latitude is **+61.952′**, versus Swiss **+66.126′** at that instant: matching Sun, Moon and node does not make the two latitude models identical. The source `UNVE_R94_DECLARED` jyā rule and unmodified 270′ maximum are retained. No production state was changed.

## Forward validation

Two eclipse images, neither used to derive the Kali initialization, supply held-out event contexts: the [ESA 27 July 2018 total-eclipse photograph](https://www.esa.int/About_Us/ESAC/Lunar_eclipse_27_July_2018) and the [NASA/USGS Landsat image during the 16 May 2022 eclipse](https://ntrs.nasa.gov/api/citations/20230010150/downloads/montanaro_TIRS_eclipse_SPIE_12686.pdf). Their reported image times are not independent measured limb contacts. Swiss opposition is a modeled reference, not an observed eclipse maximum.

| Source path | 2018 opposition − Swiss | 2018 source window | 2022 opposition − Swiss | 2022 source window |
|---|---:|---|---:|---|
| Original SS baseline | −103.61 min | Partial candidate | +28.24 min | Total candidate |
| Lahiri values at Kali 0, numeric epoch treated as UT | −1016.22 min | No umbral candidate | −646.84 min | No umbral candidate |
| Lahiri values at same numeric epoch treated as TT | +321.41 min | No umbral candidate | +690.53 min | No umbral candidate |

For the UT-initialized case, the 2018 source opposition is 03:24:08 nominal UT-like versus Swiss 20:20:21 UTC. The source minimum separation in the ±6-hour sampled window is 138.898′, compared with an outer umbral overlap threshold of 52.019′. At ESA's 21:03 UTC image time, this diagnostic also says no umbra. The 2022 image-time result is likewise no umbra, whereas the unmodified SS baseline's diagnostic is total at the recorded image time.

The test uses the source latitude recomputed from Moon and node through the sampled window, with the opposition's fixed source diameters and local linear longitude rate. It is not a contact-time or observer-visibility validation and cannot prove absence outside the tested event window. Both UT and TT source propagations evaluate modern events on the same nominal UT-like axis; they are alternative initial-state sensitivities, not two independently validated historical clocks.

## Ancient time-scale sensitivity

For the same numeric JD, Swiss's modeled TT−UT is about **78,561 seconds (21 h 49 m 21 s)**. Treating the numeric JD as TT yields a Swiss Sun of 350.273581°, Moon of 348.017034°, node of 193.775250°, lunar mean apogee of 91.475771° and mean solar apogee of 63.017933°. This is a different physical instant from treating it as UT; it is not an uncertainty bound. Swiss documents that direct historical ΔT constraints are much later than this epoch and that its earlier values are modeled ([Swiss ΔT documentation](https://www.astro.com/swisseph/swisseph.htm)).

The combined test does not isolate whether phase initialization, node, apsis correspondence, rates, frame or clock is chiefly responsible. The 2018 and 2022 misses cannot be cured by presenting the seeded 2018 event as a prediction: neither was used as an anchor, and the tested initialization actually performs worse for these two cases. SS constants and the original baseline are unchanged.

## Reproduce

Swiss planetary and lunar ephemeris files covering approximately 3102 BCE and 2018–2022 are required; the script rejects fallback. Use a fresh log filename.

```sh
PYTHONPATH=optimized SS_SWISS_EPHE_PATH=/path/to/ephe python benchmarks/ss-2018-lahiri-kali-initialization.py --log /tmp/kali-lahiri-fresh.jsonl --output /tmp/kali-lahiri.json
PYTHONPATH=optimized python -m unittest discover -s tests -p 'test_ss_2018*py'
```

The [machine-readable result](SS_2018_LAHIRI_KALI_INITIALIZATION.json) contains both initial time hypotheses, complete states, root times, thresholds, sample results and qualifications.
