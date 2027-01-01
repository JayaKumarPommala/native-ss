# 1909 instrument observations and lunar-anomaly patterns

Status: **independent observation candidate retrieved; initialization and
eclipse validation remain blocked**. This report is an assessment, not a new
SS–Swiss ephemeris run. No SS constants, epoch, baseline or model have changed.

## Primary observational candidate

[Results of Observations of the Sun, Moon, and Planets, page A37](https://articles.adsabs.harvard.edu/pdf/1920PUSNO...9A...1.#page=37)
lists 1909 lunar apparent center right ascension and declination from
observatory observations. The [1909 USNO report](https://www.govinfo.gov/content/pkg/GOVPUB-N14-46d86dffbaaa4afd1e03287e907040ff/html/GOVPUB-N14-46d86dffbaaa4afd1e03287e907040ff.htm)
documents a nine-inch transit-circle observing program for Sun and Moon.
Instrument identity and the reduction of the individual printed rows need
confirmation from the original volume's explanatory sections; the report is
context, not proof that any particular row had a specific error correction.

| Printed date | Observer | Apparent center RA | Apparent center declination |
|---|---|---|---|
| 1909 May 28.3 | P. | 12h 03m 03.27s | +05° 17′ 31.3″ |
| 1909 May 29.3 | L. | 12h 47m 22.26s | +00° 08′ 14.4″ |
| 1909 May 30.4 | P. | 13h 32m 06.83s | −05° 04′ 24.7″ |

This provisional transcription comes from the searchable extraction; direct
image collation was not available. See
[structured records](SS_USNO_1909_LUNAR_TRANSCRIPTION_PROVISIONAL.json).
The table itself says no personal-equation or equinox correction was applied.
The exact meaning, epoch and precision of the printed decimal day, the
geocentric/topocentric reduction, and observational errors require the
volume's explanatory text or original logs. The equatorial declination crosses
zero between the two latter records; this is **not** an ecliptic latitude
crossing and does not establish a lunar node branch.

The printed rows do not provide a simultaneous observed Sun–Moon longitude
difference. Signed source-plane lunar latitude, time mapping, uncertainty and
ascending/descending branch cannot be established from these excerpts alone.
The initializer consequently has not been fed invented or Swiss-derived
missing data. A usable reduction would need authenticated time and reference
conventions, observation corrections, ecliptic transformation and a
contemporaneous independent solar observation or a clearly identified
model-derived solar input. Its limitations and uncertainties must be carried
into the initialization and holdout evaluation.

SS XIII.19–24 names time-determining instruments; [Burgess's notes](https://vishvasa.github.io/jyotiSham/observation/history/hindu/sUrya-siddhAntaH/sarva-prastutiH/13/)
describe use of the staff and wheel for solar time/altitude, drawing on the
Siddhānta Śiromaṇi. The present 1909 record is a telescope transit series,
not a documented SS instrument or a direct measurement of these particular
historical time-instrument readings.

## Pattern in previously computed model differences

The eight equal lunar-anomaly bins below recompute means from all 334 records
in [SS_LAHIRI_PHASE_ANOMALY_HOLDOUT.csv](SS_LAHIRI_PHASE_ANOMALY_HOLDOUT.csv)
using
`python benchmarks/ss_phase_anomaly_bins.py research/ss-accuracy/SS_LAHIRI_PHASE_ANOMALY_HOLDOUT.csv`.
Each cell is count; mean SS-minus-Swiss opposition time in minutes:

| Source Moon − mandocca | 2000–2012 | 2013–2026 |
|---|---:|---:|
| 0°–45° | 22; −72.62 | 22; −71.79 |
| 45°–90° | 15; −27.15 | 22; −27.42 |
| 90°–135° | 20; +13.22 | 23; +8.42 |
| 135°–180° | 21; +37.87 | 25; +35.33 |
| 180°–225° | 23; +29.26 | 22; +28.98 |
| 225°–270° | 24; −10.97 | 22; −3.40 |
| 270°–315° | 17; −64.47 | 21; −60.56 |
| 315°–360° | 19; −91.23 | 16; −86.36 |

The sign reversal and similar bin means across the two periods are a clue
for investigating the lunar anomaly and manda path. They do **not** prove a
specific wrong parameter, exclude reference-frame and clock conventions, or
represent independent observations. The temporal groups share the same
models and are descriptive; binning is not a correction or an accuracy claim.
The base CSV is evaluated at Swiss modeled oppositions, with its clock and
frame assumptions described in the original audit.

## What remains

* Retrieve the volume's original instrument/reduction notes and full-resolution
  pages; collate readings and identify the true observing time.
* Find dated solar and lunar observational data that can be reduced to a
  common frame without using Swiss as an initializer. Resolve lunar node branch
  with repeated positions and propagate all relevant measurement uncertainties.
* Run the existing observation-initialized SS workflow on an anchor before
  held-out eclipses; compare independent eclipse states and Swiss **only as a
  reference**. Trace phase, node/latitude and shadow contacts separately.
* Fix only demonstrable implementation errors; preserve baseline and constants.

Verification performed here: the bin script ran on the checked-in CSV,
returned 334 rows in eight populated bins, and selected split means were
checked. No initialization, new Swiss run, observed eclipse validation, or
eclipse discrepancy resolution is claimed.
