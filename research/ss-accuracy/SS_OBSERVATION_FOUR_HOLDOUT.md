# Observation-initialized lunar holdout workflow

**Later evidence update:** A 2019 image-based geocentric lunar position and 2025 independently reported U1–U4 times have since been located; see [independent eclipse readings](SS_INDEPENDENT_ECLIPSE_READINGS.md). They do not supply a complete uncertainty-qualified Sun–Moon/node initializer. The 2023 anchor in this historical pilot remains a calculated reference.

**Update:** The V1 workflow below retains legacy behavior and does not enforce solar-plane consistency. Use the [guarded V2 workflow](SS_FRAME_GUARD_FOUR_ECLIPSES.md) for new initialization; a passing guard checks a necessary condition only and does not certify the historical frame.

## Result and qualification

An opt-in API workflow now initializes runtime lunar mean phase and pāta from a **caller-declared earlier geocentric relative state**, then propagates the unchanged SS revolution rates and source eclipse rules. It excludes holdout windows that precede or overlap the anchor, accepts no reference classifications as input, logs each phase and shadow decision, and leaves the original Kali-origin baseline unchanged.

**Measured-observation validation is not complete.** The available reproducible pilot uses NASA's *calculated* 28 October 2023 Sun/Moon state, not a measured observation. Its four NASA-selected later eclipse windows are a conditional model-to-model holdout, not independent measured validation and not a blind search of all lunar eclipses. No direct lunar observational inputs with a documented common frame, time and branch were located for this run. Photometric reports are observations but cannot be silently converted into the required longitude, signed latitude and node branch.

## Source and implementation boundary

The workflow reuses the existing `SS_OBSERVED_INTERSECTIONS_V1` inversion, not a fitted set of constants. SS II.57 specifies lunar latitude from the Moon–pāta argument; [Raṅganātha II.57](https://indike.org/pramana/in.astro.siddhanta.early.suryasiddhanta!ranganatha.2.57) discusses the calculated lunar node. SS IV.10–15 gives the lunar shadow/contact calculations and iterative node corrections. The existing source-aware routines implement the selected jyā witness, manda correction and shadow model. Reversing these rules to initialize a software runtime is an **engineering reconstruction**, not a claim that these verses prescribe this exact initialization algorithm. [SS II](https://indike.org/pramana/in.astro.siddhanta.early.suryasiddhanta.2), [SS IV](https://indike.org/pramana/in.astro.siddhanta.early.suryasiddhanta.4), [Raṅganātha IV.15](https://indike.org/pramana/in.astro.siddhanta.early.suryasiddhanta!ranganatha.4.15).

The anchor contains Moon-minus-Sun longitude, signed Moon latitude, ascending/descending branch and time. The R94 source Sun and lunar mandocca are retained; the declared relative phase and source manda inversion give an initialized lunar mean phase. Inverse jyā and the supplied branch give the lunar node. These are **runtime state offsets**, not changes to the SS revolution counts, apsis, disk or latitude constants. They replace the Kali-origin state in this opt-in run and must not be represented as an independent validation of Kali 0.

Provenance, compatible frame, clock and uncertainty descriptions are mandatory declarations; the software cannot authenticate them. The existing lunar-latitude limit is enforced. Latitudes beyond the source maximum return `INCOMPATIBLE_OBSERVATION` rather than being clipped. Contact inversion requires additional independent eclipse geometry and branch information. The calculations do not yet propagate observational uncertainties.

## Reproducible four-event reference pilot

The [NASA 2023 eclipse sheet](https://eclipse.gsfc.nasa.gov/LEplot/LEplot2001/LE2023Oct28P.pdf) prints geocentric Sun/Moon equatorial coordinates at 20:14:03.9 UT. A **reference-only trial plane** is constructed geometrically from its equatorial x-axis and modeled Sun direction, and the Moon is projected into that plane. The resulting tilt, about 23.4383°, describes this reference construction; it is **not** inserted as an SS obliquity or new SS constant. Treating the trial plane as compatible with the traditional SS plane, and the nominal clock as UT-like, are unverified assumptions. The projected relative phase is about +179.90884° and latitude +55.9141′. The 2023 sheet alone does not state a branch, so the pilot retained both. The NASA [Saros 146 catalog](https://eclipse.gsfc.nasa.gov/LEsaros/LEsaros146.html) independently identifies that series as ascending; this later source cross-check is reference-model evidence, not a measured SS-frame branch.

Each NASA target time is used to select a four-day window, while its expected type and exact opposition are excluded from the source prediction. Thus the run tests classifications within preselected windows and does not measure missed events elsewhere. The comparison below is to NASA model predictions, and the 2023 NASA-derived anchor and later NASA outputs are related reference products—not independent observations.

| Event | NASA type | Kali-origin source result | Earlier reference anchor: ascending branch | Earlier reference anchor: descending branch |
|---|---|---|---|---|
| 2024-09-18 | PARTIAL | NO_UMBRAL_OVERLAP | PARTIAL_OR_CONTAINED_OVERLAP | NO_UMBRAL_OVERLAP |
| 2025-03-14 | TOTAL | PARTIAL_OR_CONTAINED | TOTAL_UMBRAL_OVERLAP | NO_UMBRAL_OVERLAP |
| 2025-09-07 | TOTAL | PARTIAL_OR_CONTAINED | TOTAL_UMBRAL_OVERLAP | NO_UMBRAL_OVERLAP |
| 2026-08-28 | PARTIAL | TOTAL | PARTIAL_OR_CONTAINED_OVERLAP | NO_UMBRAL_OVERLAP |

In this pilot, the ascending branch matches the four listed classification categories; the descending branch matches none. NASA Saros 146 supports the ascending branch in its reference frame independently of the later event classifications, but this does not establish a measured branch in the SS frame; the catalog cross-check was identified after the pilot outcomes and was not preregistered. It also does not demonstrate independent observational accuracy. `PARTIAL_OR_CONTAINED_OVERLAP` is treated as a NASA partial only in these cases after checking that the computed umbra is at least as large as the Moon.

Opposition timing is **not resolved**. Under the same UT-like assumption, the ascending and descending cases share conditional SS-minus-NASA offsets of about +35.97, −73.12, −1.07 and −58.89 minutes respectively. Node initialization changes the eclipse latitude but the lunar phase offset is shared by the two branches; no holdout timings are fitted. Source umbral thresholds and contact geometry remain approximate and the source minimum uses a bounded ±3-hour search.

## API and reproduction

The [runnable example](../../examples/ss_reference_lunar_holdouts.json) is explicitly marked `EPHEMERIS_REFERENCE`, not `MEASURED`. Supply a documented measured anchor using the same fields, with independently established branch and compatible frame/time; labels or URLs alone do not establish accuracy. Set unique, non-overlapping holdout windows strictly after the anchor. Do not include reference classifications in the prediction request. Run an eventual comparison separately, after producing the predictions.

```json
{
  "mode": "source_accuracy",
  "profile": "SS_OBSERVATION_HOLDOUT_V1",
  "operation": "predict_lunar_holdouts",
  "arguments": {
    "axis": "R94_NOMINAL_JD",
    "anchor": {
      "jd_nominal_ut": "<fraction or decimal JD>",
      "moon_minus_sun_deg": 0,
      "moon_latitude_arcmin": 0,
      "latitude_direction": "ASCENDING",
      "source": "<documented earlier measurement>",
      "input_kind": "MEASURED"
    },
    "metadata": {
      "frame_convention": "<frame and reduction>",
      "time_convention": "<time scale and mapping>",
      "uncertainty_description": "<measurement uncertainties>"
    },
    "windows": [{"id": "holdout-1", "start": "<JD>", "end": "<JD>"}]
  }
}
```

The numerical zeros above are **format examples**, not an observation. The source input time is a rational/decimal JD; the branch must be supplied independently. API output records the derived offsets, source phase and node, bounded lunar minimum, disk boundaries and classification, with caller provenance marked unverified.

```sh
PYTHONPATH=optimized python benchmarks/ss-observation-four-holdout.py --log /tmp/ss-observation-holdout-new.jsonl
PYTHONPATH=optimized python -m unittest discover -s tests -p 'test_ss_observation_holdout.py'
```

Raw transcribed inputs: [NASA 2023 reference fixture](NASA_2023_REFERENCE_INITIALIZATION.json); output: [four-holdout JSON](SS_OBSERVATION_FOUR_HOLDOUT.json). The 2023 NASA record and NASA eclipse sheets are reference predictions only; no Swiss data is used.
