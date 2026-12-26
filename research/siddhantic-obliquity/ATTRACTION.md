# Earth’s attraction, planetary corrections and obliquity

The most direct observational link is the plumb line. A weight sets the local vertical. An instrument aligned to that vertical measures the Sun's meridian angle. Repeating the measurement at opposite solstices gives the obliquity at the campaign epoch. The strength of the pull cancels from this construction.

## Textual evidence

- [SS XII.32 and 53 with Raṅganātha](https://vishvasa.github.io/jyotiSham/observation/history/hindu/sUrya-siddhAntaH/sarva-prastutiH/12/) distinguish the globe's unsupported position (dhāraṇātmikā śakti) and local up/down. XII.75–84 gives the circle and motion construction.
- [Āryabhaṭa, Golapāda 6 and 9](https://www.asindia.org/assets/files/astronomy_of_aryabhata.pdf) supplies spherical geometry and the analogy of motion relative to a boat. Neither fixes attraction strength.
- [Varāhamihira, Pañcasiddhāntikā XIII.1–4](https://www.wilbourhall.org/pdfs/pancha_dli.pdf) compares suspension to iron between magnets and describes falling on opposite sides of the globe. The analogy supplies no magnetic parameter.
- [Brahmagupta, Brāhmasphuṭasiddhānta XXI.2–5 and 55–56, OCR transcription](https://ganita.souravkulkarni.com/brahmasphutasiddhanta/content/chapter_21.html) provides context on the globe, poles, equator, ecliptic and inclined circles. The attribution of attraction and retention is separately transmitted in [al-Bīrūnī, India I, chapter XXVI, Sachau translation](https://www.columbia.edu/cu/lweb/digital/collections/cul/texts/ldpd_5949073_001/pages/ldpd_5949073_001_00000328.html). I have no matching authenticated Sanskrit verse for that quotation.
- [Bhāskara II, Siddhāntaśiromaṇi, Bhuvanakośa 6](https://indike.org/pramana/in.astro.siddhanta.early.siddhantasiromani*caturvedi1981.26.6) describes heavy objects drawn toward Earth by its ākṛṣṭiśakti.
- [Śaṅkara Vāriyar, Yukti-dīpikā, excerpt in Ramasubramanian and Sriram, Tantrasaṅgraha, pp. 39–40](https://www.ms.uky.edu/~sohum/ma330/files/chennai_talks/Tantrasangraha%20%20-%20Ramasubramanian_Sriram%20%282011%29.pdf#page=87) locates the downward binding of objects at Earth's centre and argues from equal radii and weight distributed around the sphere. This is commentary evidence. The following radial calculation is our reconstruction.
- [SS II.1–11, 28, 34–58 and commentaries](https://vishvasa.github.io/jyotiSham/observation/history/hindu/sUrya-siddhAntaH/sarva-prastutiH/02/) describes east–west corrections toward ucca and north–south displacement by pāta. Parameśvara on II.10 connects changes in apparent size to karṇa and the corrective circles. Kamalākara on II.7 describes intersecting circles. Reading apparent size as measured mass would add an unsupported assumption.
- [SS III.1–20](https://vishvasa.github.io/jyotiSham/observation/history/hindu/sUrya-siddhAntaH/sarva-prastutiH/03/) supplies the level surface, gnomon, ayana and signed meridian angles. [SaKHYa, SCIAMVS 15, pp. 3–4 and 43–44](https://sciamvs.org/files/SCIAMVS_15_003-055_SaKHYa.pdf) discusses Brahmagupta's plumb-line instrument and the transmission of 23°30′17″. Bhūdhara's use of this value gives no fresh dated pair. The [comparative evidence ledger](EVIDENCE.json) tracks the Delhi report and Samarkand transmission separately.

## What the directions determine

At a noncentral point r, the direction ratios are −r divided by its largest absolute component. This scale choice keeps the largest component at one. Any positive multiplier preserves the direction. Two different strengths at every radius therefore satisfy the same directional statements. The moment about the centre of a pull along that line is identically zero because the line passes through the centre. This calculation concerns an object drawn toward Earth. It says nothing about the size of unequal solar or lunar pulls on different parts of Earth.

To compute a change of tilt from such external pulls one would need their strength and direction across Earth, the distribution and response of the rotating body, and the motion of the reference plane. The reviewed passages give no quantitative chain connecting those quantities. Unknown external moments and the physical time law are returned as null. Zero denotes only the central moment in the ideal reconstruction.

## Which speed is given

In the native circle model let C denote circumference, N revolutions per mahāyuga, D civil days per mahāyuga and V common travel in yojanas per day. Then C N = 324000 N_Moon and V = C N / D. The angular rate 21600 V / C equals 21600 N / D exactly. There is no independent force measurement in that equality. Mercury and Venus have separate śīghrocca and mean circles. The JSON labels the rotor explicitly. The variable karṇa is a jyā length, separate from C in yojanas.

For the five planets SS II.50–51 gives v = m + (u − m)(H − R*)/H. Here m is the manda-corrected rate, u the śīghrocca rate and H the final śīghra hypotenuse. The literal reading uses R* = 3438. Raṅganātha takes the kojyā of the final śīghra correction. Both choices are replayed in the [annual check](../../benchmarks/ss-attraction/check.py). The [differences](../../benchmarks/ss-attraction/disagreements.csv) include the signed longitude change from half a day before to half a day after each disputed sample. This checks consistency within the engine. It cannot select a historically correct reading or certify observed motion. January 1 sampling omits events between samples. Witnesses can share the same year and body.

## Reproduce

```sh
PYTHONPATH=optimized python -m ss_accuracy.attraction examples/ss_attraction.json
PYTHONPATH=optimized python -m unittest discover -s tests -p 'test_ss_attraction.py'
PYTHONPATH=optimized python benchmarks/ss-attraction/check.py
```

The [example](../../examples/ss_attraction.json) also works through solver_v4. Give the Earth-centred position in any consistent Cartesian units. Dates are exact civil days from the Kali origin. Use integers or quoted decimals/fractions. Choose the sine witness, first ayana sign and motion-radius branch explicitly. Omit observation arrays and evidence metadata to inspect just the seven bodies. The calculation preserves the existing 60-digit śīghra square root and serializes displayed angles as decimals.

## Vertical and observed tilt

Each epoch can have a group of [native inverse observations](../ss-accuracy/OBLIQUITY_INVERSE_V1.md) using days relative to its reference day. Its ayana phase is fixed by that day. An independent longitude, declination, shadow or day length supplies the observation constraint. For a graha, supply independently reduced vikṣepa using the II.58 additive convention. The model's predicted declination never enters as a measured input.

Alternatively replace an epoch with the following synthetic instrument example. The reference day must be the midpoint. Both readings must use the same site, meridian, signed convention and solar centre. Confirming turning points is a caller assertion. The sample dates are illustrative.

```json
{
  "id": "quadrant", "kali_day": 100,
  "plumb_pair": {
    "site": "synthetic", "meridian_solar_centre": true, "turning_points_confirmed": true,
    "north": {"kali_day": 10, "signed_z_deg": -4, "error_deg": "1/60"},
    "south": {"kali_day": 190, "signed_z_deg": 44, "error_deg": "1/60"}
  }
}
```

Use z = latitude − solar declination, positive for a northward shadow. With a common angular zero error b, z_N = φ − ε + b and z_S = φ + ε + b. Hence ε = (z_S − z_N)/2 and φ + b = (z_S + z_N)/2. This example gives 23°59′ to 24°01′. Changing both readings by the same amount preserves that interval. A change of instrument bias between visits enters at half its difference. Timing, limb, atmospheric and calibration errors must be included in the supplied bounds.

## Multi-epoch test

For independently reduced tilt intervals [L_i,H_i] in arcseconds, test ε = a + b x over the observed span. The four choices for x are elapsed SS centuries, the signed jyā of the mean solar anomaly, mean lunar anomaly or lunar node longitude, each jyā divided by 3438. The three phase arguments refer to the campaign reference day. They are exploratory single-variable hypotheses. A midpoint phase cannot resolve rapid variations within a campaign.

For each x_j greater than x_i, intersect [(L_j − H_i)/(x_j − x_i), (H_j − L_i)/(x_j − x_i)]. Equal arguments require overlap. These are necessary and sufficient because at each slope every interval for a must overlap every other one. Time predictions for interior epochs use only the first and last measurements. All-epoch feasibility is checked separately. A failed campaign blocks inference. No rate is selected when the argument never varies.

The fixture sets ε = 24° − (day − 80)/(6000 × days per SS year) degrees. Its four artificial campaigns include the Sun and Moon, with varied seasons and a one-arcsecond declination allowance. The injected change is −60″ per SS century. A nearly repeated season can make the solar argument and elapsed time both compatible, as the regression test demonstrates. No observation is authenticated by the test. No result updates the source constant, extrapolates a slope or supplies a bīja.
