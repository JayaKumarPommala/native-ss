# Calendar boundary and August 2026 false totality

## Result

The prior calendar audit treated the source model’s **true** tithi at Washington as evidence of the calendar input, without establishing the relation between that local instant and the date used in the I.48–50 ahargaṇa arithmetic. The audit now reports the two separately, at both meridians, with their boundary times. The scan's 14 elapsed days and day count 1,811,981 remain a literal arithmetic conflict; the additional trace supplies a plausible boundary explanation, not proof of Burgess's intention. No general day subtraction has been made.

The unmodified source still predicts August 2026 **totality**; NASA's catalog predicts **partial**. The node-to-opposition interval and the threshold trace make the mismatch more specific but do not establish a source-authenticated change that resolves it. No SS constants, epoch, baseline, or observer locations were changed. NASA is a post-hoc model reference, not an initializer or a measurement.

See also the later [Burgess calendar-anchor and August axis audit](SS_BURGESS_CALENDAR_AUGUST_AXIS_2026.md), which checks his January 1 worked example and date-naming note.

## Burgess's two clocks and two definitions of tithi

The image of the 1935 reprint, appendix pp. 339–340 (PDF pp. 392–393; SHA-256 `f765db0ab38947af21e394d2ceac308712d05d571e01b7827128c13656d2d231`), states 4,960 elapsed Kali years, 10 months, 14 days and day count 1,811,981. The original 1860 printing is not independently collated here. [SS I.48–50](https://indike.org/pramana/in.astro.siddhanta.early.suryasiddhanta.1) describes counting elapsed months/days and subtracting the mean omitted-tithi quotient; it identifies a Laṅkā midnight convention. The appendix then uses its printed Ujjain midnight and applies `.42453` of a sidereal day for Washington. No claim is made that all these axes are interchangeable.

The source mean lunar elongation and manda-corrected (true) elongation are each divided by 12°; the values below are *elapsed fractional tithis in the source model*, not a new calendar rule or observed historic time:

| Source instant | Mean tithis elapsed | True tithis elapsed |
|---|---:|---:|
| Printed Ujjain mean midnight | 13.871262 | 13.527911 |
| Printed Washington mean midnight | 14.301362 | 13.991694 |

The source mean 14-tithi boundary falls 0.126724 nominal civil days after the Ujjain midnight, before Washington's midnight offset of 0.423371 days. The source true boundary falls 0.430934 days after Ujjain midnight, about **10.89 nominal minutes after** Washington midnight. The source true full Moon occurs later still. Thus the 14th true tithi ends before the eclipse but just after the chosen Washington midnight, while the mean tithi boundary is earlier. That makes a mixture of event labels and midnight conventions a **testable explanation** for why a 14 appears alongside an earlier day count; it does not prove that Burgess actually used that reasoning.

Literal I.48–50 arithmetic for 14 elapsed tithis yields 1,811,982; entering 13 yields 1,811,981. The previous report’s numerical match using 13 **true** tithis at Washington midnight does not establish that this was the elapsed date input intended by Burgess. I.48–50 uses mean intercalation and omitted-day counts, but its elapsed-day input need not itself be derived from a mean elongation. It remains available only as a clearly labeled legacy diagnostic. Strict replay remains blocked at the literal mismatch; selecting `PRINTED_DAY` explicitly keeps the historical worked example reproducible without silently changing a constant or input. Conversion of these nominal source labels to actual 1860 UT has not been independently verified.

## August lunar node and shadow

SS II.57 and [Raṅganātha's commentary](https://indike.org/pramana/in.astro.siddhanta.early.suryasiddhanta!ranganatha.2.57) use the Moon's position relative to the lunar node for latitude; [SS IV.6–15](https://indike.org/pramana/in.astro.siddhanta.early.suryasiddhanta.4) gives the opposition and shadow/contact procedure. Raṅganātha IV.15 describes repeated contact calculations with the node moving in the opposite sense. The selected source jyā and original mean counts remain fixed.

At source opposition on August 28 the Moon–pāta argument is **+0.773967°**, source latitude **+3.646966′**, Moon diameter **30.851125′**, and umbra diameter **79.410478′**. The IV.10–12 inner-containment limit is `(79.410478 − 30.851125)/2 = 24.279676′`; source latitude is **20.632710′** inside it. This explains why the unmodified calculation classifies its own opposition as total. The margin is a held-fixed diagnostic, not an invented correction, a physical measurement, or proof of event-wide non-totality.

| Event | Source nominal UT-like label | NASA predicted reference |
|---|---|---|
| Ascending-node crossing | Aug 28 01:55:46 | Aug 27 18:47, minute-rounded cached SKYCAL fixture |
| Ecliptic opposition | Aug 28 03:23:09 | Aug 28 04:18:26, eclipse sheet |
| Node crossing to opposition | 1h 27m 22s | 9h 31m 26s |

The node-crossing fixture is cached and is corroborated by the same NASA calendar author's almanac, not an independent measurement; see [previous node trace](SS_KALI_NODE_PHASE_2026.md). The source's nominal time labels are compared as if UT and the reference planes are not independently certified identical. A uniform clock translation would not change either model's internal node-to-opposition interval; it cannot alone close this interval gap under these assumptions. The gap combines Moon and node motion, phase and reference-plane effects and does not isolate a unique faulty constant or rule.

To check a source reading rather than fit the result, both the existing derivative/recomputed mode and the opt-in **SS II.47–49 plus IV.14–15** traditional daily-motion/fixed-motion contact mode were rerun. Both give a total eclipse at source opposition; August reported contacts differ by at most one second between these two readings. Their phase root is the same, so the comparison cannot settle the physical source of the disagreement.

| 2026 NASA event | NASA predicted type | Source result |
|---|---|---|
| Feb 17 solar | Annular | Necessary bound: not excluded |
| Mar 3 lunar | Total | Total; contact duration/times differ |
| Aug 12 solar | Total | Necessary bound: not excluded |
| Aug 28 lunar | Partial | Total; discrepancy open |

NASA's [2026 catalog](https://eclipse.gsfc.nasa.gov/OH/OH2026.html) and [August eclipse sheet](https://eclipse.gsfc.nasa.gov/LEplot/LEplot2001/LE2026Aug28P.pdf) provide predictions. The solar bounds are necessary tests, not global classifications, and do not settle March/September solar false positives.

## Reproduce

```sh
PYTHONPATH=optimized python benchmarks/ss-calendar-august-2026-audit.py \
  --log-prefix /tmp/new-calendar-august > /tmp/calendar-august.json
PYTHONPATH=optimized python -m unittest discover -s tests -p 'test_ss_calendar_august_2026_audit.py'
```

The prefix produces two new JSONL logs and must not already have matching files. The versioned [JSON result](SS_CALENDAR_AUGUST_2026_AUDIT.json) contains all source states, the four NASA catalog comparisons, the node interval and both source workflows. No Swiss data or NASA-derived source initialization is used.
