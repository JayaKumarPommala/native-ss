# Independent photographed-stage holdouts for 2026

## Evidence and scope

Two independently reported photographs supply qualitative stage evidence. Neither supplies a measured geocentric lunar latitude, a timed umbral contact series, an instrument calibration or an uncertainty budget. They are not sufficient to derive the workflow's precise anchor inputs. The input ledger is `2026_lunar_photographic_observations.json`; images are linked to their original sources and not redistributed here.

1. [Tim Starling's CC0 March photograph](https://commons.wikimedia.org/wiki/File:Lunar_eclipse_2026-03-03_22.53_Sydney_total_stack.jpg) combines 19 frames taken between 22:53 and 22:54 UTC+11, i.e. 11:53–11:54 UTC. The photographer reports that it was about ten minutes before the end of totality. It is stacked and exposure-adjusted; its times and stage are photographer-reported.
2. [Orwell Astronomical Society's August report](https://www.oasi.org.uk/archive/observations/20260828_LE/20260828_LE.php) attributes a photograph around 04:00 UT to Bill Barton. The image shows a bright uneclipsed lunar segment. The society's U1/U4 times are explicitly taken from the 2026 BAA Handbook and must not be represented as measured contacts. No numerical uncertainty is stated for the photo time.

The photographs were not used as the numeric initialization inputs. No latitude or longitude of either photographer is used in the source model. The SS calculation is a geocentric planar umbra test, while the photographic reports are optical observations. A match is qualitative and does not certify precise geometry or a historical SS calibration.

## Holdout test

The same 2026-01-05 Swiss ephemeris reference used in `OBSERVED_INTERSECTIONS_2026.md` initializes the model. It precedes both photographs and is a calculated reference state, not a measurement. At each supplied image time, `lunar_shadow_series` calculates both source longitude offset from opposition and jyā-based lunar latitude, takes their IV-plane center separation and applies the existing SS lunar and umbra sizes. No observer, new astronomical constant or fitted amplitude is supplied.

| Photographic evidence | SS Kali initialization | January reference initialization | Reported image |
| --- | --- | --- | --- |
| Mar 3, 11:53–11:54 UTC | Total umbral overlap; separation 17.94′–18.45′ | No umbral overlap; separation 96.44′–96.95′ | Reported during totality |
| Aug 28, about 04:00 UT | Total umbral overlap; separation 18.67′ at 04:00 | No umbral overlap; separation 93.56′ at 04:00 | Partial image |

For the August photograph only, the benchmark also evaluates 03:55 and 04:05 UTC as an explicitly chosen sensitivity range. It is not a stated measurement uncertainty. The Kali case remains total and the January reference case has no umbral overlap at these two sample times. The first therefore agrees qualitatively with the March image but not the August image. The January initialized case disagrees with both reported stages at the sampled times. A single early reference state does not independently validate the 2026 trajectory.

Per-event Swiss-reference states from March 3 and August 28 can recover the same events' modeled stage, but those inputs come from the event being described. The August reference time is also after the 04:00 photograph. These are calibration or hindsight checks, not prospective independent holdouts.

## Remaining evidence needed

The present sources do not provide independent measured geocentric elongation, latitude, node direction, lunar/umbra sizes and contact timings with uncertainty before each tested candidate. Do not relabel catalogue predictions as observations. Extracting precision from the photographs would additionally require image calibration, shadow-boundary and atmospheric treatment, and a justified time-scale and geocentric reduction. Accordingly the numerical phase offsets and the 2026 global eclipse discrepancies remain uncertified.

Reproduce the qualitative check with `PYTHONPATH=optimized python benchmarks/ss-lunar-photographic-holdout-2026.py`. The January inputs are included for reproducibility and remain explicitly marked `EPHEMERIS_REFERENCE`. The baseline and source constants are unchanged.
