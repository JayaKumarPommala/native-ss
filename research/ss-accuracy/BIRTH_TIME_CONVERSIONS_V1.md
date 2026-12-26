# SS-BIRTH-WORKFLOW-02 — calendar and time-zone coordinates

This is a conversion-only extension to SS_BIRTH_WORKFLOW_V1. The native
SS mathematical instant, rates, source witnesses, phase calculation and baseline
are unchanged. A new standalone request mode uses the same conversion engine.

## Supported coordinate systems

- Native elapsed Kali civil day (Ahargaṇa) and elapsed creation day, with
  exact rational text and numeric native day.
- Model Julian Date (astronomical continuous day count), distinct from the Julian calendar.
- Proleptic Gregorian and proleptic Julian calendar input and output, with
  astronomical year numbering (0 = 1 BCE, −1199 = 1200 BCE). Structured civil
  dates support years −100000 through +100000. Birth search limits remain the
  existing approximately 10,000-year range per request.
- Fixed UTC, Indian IST (+05:30), US EST/EDT/CST/CDT/MST/MDT/PST/PDT
  abbreviations, UT, GMT and explicit fixed offsets e.g. UTC+05:45 or
  UTC−04:56:02 (use ASCII minus in JSON).
- All 598 IANA names/aliases in the pinned tzdata package 2026.6
  (IANA 2026f), with version metadata, offset seconds, abbreviations,
  fold and DST state. Named zones use the public Python ZoneInfo API on the
  packaged TZif bytes; host tzdata is not used. For fixed offsets the DST state
  is null: no DST rules are applied.
- Local mean time, LMT, at the supplied longitude (240 seconds per degree).
- Signed fractional-second dates, output precision 0–6 decimal places,
  Gregorian/Julian leap rules, midnight/date/year/era rollover, fractional and
  sub-minute historical offsets, historical zone shifts, DST gaps and folds.

Native day zero remains the inherited mean-local midnight at reference
longitude 75.78° E on Julian 3102 BCE February 18. The zero-offset model JD is
exactly EPOCH − 1/2 − 75.78/360 (EPOCH = 588466). The conversion module uses
rational arithmetic at the calendar boundary, independent of the solver's
float representation. The model measures exactly 86,400 seconds/day. These
are model UTC-coordinate labels, **not** measured modern or ancient UTC,
UT1, TT or atomic time. Leap seconds and delta-T are not applied; an input
second 60 is rejected. Regional historical Gregorian adoption/cutover is not
inferred; specify the actual calendar explicitly.

## Birth request

The prior location and search-window shapes remain supported. Add output
formats to any existing request, for example:

```json
{
  "output": {
    "calendars": ["GREGORIAN", "JULIAN", "SS_AHARGANA"],
    "timezones": [
      "UTC", "IST", "EST", "PST",
      "Asia/Kolkata",
      "America/New_York",
      "America/Chicago",
      "America/Denver",
      "America/Los_Angeles",
      "LOCAL_MEAN_TIME"
    ],
    "precision": 0
  }
}
```

[Complete runnable birth request](../../examples/birth_workflow_all_timezones.json).
If output is omitted, all three calendars are included, with UTC, the
primary clock and local mean time (duplicates removed). A named location
clock is optional, mutually exclusive with the legacy fixed offset number:

```json
{
  "latitude_deg": 40.7128,
  "longitude_deg": -74.006,
  "timezone": "America/New_York"
}
```

If neither timezone nor utc_offset_minutes is supplied, the primary clock
remains local mean time. A local_time constraint with basis LOCAL_MEAN uses
longitude; basis OUTPUT_CLOCK uses the primary clock, including DST when named.

A calendar-year search may optionally declare the calendar (default Gregorian):
```json
{"start_year":-4999,"end_year":-999,"calendar":"JULIAN"}
```
Years are inclusive and interpreted at the primary clock, excluding the
first instant of the following year. If a year boundary is ambiguous or
nonexistent, supply explicit endpoint instants with disambiguation instead.
Native-day window pairs remain closed. Explicit calendar endpoints are also
supported, with time, timezone and fold independently declared:
```json
{
  "start": {"calendar":"JULIAN","datetime":"-1199-08-01T00:00:00","timezone":"LOCAL_MEAN_TIME"},
  "end": {"calendar":"JULIAN","datetime":"-1199-09-01T00:00:00","timezone":"LOCAL_MEAN_TIME"}
}
```
Explicit endpoint pairs are closed in the engine's native float-day
representation. They can mix calendars or time zones. The conversion is
performed before searching; no astronomical constant depends on the display
clock.

The offset-series screening for an OUTPUT_CLOCK constraint includes every
possible offset across each interval. The smooth 360°/day clock rate is
applied separately to these offsets to conservatively bound minimum and
maximum residuals. Thus clock jumps cannot exclude a repeated hour or
falsely verify nonexistent local times. Native geometric constraints and
the rest of the solver remain unchanged.

## Standalone conversion, no birth search

```json
{
  "mode": "time_conversion",
  "input": {
    "calendar": "JULIAN",
    "datetime": "-3101-02-18T00:00:00",
    "timezone": "LOCAL_MEAN_TIME"
  },
  "location": {"longitude_deg": 75.78},
  "output": {
    "calendars": ["GREGORIAN", "JULIAN", "SS_AHARGANA"],
    "timezones": ["UTC", "IST", "EST", "PST", "LOCAL_MEAN_TIME"],
    "precision": 6
  }
}
```

[Runnable historical request](../../examples/time_conversion_historical.json).
Equivalent civil input uses integer astronomical year, month and day with
time string, e.g. {"year":2026,"month":12,"day":26,"time":"00:15:00","timezone":"UTC"}.
Calendar defaults to Gregorian; omitted time defaults to midnight;
omitted input timezone uses the location primary clock (UTC if no location
clock). ISO-like input accepts an explicit Z or numeric offset, e.g.
2026-12-26T05:45:00+05:30; do not also provide timezone. Other alternatives:
```json
{"native_day":"0"}
```
```json
{"calendar":"SS_AHARGANA","elapsed_kali_civil_days":"0"}
```
```json
{"julian_date":"2451545.0"}
```
Exact decimal or rational strings avoid JSON-number rounding.

A repeated local clock input must specify fold: 0 (earlier instant) or 1
(later instant). For example, New York 2026-11-01 01:30 occurs twice,
at 05:30 UTC and 06:30 UTC. Missing fold rejects the ambiguous input;
nonexistent clocks like New York 2026-03-08 02:30 and the skipped Apia
2011-12-30 civil date reject instead of silently shifting. Named clock and
fixed offsets are deliberately different: EST always means −05:00, whereas
America/New_York observes the packaged local rules. IST always means
Indian standard offset in this API, not Irish or Israeli time.

## Response JSON

- `conversion_metadata`: selected calendars/zones, precision, TZDB
  and package version, calendar/clock convention, and leap-second/delta-T flags.
- `time_conversions`: canonical exact/native float day, model JD (exact and
  numeric), SS Ahargaṇa if selected, and `timezones` mapping each requested
  zone to offset, abbreviation, DST, fold, provenance status, and
  `calendars.GREGORIAN` / `calendars.JULIAN` labels as requested.
  Calendar labels include era, astronomical year, month, day, time,
  ISO-like astronomical representation and offset. Gregorian and Julian
  use the same civil-clock offset. Julian dates and extended astronomical
  years are ISO-like representations, not a claim of ISO 8601 Gregorian dates.
- In a birth result, each candidate contains `time_conversions` for its
  representative and `candidate_window.start_time_conversions` and
  `end_time_conversions`; search window endpoints also carry all requested
  formats. Internal proven/boundary subintervals retain native and primary
  clock labels to limit duplication. Legacy fields remain. Durations and
  ranking always derive from native days, never clock labels.

Precision rounds the displayed model instant before choosing the zone
offset (preventing rounded labels in gaps), then rounds the local clock.
The exact canonical rational value is retained in the output, and the
displayed precision does not imply measured birth-time precision. Fixed LMT
offsets can have fractional seconds; their exact value is separately included.

## Historical validity

IANA TZDB models known clock-offset changes and recurring rules, not an
authoritative record of every place and date. Before a zone's first explicit
transition, the earliest available offset is represented as
EXTRAPOLATED_PRE_TRANSITION. Pre-1970 dated data is TZDB_PRE_1970_LIMITED.
Later explicit transition data is TZDB_TRANSITION_DATA, and the compact
TZif recurring/fixed footer beyond stored transitions is
TZDB_RECURRING_OR_FIXED_RULE. For BCE and far-future years outside the Python
datetime range, the early pre-transition or late recurrence calculation uses
the equivalent Gregorian 400-year cycle and flags the projection. The pinned
database's earliest explicit transition is in 1844. All fixed abbreviations
are fixed-offset conventions, including for BCE, not evidence of ancient
standard-time observance. Site-specific longitude LMT is a defensible
mean-solar representation, not apparent solar time or an authenticated
historical clock reading.

Sources for the civil-time layer (not astronomical authorities):
[Python zoneinfo](https://docs.python.org/3/library/zoneinfo.html),
[IANA TZDB scope and historical limits](https://data.iana.org/time-zones/code/theory.html),
[TZif format RFC 9636](https://www.rfc-editor.org/rfc/rfc9636.html).
Native source references and accuracy gates remain in
[BIRTH_WORKFLOW_V1.md](BIRTH_WORKFLOW_V1.md) and [REFERENCES_15.md](REFERENCES_15.md).

## Validation

- 15 conversion tests; full SS suite: 201 tests (33 recovered + 168 SS),
  plus unchanged baseline parity and 2,000,000 generated seed comparisons.
- TZif offset transition calculation checked against the separate ZoneInfo
  reader at 41,030 transition instants from 1800 to 2040 across all 598
  names, plus 1,140 recurrence instants over years 9999–10002; zero mismatches.
  This is arithmetic/database parity, not independent validation of historical
  legal clock records.
- DST fold birth search returns two confirmed windows on 2026-11-01;
  nonexistent 02:30 spring time returns NO_MATCH_WITHIN_MODEL.
- The 7,026-year synthetic birth still finds one candidate with exactly
  the same representative native day and grahas; adding sixteen clock
  outputs does not change the interval-screen diagnostics.
- Gregorian/Julian BCE, year zero, leap years, fixed fractional offsets,
  date rollover, native epoch, skipped dates, seconds-precision historical
  offsets, non-hour DST, far-future dates and JSON serialization tested.

```sh
python -m pip install -r requirements.txt
python optimized/solver_v4.py --input examples/birth_workflow_all_timezones.json --output /tmp/birth.json
python optimized/solver_v4.py --input examples/time_conversion_historical.json --output /tmp/time.json
PYTHONPATH=optimized python -m unittest discover -s tests -p 'test_ss_birth_time.py' -v
bash run_ss_only_checks.sh /tmp/ss-birth-time-validation
```
