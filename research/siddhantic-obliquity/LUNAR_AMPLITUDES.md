# Can eclipse geometry determine lunar amplitudes?

**Result.** IV.1–5 and VI support an inverse calculation given observations. Neither amplitude has a unique numerical value from these passages and the examined commentary alone. The engine returns null for both independent estimates. No period, amplitude or correction from another chapter, tradition or Swiss enters the source calculation.

## Source boundary

- [SS IV.1–5 with Raṅganātha and Burgess](https://vishvasa.github.io/jyotiSham/observation/history/hindu/sUrya-siddhAntaH/sarva-prastutiH/04/). IV.1 gives the solar and lunar diameters. The note on IV.1 supplies the Earth diameter, orbital circumferences and mean periods used below. IV.2–3 scales a disk by its motion ratio. IV.4–5 constructs the shadow. Burgess on IV.2–3 cautions that the speed and inverse distance ratios differ. His note on IV.5 discusses the mean diameter approximation. We retain both rules unchanged.
- [SS VI.2–8, 14–22 with commentary](https://vishvasa.github.io/jyotiSham/observation/history/hindu/sUrya-siddhAntaH/sarva-prastutiH/06/). The aggregate circle, reversed lunar latitude, three-point arc and internal contacts give a drawing in one scale. VI.17 uses linear obscuration. A circular path through three centers defines the local drawing only.
- [Sanskrit witness](https://gretil.sub.uni-goettingen.de/gretil/corpustei/transformations/html/sa_sUryasiddhAnta.htm). [Burgess on VI, printed pp. 178–186](https://classicalastrologer.com/wp-content/uploads/2018/04/surya_siddhanta_english.pdf#page=231) illustrates the calculated eclipse of 6 February 1860. [Appendix, pp. 346–347](https://classicalastrologer.com/wp-content/uploads/2018/04/surya_siddhanta_english.pdf#page=399) provides the disk arithmetic. [Page 349](https://classicalastrologer.com/wp-content/uploads/2018/04/surya_siddhanta_english.pdf#page=402) supplies the illustrative ordinates. These are calculated inputs for a check, with no historical measurement claim.
- [Swiss Ephemeris programming manual](https://www.astro.com/swisseph/swephprg.htm) documents calc_ut, pheno_ut and lun_eclipse_when for the separate comparison.

## Eliminate the apparent diameters

Use arcminutes for diameter and one common day unit for motion ratios. Write m and s for lunar and solar true motion divided by their respective mean motion. With 15 yojanas per arcminute on the lunar scale, the source rules give

    M₀ = 480 / 15 = 32
    S₀ = 6500 × 324000 / (4331500 × 15)
    M = M₀ m                         S = S₀ s
    U = [1600 m − (6500 s − 1600) × 480 / 6500] / 15
      = (1600 / 480) M − 32 (s − 1600 / 6500)

M, S and U denote Moon, Sun and umbra. The third row is determined by the first two. The three disks carry only two independent motion ratios. A measured U offers a check through its difference from the last line. Computing U from m and then inverting U simply returns the supplied motion.

For a fixed, larger umbra during totality, VI gives outer center separation R = (U + M)/2 and internal separation r = (U − M)/2. Thus M = R − r and U = R + r. A partial event lacks r and requires an independent disk size. Contact timestamps alone do not measure these separations.

**Conditional evection.** Suppose a longitude component is A sin(2πt/P + φ). Differentiation gives speed semiamplitude 2πA/P. With n = 360 / 27.32167416 degrees per day from the IV.1 note, IV.2 would therefore imply

    A = n P × δM / (2π × 32)

Here δM is the semiamplitude in arcminutes of that isolated component of the measured diameter. First subtract synchronized contact separations, then measure the component. Unsigned spectral amplitudes cannot in general be subtracted. The whole disk excursion includes other terms.

This inversion is our deduction. For any sufficiently small A one can substitute m(t) = 1 + 2πA cos(2πt/P + φ)/(nP) in all three disk equations. They close exactly, including at A = 0. The rules supply no independent series selecting A, P or phase.

## Inclination from a pair of directions

Use signed shadow offsets in arcminutes after undoing the diagram rotation. Positive x points east and positive y north. VI.8 gives lunar latitude β = −y/60 degrees. At opposite-side contacts the horizontal span is the sum of the two square roots √(R² − y²). Near grazing, its sensitivity to R grows as R/√(R² − y²). Use measured signed offsets x₁ − x₄ when available.

Write h = (x₁ − x₄)/60, v = nm and w = (360 / 365.25875648)s. Assuming constant rates during the event, restore the shadow advance to get the Moon's absolute longitude step θ.

    With disk ratios only       θ = h v / (v − w)
    With measured duration Δt   θ = h + w Δt

On a locally fixed plane, tan β = tan i sin(λ − Ω). Expanding the second direction and eliminating the unknown node gives our geometric inverse, with angles in consistent units.

    u = tan β₁
    z = (tan β₄ − u cos θ) / sin θ
    i = arctan √(u² + z²)

Parallel or antipodal longitudes are singular. One latitude permits infinitely many pairs of tilt and node. Even perfect knowledge of the local plane at one event permits different time laws passing through that tilt. Changing latitude alone is compatible with a constant inclination. The sampled half-range equals a sinusoidal amplitude only with both extrema represented and other variations removed.

**1860 arithmetic check.** The printed true and mean motions per sidereal day are 854′36″ and 788′25″ for the Moon, 60′48″ and 58′58″ for the Sun. The ratios reproduce M = 34′41″, S = 33′25″ and U = 90′30″ to the nearest second. The example JSON uses the corresponding R and r. With south latitudes 11′14″ and 21′31″, the reconstructed local tilt is 4.54623°. This is a consistency calculation using rounded diagram inputs. It supplies no independent inclination variation.

## Swiss comparison

Swiss Ephemeris 2.10.03, Moshier backend. UT dates use the proleptic Gregorian calendar. True geocentric ecliptic positions and speeds of date exclude nutation. Disk sizes use the apparent angular diameter returned by pheno_ut. Swiss provides synthetic observations and checks, with shared underlying data. No observational certification follows.

For 7,305 daily samples at 00 UT in 2011–2030 we took Hann-weighted mean Swiss longitude rates. The diagnostic evection frequency is lunar rate minus twice solar rate plus mean-apogee rate. The inclination frequency is twice solar minus twice mean-node rate. Both frequencies are external comparison coordinates. No peak search or parameter tuning was used. For each window we normalized the magnitude of the complex Fourier sum by twice the reciprocal weight sum, removing the weighted mean and, for unwrapped longitude, uniform drift.

| Semiamplitude in degrees | 2011–2020 | 2021–2030 | Combined |
| --- | ---: | ---: | ---: |
| IV.2 inverse using Swiss disk sizes | 0.649394 | 0.649591 | 0.649490 |
| Swiss longitude at the evection frequency | 1.273721 | 1.274123 | 1.274009 |
| Two daily directions two hours apart, inclination | 0.135131 | 0.135008 | 0.135068 |
| Swiss position × velocity pole, inclination | 0.135129 | 0.135006 | 0.135067 |

At 31.811997 days the disk signal is 0.311542′. Its phase differs from the longitude derivative by −0.0058°, yet the inferred magnitude is 49.02% low. The direct Swiss speed equivalent is 1.274004°. This isolates a limitation of the disk-to-motion proportionality in this test. No multiplier was introduced. The 173.310302-day inclination measurement uses daily directions outside eclipses too.

### Eclipse selection and error

We used 819 Swiss umbral maxima in 1500–2030, comprising 367 total and 452 partial events. U1 and U4 denote first and last umbral contact. U2 and U3 bound totality. At Swiss event times we formed synthetic VI offsets in the local ecliptic plane using the difference between the anti-solar direction and lunar longitude, and reversed lunar latitude. We averaged the pair of outer separations and, where present, the inner pair. Partial events use a Swiss disk measurement. Planar geometry, changing radii and differences between apparent event definitions and true directions contribute to residuals.

| Local tilt method | Events | Mean absolute error | Maximum error |
| --- | ---: | ---: | ---: |
| Fixed radius, opposite sides, IV speed ratios | 814 | 78.45″ | 2243.82″ |
| Signed offsets, IV speed ratios | 819 | 64.71″ | 135.71″ |
| Signed offsets, elapsed time and IV solar speed | 819 | 19.08″ | 48.09″ |
| Control with absolute Swiss lunar directions | 819 | 0.0020″ | 0.0121″ |

Reference tilt comes from the cross product of position and velocity at the U1–U4 midpoint. The control checks geometry on the same ephemeris. The fixed-radius construction failed for one ordinate beyond the mean radius and four same-side crossings. All remain in eclipses.csv. For the same 814 usable events the timed error averages 19.13″. On 25 April 2013 the grazing geometry yielded 5.90560°, the timed estimate 5.28450° and the pole 5.28231°.

The total-contact disk estimate differs from the Swiss disk by 0.01593′ on average. Mean absolute umbra closure error across all events is 3.81781′. The 29 events in 2011–2030 sample a pole half-range of 0.01164° versus 0.15959° daily. Eclipses cluster near nodal alignment and capture only 7.29% of this range. The daily half-range includes several frequencies. Neither range measures the isolated inclination harmonic by itself.

## Reproduction

From the repository root, set PYTHONPATH=optimized. Run these commands in order.

    python -m ss_accuracy.lunar_amplitudes examples/ss_lunar_amplitudes.json
    python -m unittest discover -s tests -p 'test_ss_lunar_amplitudes.py'
    python benchmarks/ss-lunar-amplitudes/compare.py

Only the last command requires pyswisseph 2.10.3.2. Daily data are saved to 12 significant digits. All speeds are degrees per day, x and y are arcminutes and times are Julian days UT. The optional isolated_disk_signal object takes period_days and disk_semiaxis_arcmin. For partial events replace inner_arcmin with the observed moon_arcmin. For a measured plane supply both y values as in the example. Add ingress_x_arcmin and egress_x_arcmin for signed offsets and elapsed_days for a timed reconstruction. The native solver mode is ss_lunar_amplitudes.
