# Validation against ISRO-linked, ESA and NASA/USGS eclipse recordings

**Result: one tested SS lunar image-state mismatch remains, one image-state check agrees, and the ISRO solar check is inconclusive.** No verified source implementation defect was established. SS constants, source epoch and baseline are unchanged; no observed or Swiss values initialize the engine. The independent recordings and their provenance are listed in [the agency evidence register](SS_AGENCY_ECLIPSE_OBSERVATIONS.md).

## Independent observations and model results

| Recording | Evidence | SS result | Swiss result |
|---|---|---|---|
| **ISRO Chandrayaan-1, 22 Jul 2009 solar** | [Mission director's account](https://medium.com/teamindus/how-chandrayaan-1-viewed-a-solar-eclipse-from-the-moon-79b36c90dbf4) describes the Terrain Mapping Camera recording the Moon's shadow on Earth. [Contemporary reporting](https://m.rediff.com/news/slide-show/slide-show-1-chandrayaan-captures-eclipse/20090729.htm) says imagery was obtained from about 07:45 IST. | At source conjunction, the existing observer-free necessary solar envelope is **not excluded**. This does not calculate a global or spacecraft-specific eclipse, contact, shadow position or observed type. **Inconclusive.** | Swiss's global computed event is total, with maximum at 02:35:19 UT. That is a model reference, not a measured image time. |
| **ESA, 27 Jul 2018 lunar** | ESA [published a total-eclipse photograph](https://www.esa.int/ESA_Multimedia/Images/2018/07/Lunar_eclipse_27_July_2018) at 23:03 CEST, interpreted as 21:03 UTC. The page does not quantify clock uncertainty or record U1–U4. | No inner totality found in the sampled ±6-hour source window; minimum exceeds the inner threshold by approximately **4.00′**. Conditional disagreement with the labeled image state. | Swiss modeled totality 19:30:18–21:13:13 UT includes the image. |
| **NASA/USGS Landsat, 16 May 2022 lunar** | A [NASA research paper](https://ntrs.nasa.gov/api/citations/20230010150/downloads/montanaro_TIRS_eclipse_SPIE_12686.pdf) labels a measured thermal image at 04:22:38 UTC as during full eclipse. Individual sensor timing uncertainty is not supplied; the paper's phase table includes planned/reference times rather than independently measured limb contacts. | Source modeled totality 03:52:44–05:33:44 nominal UT-like includes the image time. | Swiss modeled totality 03:29:05–04:54:01 UT also includes it. |

2018 is a real mismatch under the comparison assumptions, not a verified model bug. The two images are one-state checks; agreeing at one time cannot validate start/end contact accuracy. A Landsat spacecraft view differs from a geocentric view and requires its trajectory for a precise contact comparison. Published agency eclipse catalog times and animations should not be relabeled as independent observed contacts.

## 2018 discrepancy: phase, pāta and source shadow

At the ESA image's nominal time, SS minus Swiss has a **+0.803° Moon–Sun phase residual** and a **+4.446° mean-node–Sun residual**, giving a **−3.644° Moon–mean-node residual** by the circular angular identity. The SS signed latitude is +20.884′ and Swiss latitude is +4.396′ at that time. Swiss mean node is an analytical model quantity, not a measured node. Ecliptic planes, apparent/mean-node definitions and the source-to-UT clock are not independently authenticated as equivalent; the decomposition does not uniquely blame one parameter.

Separately solving each model's true opposition gives source minus Swiss approximately **−103.61 minutes**. Both SS II.47–49 traditional-motion and derivative-based motion yield inner-shadow margins around **+3.99′**, so neither produces totality in the tested window. A third numerical path recomputes source Moon and pāta positions at each latitude sample while retaining the source opposition's fixed disk diameters and relative speed; it also has a +4.00′ margin. The grid is one minute over ±6 hours, with a refined local minimum. It can miss off-grid tangencies or other minima; it is not a mathematical proof of global nonexistence or a physical-plane validation.

For the 2022 image, source minus Swiss opposition is **+28.24 minutes** and source minus Swiss phase at the image is **−0.261°**. Both source-motion paths yield a negative inner margin near −22.8′ and include the published image time in totality. This does not prove their contacts agree: their modeled intervals in the table differ substantially.

## ISRO 2009: necessary bound only

The available report says images from about **07:45 IST**, approximately **02:15 UT**; it does not provide an individual calibrated acquisition time or contact time. The source conjunction is 03:04:20 nominal UT-like, about **49.33 minutes after this approximate reported start**. These are different events and the difference is **not a contact error**. The source's instantaneous envelope clearance at conjunction is −57.42′, hence `NOT_EXCLUDED_AT_CONJUNCTION_BOUND`. This is a necessary check only: many non-eclipsing configurations also satisfy such a bound. It does not certify an Earth-shadow intersection or reproduce the lunar-orbiter photograph. Spacecraft position, trajectory, pointing, individual frames and full timing metadata would be needed to test the observation directly; a geographic solar-contact test also needs an actual site.

## Source and disposition

The investigation retains existing SS II.29–33 and II.34–49 true-position/motion methods, II.56–58 Moon–pāta latitude, and IV eclipse geometry. [Raṅganātha II.57](https://indike.org/pramana/in.astro.siddhanta.early.suryasiddhanta!ranganatha.2.57) discusses the computed lunar node; [IV.15](https://indike.org/pramana/in.astro.siddhanta.early.suryasiddhanta!ranganatha.4.15) describes updating Moon/node positions while iterating the contact calculation. The bounded modern numerical search is a diagnostic implementation of existing geometry, not a newly authenticated textual rule.

No constants were changed and no reference output was fitted. The 2018 discrepancy is **unresolved**, and no verified implementation error has been found by these checks. To make the ISRO solar validation conclusive, obtain the original camera frames, per-frame timing and spacecraft trajectory; to distinguish the lunar causes, obtain calibrated independent contact or astrometric data with errors and a source-grounded plane/time mapping. No claim of complete-engine accuracy or resolved observed discrepancies follows from this small selected dataset.

## Reproduce

```sh
PYTHONPATH=optimized SS_SWISS_EPHE_PATH=/path/to/ephe python benchmarks/ss-agency-validation-trace.py --log /tmp/ss-agency-validation-new.jsonl --output /tmp/ss-agency-validation-new.json
PYTHONPATH=optimized python -m unittest discover -s tests -p 'test_ss_agency_validation_trace.py'
```

Use a fresh log file. The [machine-readable output](SS_AGENCY_VALIDATION_TRACE.json) includes source and Swiss angular components, both motion paths, the corrected-position latitude scan, and the qualified solar-bound result.
