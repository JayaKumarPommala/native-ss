# Eclipse recordings from ISRO and other space agencies

**Agency-linked eclipse recordings exist.** The entries below distinguish observed images from predicted eclipse tables and do not treat an image acquisition timestamp as an independently measured U1–U4 contact. No SS constant, source epoch or baseline is changed.

## Indian observations

- **22 July 2009, total solar eclipse:** India's [Meteorological Department annual report](https://metnet.imd.gov.in/docs/imdnews/ANNUAL_REPORT2009English.pdf#page=87) states that Kalpana-1 and INSAT-3A recorded visible-band images as the Moon's shadow crossed Earth, with sector scans lasting seven minutes. Its Patna team included an ISRO scientist, but rain prevented the planned totality recording; the report says only the later partial phase was recorded on video and in still images. The times in the report's general eclipse description should not automatically be treated as measured site contact times. This is a **solar**, not lunar, eclipse control.
- **22 July 2009, Chandrayaan-1:** [mission director Srinivasa Hegde's account](https://medium.com/teamindus/how-chandrayaan-1-viewed-a-solar-eclipse-from-the-moon-79b36c90dbf4) describes the Terrain Mapping Camera capturing the Moon's shadow on Earth from lunar orbit. This is an ISRO observation described by the mission director in an external publication; the raw time-tagged images and calibration were not retrieved in this check. [Contemporary reporting](https://m.rediff.com/news/slide-show/slide-show-1-chandrayaan-captures-eclipse/20090729.htm) attributes images to ISRO and describes acquisition from 07:45 IST, but that time is not an independently verified ground-contact time.
- **ISRO Chandrayaan-2:** [ISRO states](https://www.isro.gov.in/ISRO_EN/FAQ_Chandrayaan2.html) that orbiter payload data are available through the PRADAN/ISSDC portal. This check did **not** locate an ISRO-published, timestamped lunar-eclipse contact dataset for Chandrayaan-2; availability of general lunar data does not establish that such an eclipse record exists or is absent.

## Observed lunar-eclipse images

| Agency / instrument | Eclipse and recorded evidence | What the published source supplies | Contact-time usefulness |
|---|---|---|---|
| ESA / ground camera, Madrid | 27 July 2018 total lunar eclipse | [Unprocessed photograph](https://www.esa.int/ESA_Multimedia/Images/2018/07/Lunar_eclipse_27_July_2018), 23:03 CEST, 1-second exposure | 21:03 UTC assuming CEST = UTC+2; image state, not a timed U1–U4 measurement. Clock uncertainty unstated. |
| NASA/USGS Landsat 8/9 TIRS | 16 May 2022 total lunar eclipse | [Observed thermal image sequence](https://ntrs.nasa.gov/api/citations/20230010150/downloads/montanaro_TIRS_eclipse_SPIE_12686.pdf); figure 4 labels one full-eclipse image **04:22:38 UTC** | Recorded image at a stated time. The article's phase-contact table is an imaging plan/reference, not a new measured-contact table; no individual clock uncertainty supplied. |
| Firefly Blue Ghost / NASA CLPS | 14 March 2025 total lunar eclipse | [Lunar-surface image](https://www.nasa.gov/blogs/missions/2025/03/14/nasa-science-data-received-blue-ghost-captures-eclipse-from-moon/) shows Sun about to emerge from behind Earth | Observed from the Moon, not Earth. Page does not provide image acquisition time or independent ground U1–U4; lunar-site geometry matters. |
| ESA-linked Concordia Station team | 7 Sep 2025 UT / 8 Sep local total lunar eclipse | [Composite image sequence](https://www.esa.int/ESA_Multimedia/Images/2025/09/Blood_moon_over_Concordia), recorded between 01:00 and 04:00 local time | Confirms observed appearance; individual calibrated image times and timing errors not supplied on page. |
| NASA Glenn Research Center | 14 March 2025 total lunar eclipse | [Photographic time lapse](https://www.nasa.gov/image-article/blood-moon-lunar-eclipse/) | Observed phases; page does not give calibrated contact timings. |

NASA's [2025 eclipse overview](https://eclipse.gsfc.nasa.gov/OH/OH2025.html) explicitly describes its listed timings as **catalog predictions**. Its eclipse animations and simulated LRO-based views are not themselves observed eclipse movies. Scientific thermal measurements, optical images, predicted contact tables and spacecraft images are distinct evidence types.

## Two actual image-time checks

The existing SS Kali-origin jyā model and the existing opt-in ±6-hour shadow window were evaluated without calibration for two image timestamps. Swiss is a model reference. For SS, the nominal numerical clock is treated as UT-like; the physical SS frame and time mapping remain unverified. Both image pages identify the scene as total, but neither supplies an independently measured U1–U4 contact.

| Observation | SS totality at published image time | Swiss modeled totality at image time | Interpretation |
|---|---|---|---|
| ESA, 27 Jul 2018, 21:03 UTC | **No totality found** in the bounded SS window | Yes, modeled 19:30:18–21:13:13 UT | SS disagrees with the reported image state under the clock/frame assumptions. |
| NASA/USGS, 16 May 2022, 04:22:38 UTC | Yes, modeled 03:52:44–05:33:44 nominal UT-like | Yes, modeled 03:29:05–04:54:01 UT | Both include the image time; this single sample does not validate their contact accuracy. |

For 2018, the SS sampled local minimum is 26.537′ against an inner threshold of 22.538′, a +3.999′ margin. For 2022 its totality interval differs from Swiss despite including the image time. The source search is sampled, uses fixed source geometry, and may miss off-grid tangencies or events outside its window. Landsat observes from low Earth orbit; a precise spacecraft contact calculation would require its trajectory, view geometry and timestamp uncertainty. These checks do not authenticate the Kali epoch or identify a unique deficient SS parameter.

## Reproduce

```sh
PYTHONPATH=optimized SS_SWISS_EPHE_PATH=/path/to/ephe python benchmarks/ss-agency-eclipse-observations.py --log /tmp/ss-agency-new.jsonl --output /tmp/ss-agency-new.json
PYTHONPATH=optimized python -m unittest discover -s tests -p 'test_ss_agency_eclipse_observations.py'
```

Use a fresh log path. [Machine-readable comparisons](SS_AGENCY_ECLIPSE_OBSERVATIONS.json) distinguish source-model windows, Swiss predictions and agency-published observation timestamps. No agency observation initializes the source model.
