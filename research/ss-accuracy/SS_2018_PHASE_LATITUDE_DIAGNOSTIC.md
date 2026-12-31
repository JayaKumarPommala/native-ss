# 2018 lunar eclipse: phase and latitude investigation

**Result: the unchanged source model predicts no umbral overlap at two reported observation times under its nominal-UT clock assumption, while the observation reports describe a total lunar eclipse.** Source and Swiss phase and latitude both matter in a diagnostic substitution experiment, but the records do not uniquely identify a faulty SS parameter. No constant, epoch, source state or baseline was fitted or changed; this investigation does not resolve the discrepancy.

## Independent observations

- The [ESA Madrid photograph](https://www.esa.int/About_Us/ESAC/Lunar_eclipse_27_July_2018) is labeled 23:03 CEST, or 21:03 UTC assuming CEST = UTC+02:00. ESA identifies the scene as the total lunar eclipse; image timestamp uncertainty and exact umbral contact measurements are not given.
- Cooper and Jacobs' [Astronomical Society of Southern Africa report](https://www.mnassa.org.za/html/Dec2018/2018MNASSA..77..Dec.pdf) describes visual observations and imaging of the eclipse. At **20:22 UT**, the report records a visual estimate and describes the eclipsed Moon. It also presents photometry, images and a spectrum around totality. The authors' table of U1–U4 times is explicitly attributed to Espenak and is not an independent set of measured contacts. Clock and visual-edge uncertainties are not specified.

These are independent observational contexts at reported times, not calibrated measurements of phase, lunar latitude, or U1–U4. Swiss positions and eclipse contacts remain an external model reference.

## Source geometry at the observation times

The unchanged SS R94 source state uses the declared Kali origin, jyā witness and source shadow/diameter rules. For this diagnostic the source solar and lunar positions and lunar latitude are recomputed at each reported numerical time; lunar and umbral diameters are fixed at source opposition. This is the existing planar shadow construction, evaluated under an explicit source-JD-as-UT-like assumption. The SS physical ecliptic plane and time origin have not been independently reconciled to the observational frame.

The fixed source inner threshold for totality is **22.538′** and the outer threshold for any umbral overlap is **51.719′**.

| Reported time | Source center separation | Source outer margin | Source modeled state |
|---|---:|---:|---|
| 20:22 UT, ASSA visual report | 53.484′ | +1.766′ | Outside umbral overlap |
| 21:03 UT, ESA photograph | 70.584′ | +18.866′ | Outside umbral overlap |

A positive outer margin means the source planar center separation exceeds its half-sum of apparent diameters at that numerical instant. The 20:22 margin is comparatively small; neither observational clock uncertainty nor full source-geometry uncertainty is quantified. In the independent bounded source search, source opposition is **18:36:44 nominal UT-like** and its refined minimum separation is **26.537′**, above the 22.538′ totality threshold by **3.999′**. Swiss geocentric opposition occurs about **103.61 minutes later** than source opposition under the same numerical-clock comparison. These are model-to-model results, not measured opposition times.

## Phase versus lunar latitude: controlled diagnostic substitutions

This experiment retains the **source** Moon and umbra diameters and the same nominal source time axis. It computes center separation over a sampled ±6-hour window, with a refined local minimum. For each row, the longitude phase and signed lunar latitude are taken from the indicated model at each numerical time. **Rows containing Swiss inputs are mixed-model counterfactuals, not source predictions, independently measured coordinates, a historical SS formula, an initialization, or adjusted constants.** The attribution depends on the chosen substitution design and the unverified plane/time correspondence.

| Longitude phase | Lunar latitude | Minimum separation | Margin above source totality threshold |
|---|---|---:|---:|
| SS | SS | 26.537′ | +3.999′ |
| Swiss | SS | 22.475′ | −0.063′ |
| SS | Swiss | 11.006′ | −11.532′ |
| Swiss | Swiss | 6.307′ | −16.231′ |

The phase substitution alone crosses the source threshold by only **0.063′** in this particular construction; that tiny margin is not a robust physical resolution or an observed uncertainty bound. The latitude substitution has a larger effect in this experiment. Phase and latitude are coupled because moving the time of minimum changes the source latitude at that time. The result does not establish whether phase, node, rates, time, frame, or missing physical effects are uniquely responsible.

As a control, the same four substitutions were applied to the **16 May 2022** lunar eclipse window, holding the source diameters fixed. All four minima are inside the source totality threshold, so the 2018 sensitivity pattern is not a general correction rule. The [NASA/USGS Landsat image](https://ntrs.nasa.gov/api/citations/20230010150/downloads/montanaro_TIRS_eclipse_SPIE_12686.pdf) at 04:22:38 UTC is described as a full-eclipse image, but is not a measured U2/U3 contact and originates from a spacecraft viewpoint.

## Textual and implementation boundary

SS II.29–33 and II.34–49 underlie the selected source true positions and motion; II.56–58 and [Raṅganātha II.57](https://indike.org/pramana/in.astro.siddhanta.early.suryasiddhanta!ranganatha.2.57) link lunar latitude and calculated pāta; IV eclipse rules and [Raṅganātha IV.15](https://indike.org/pramana/in.astro.siddhanta.early.suryasiddhanta!ranganatha.4.15) describe updating Moon and node in the contact calculation. The numerical mixed-input experiment is a diagnostic of the implementation, not a newly authenticated historical procedure.

No source-backed implementation error was demonstrated and no numerical correction was promoted into the engine. The residual remains unresolved. A reliable next discriminator requires either a reproducible source worked example that reveals a specific failing stage, or independently measured Sun–Moon geometry with clock, frame, lunar latitude and uncertainty—not another fitted constant. The previous [finite acceptance result](SS_FINITE_ECLIPSE_ACCEPTANCE.md) remains in force.

## Reproduce

```sh
PYTHONPATH=optimized SS_SWISS_EPHE_PATH=/path/to/ephe python benchmarks/ss-2018-phase-latitude-diagnostic.py --log /tmp/ss-2018-diagnostic-new.jsonl --output /tmp/ss-2018-diagnostic-new.json
PYTHONPATH=optimized python -m unittest discover -s tests -p 'test_ss_2018_phase_latitude_diagnostic.py'
```

Use a fresh log name. The [JSON results](SS_2018_PHASE_LATITUDE_DIAGNOSTIC.json) retain both observed sample times, source phase/latitude, source diameters, all counterfactual minima and the 2022 control.
