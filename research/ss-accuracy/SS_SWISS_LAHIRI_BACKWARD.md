# Swiss Lahiri backward samples versus uninitialized SS forward path

**Result: this comparison does not initialize SS with Swiss data.** Swiss Lahiri is evaluated independently at the 2018 and 2022 eclipse oppositions, at the declared Kali 0, and at 100-year checkpoints between them. The unmodified SS source is evaluated at the same numerical times from its own creation-derived Kali mean phases and revolution counts. Their phase and node residuals change substantially across the interval under the stated clock and frame assumptions.

This is a **backward chronological sampling of Swiss ephemeris states**, not an integration backward from an observed eclipse. A Swiss ephemeris is a mathematical reconstruction evaluated at each time; the 100-year points are not historical observations. Sampling and modulo arithmetic do not establish how many cycles occurred between points or a continuous accumulated phase curve.

## Reference conventions

Swiss Ephemeris is the calculation library/data; **Lahiri** is its specified sidereal longitude convention. The Swiss path here explicitly uses `SIDM_LAHIRI` with `FLG_SWIEPH | FLG_NONUT | FLG_SPEED | FLG_SIDEREAL` on geocentric states. Fallback is rejected for requested Sun and Moon calls. Swiss mean lunar node and apogee are analytical model quantities; returned flags alone do not prove those points derive from files. The solar mean apogee is requested tropically and converted by the matching Lahiri ayanāṃśa because the installed solar `nod_aps` binding returned the same angle with/without sidereal flag. The Swiss and SS mean apsides and nodes are used as comparison proxies, not asserted to have identical physical definitions.

The SS path is the original `R94_NOMINAL_JD`, creation-derived source mean phases and `UNVE_R94_DECLARED` jyā for both manda and lunar latitude. No Swiss longitude, apsis, node, inferred phase, or fitted offset is passed to the SS core; only the same numerical evaluation JD is used for both calculations. SS I.29–58 governs the implemented source epoch/mean laws; II.34–58 provides manda and the lunar node/latitude rules. [Raṅganātha II.57](https://indike.org/pramana/in.astro.siddhanta.early.suryasiddhanta!ranganatha.2.57) discusses using the calculated lunar node and radius for lunar latitude.

The nominal Kali origin is JD **588465.289537**. The main comparison treats that number and the SS modern axis as UT-like; neither the historical epoch-to-UT mapping nor the SS and Swiss physical ecliptic planes are independently authenticated. Lahiri merely chooses a longitude zero within Swiss; cancellation of a common zero from relative angles does not remove a physical-plane or clock mismatch. Swiss's modeled TT−UT at this nominal ancient JD is **78,561 seconds**, about **21 h 49 min**; this is a model value, not a measured uncertainty bound. Astronomical year numbering is used in the dataset: year 0 = 1 BCE and year −3101 = 3102 BCE.

## Kali 0: separate calculations at the same numerical instant

| Parameter | Swiss Lahiri | Original SS | SS − Swiss |
|---|---:|---:|---:|
| Sun true longitude | 351.160537° | 2.120902° | +10.960365° |
| Moon true longitude | 0.458964° | 5.046038° | +4.587074° |
| Lunar mean node / pāta | 193.727062° | 180.000000° | −13.727062° |
| Moon−Sun | +9.298427° | +2.925136° | −6.373291° |
| Moon−node | +166.731902° | −174.953962° | +18.314136° |
| Lunar latitude | +66.126′ | −23.750′ | −89.876′ |

Longitude differences are circularly wrapped into −180°…+180°. At Kali 0 the source **mean** Sun and Moon are both 0°; the source **true** values in the table differ because the two source manda corrections differ. Swiss values at this ancient epoch are reconstruction, not proof that a conjunction did or did not physically occur at the historical time.

## At Swiss modeled eclipse oppositions

| Quantity | 2018 Swiss | 2018 SS | 2022 Swiss | 2022 SS |
|---|---:|---:|---:|---:|
| Sun true longitude | 100.635133° | 100.121285° | 31.134469° | 30.973629° |
| Moon true longitude | 280.635133° | 280.917353° | 211.134469° | 210.716733° |
| Lunar mean node | 101.777249° | 105.709764° | 28.206929° | 32.149411° |
| Moon−node | +178.857884° | +175.207588° | −177.072460° | +178.567322° |
| Lunar latitude | +6.339′ | +22.560′ | −15.407′ | +6.751′ |

The dates are **27 July 2018 20:20:21 UTC** and **16 May 2022 04:14:09 UTC**, respectively. They are Swiss *opposition roots*, not observed eclipse maxima. At those times SS minus Swiss Moon−Sun is **+0.796068°** and **−0.256896°**; SS minus Swiss Moon−node is **−3.650295°** and **−4.360218°**. The [ESA image](https://www.esa.int/About_Us/ESAC/Lunar_eclipse_27_July_2018) and 2022 Landsat image establish eclipse-state evidence at their reported times, not directly measured positions or opposition instants.

## Endpoint changes and century checkpoints

From nominal Kali 0 to the 2018 Swiss opposition, the wrapped SS-minus-Swiss residual changes by:

- **+17.659577°** for the mean lunar node.
- **+7.169359°** for Moon−Sun.
- **−21.964431°** for Moon−node.

For 2022, the corresponding changes are **+17.669544°**, **+6.116395°**, and **−22.674354°**. These are differences of wrapped endpoint residuals, **not revolution counts or continuous integrated drift**. Their algebraic closure is checked in the JSON. Absolute longitude/node comparisons are conditional on a common physical frame; relative Moon−Sun and Moon−node comparisons remove only a common longitude-zero rotation.

![Swiss backward samples versus SS forward states](SS_SWISS_LAHIRI_BACKWARD.png)

The dataset contains **51 Gregorian astronomical-year century checkpoints** from −3000 through 2000, plus Kali 0 and the two modern opposition instants: **54 samples**. Points are intentionally not connected because 100-year sampling aliases lunar cycles and cannot determine what happens between them. The apparent progression of node−Sun residual in this particular sampling is descriptive, not an independent observational certification or proof of one defective rate. No constants, initial states or historical epochs are fitted.

The Swiss file gap identified in the earlier interval audit has been filled **for this run** using the matching official [Swiss Ephemeris repository](https://github.com/aloistr/swisseph/tree/7311318f62f59e7b91d2021415d80cbcd86579e0/ephe). Each file was checked against its Git blob hash. The [JSON](SS_SWISS_LAHIRI_BACKWARD.json) records SHA-256 hashes, installed Swiss library version, all sample states and endpoint identities; the [CSV](SS_SWISS_LAHIRI_BACKWARD.csv) gives the complete tabular values. The ephemeris binary files themselves are not committed to this repository.

## Reproduce

Swiss planetary and lunar files covering 3102 BCE through 2022 are required; the script rejects a non-Swiss-file backend for Sun and Moon. Install the files from the pinned source above and set `SS_SWISS_EPHE_PATH`. Use a fresh log path:

```sh
PYTHONPATH=optimized SS_SWISS_EPHE_PATH=/path/to/ephe python benchmarks/ss-swiss-lahiri-backward-independent.py --log /tmp/swiss-backward-fresh.jsonl --csv /tmp/swiss-backward.csv --chart /tmp/swiss-backward.png --output /tmp/swiss-backward.json
PYTHONPATH=optimized python -m unittest discover -s tests -p 'test_ss_swiss_lahiri_backward_independent.py'
```

The source constants and original baseline remain unchanged. This finite comparison locates model differences; it does not claim that the 2018 or 2022 eclipse discrepancy is resolved.
