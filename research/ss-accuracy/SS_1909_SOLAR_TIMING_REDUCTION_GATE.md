# 1909 transit observation: timing, solar record and initialization gate

Status: **timing evidence and solar observation retrieved; independent
initialization remains blocked**. No eclipse prediction or Swiss comparison
was run. The source SS engine, its Kali baseline and constants are unchanged.

## Source and instrument

The [USNO publication register](https://www.cnmoc.usff.navy.mil/Our-Commands/United-States-Naval-Observatory/The-James-M-Gilliss-Library/Publications-of-the-US-Naval-Observatory/Publications-of-the-US-Naval-Observatory-1900-1992/)
identifies Volume IX Part I (1920) as results from the nine-inch transit circle
1903–1911 and Part III (1918) as the observations for 1908–1911. This confirms
that the Part I A17 and A37 Sun and Moon results under review are from the
nine-inch transit-circle series, rather than treating the contemporary
annual report as the only basis for identifying the instrument.

## Explicit time and reduction evidence

[Volume IX Part II introduction](https://ui.adsabs.harvard.edu/link_gateway/1920PUSNO...9B...5./ADS_PDF#page=1)
explains the **1903–1908 raw observation tables**:

* its astronomical date starts at the Sun's transit, not civil midnight;
* transit readings and clock corrections form part of the reductions;
* the adopted clock correction is adjusted for observer personal equations;
* declinations use nadir observations and refraction tables; the text states
  which other instrumental corrections were not applied.

Part II ends in September 1908, while the rows below are **1909 Part I
results**. This is valuable evidence about the observatory's process, but it
does not by itself prove the exact meaning or rounding of the decimal dates
in Part I or the 1909 time-reduction details. In particular, do not convert
the Part I dates into UT by simply declaring that they start at noon.
Part I itself directs the reader to its own explanatory material for the
results. [Part III catalog record](https://www.ndl.gov.in/ch_document/hathitrust/hathitrust/001688451)
identifies the relevant 1908–1911 raw volume. Its readable original rows and
clock corrections for the selected events have not yet been obtained.

The [1911 superintendent's report](https://www.govinfo.gov/content/pkg/GOVPUB-N14-7712b4bbf6961e714cbb2116b55fa8b9/html/GOVPUB-N14-7712b4bbf6961e714cbb2116b55fa8b9.htm)
independently describes the reductions of the 1903–1911 observations through
apparent coordinates and notes a limitation on the post-April-1909
right-ascension reductions *at the date of that report*. This does not
establish the final 1920 reduction for a particular row.

## Independent solar and lunar records

Search extraction from the Part I tables gives:

| Source | Printed date | Observer | Apparent RA | Apparent declination |
|---|---|---|---|---|
| [Sun, A17](https://articles.adsabs.harvard.edu/pdf/1920PUSNO...9A...1.#page=17) | 1909 May 28.0 | P. | 04h 19m 23.70s | +21° 26′ 20.2″ |
| [Moon, A37](https://articles.adsabs.harvard.edu/pdf/1920PUSNO...9A...1.#page=37) | 1909 May 28.3 | P. | 12h 03m 03.27s | +05° 17′ 31.3″ |

The year, object sections, printed values and stated unapplied personal
equation/equinox correction were checked in the searchable source. Images
could not be visually collated in this environment. Neither row is a Swiss
ephemeris input. They have distinct dates/times and equatorial coordinates;
right ascension is not ecliptic longitude.

A check of arithmetic yields RA values 64.84875000° and 180.76362500° and a
raw difference of 115.91487500°. **This is not the simultaneous ecliptic
elongation** required by the SS initializer. If, and only if, both decimal
dates use the same fractional-day convention, 0.3 day corresponds to 7.2
hours; rounding and the actual temporal origins are still undetermined. Thus
the rows must not be combined as simultaneous observations.

## Initialization gate

The existing initializer needs a single source-plane timestamp, simultaneous
Sun–Moon longitude difference, signed geocentric ecliptic lunar latitude, and
latitude branch. The available Part I excerpts do not yet establish these.
Source-coordinate center, parallax/refraction/equinox corrections, solar and
lunar motion between measurements, SS plane mapping, direction of latitude
change and observational uncertainty must be independently resolved.

A real modern independent Sun observation has therefore been identified,
but no credible complete input was produced. Feeding extrapolated SS values
or Swiss positions into the gaps and calling the result independent
observational initialization would be misleading. Observation-initialized
and Swiss-held-out eclipse validation remains unperformed.

## Next concrete source

Retrieve the referenced Part I explanations and Part III 1908–1911 raw rows,
including the 28 May solar transit and the nearby lunar transits with clock
corrections. Identify their time zero, actual chronograph readings, lunar
refraction and parallax reduction, and uncertainty; visually collate the
printed observations. Only then reduce a common-time Sun–Moon state and test
pāta branch across more than one measurement.

Verification completed: direct arithmetic checks of the printed RA unit
conversion and the conditional 0.3 day conversion. No SS numerical
engine test, fitted correction, independent initialization or eclipse
validation is claimed.
