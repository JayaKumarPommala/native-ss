# Burgess's calendar anchor and the August 2026 eclipse margins

## Finding

The previous calendar discrepancy remains **unresolved as a historical convention**, but a second worked example by Burgess independently cross-checks his *printed day counts within the same book*. His January 1, 1860 count plus 36 consecutive civil days agrees with his February 6 count. It is not independent evidence of Kali 0 or of Burgess's intended treatment of the lunar date.

The unmodified source still predicts **total** for the August 28, 2026 lunar eclipse; NASA's 2009 eclipse-sheet prediction is **partial**. Comparing each model at its own predicted greatest eclipse shows that their center distances differ by roughly 24.25′, while their inner-containment thresholds differ by roughly 1.46′. This is a descriptive comparison, not a unique attribution to the node, lunar motion, latitude, clock, frame or shadow convention. No source constant, epoch, original baseline, observer site or model state has been calibrated to NASA.

## Calendar: another Burgess example and his date-naming rule

The scanned 1935 reprint in the user's Library (SHA-256 `f765db0ab38947af21e394d2ceac308712d05d571e01b7827128c13656d2d231`) was visually examined at printed pp. 29, 33–35 and 339–340 (PDF pp. 82, 86–88, 392–393). This checks one reprint, not the original 1860 journal image or a manuscript.

On p. 29 Burgess distinguishes a practical sunrise-to-sunrise day from the midnight-to-midnight day used for astronomical calculation. He explains a civil-date naming convention in terms of the lunar day that **ends within** the civil day, including a treatment when two lunar days end within one solar day. This source reading matters: an eclipse-day name is not automatically the number of true tithis completed at the preceding midnight. It does not by itself prove which sunrise/meridian convention governs the appendix's input or that an omitted tithi occurred in this case.

On pp. 34–35, Burgess's January 1 worked example uses 4,960 elapsed Kali years, nine elapsed months and seven elapsed lunar days. His appendix gives 1,811,981 days for the February 6 example. Replaying the published counts using SS I.48–50 and the original constants:

| Check | Result |
|---|---:|
| January 1, 1860, printed and calculated | 1,811,945 |
| Consecutive Gregorian calendar days from January 1 to February 6 | 36 |
| January 1 count + 36 | **1,811,981** |
| Appendix February 6 printed count | **1,811,981** |
| SS integer algorithm, February input 10 months and 13 elapsed tithis | 1,811,981 |
| Same algorithm, 10 months and 14 elapsed tithis | **1,811,982** |

This confirms that the appendix day count agrees with Burgess's earlier January anchor plus the intervening civil days. It does not explain why the appendix associates that count with 14 elapsed days. The source's distinct mean and true tithi boundaries, and the different Ujjain and Washington midnights, are traced in [the preceding audit](SS_CALENDAR_AUGUST_2026_AUDIT.md). Strict replay continues to mark the literal one-day input conflict; it does not silently substitute 13 or change the calendar algorithm. [SS I.48–51](https://indike.org/pramana/in.astro.siddhanta.early.suryasiddhanta.1) supplies the elapsed-count procedure.

## August eclipse: center distance versus threshold

The NASA [August 2026 eclipse sheet](https://eclipse.gsfc.nasa.gov/LEplot/LEplot2001/LE2026Aug28P.pdf) reports axis distance 0.4647°, umbral radius 0.6840°, and lunar semidiameter 15′18.2″ at NASA's predicted greatest eclipse. Subtracting lunar semidiameter from umbral radius gives NASA's inner-containment threshold. The source calculates its own center distance and SS IV.1–15 disk radii at its own minimum separation. A positive `center − threshold` indicates that the Moon is not fully inside the umbra at that instant.

| Model, at its own predicted greatest eclipse | Center distance | Inner threshold | Center − threshold | Classification |
|---|---:|---:|---:|---|
| SS source, 03:22:31 nominal | 3.634′ | 24.280′ | **−20.646′** | Total |
| NASA, 04:12:49 UT | 27.882′ | 25.737′ | **+2.145′** | Partial |

From the displayed rounded figures, the margin difference is approximately `24.248′` (center difference) minus `1.457′` (threshold difference), or `22.791′`. The worst-case rounding bound from NASA's displayed axis, umbral radius and lunar semidiameter is about ±0.00684′; its stated margin stays positive. This supports that changing the inner threshold by the difference between these reported models alone would not explain the classification difference **for this comparison**.

The two minima are at different times; NASA uses a Danjon shadow and its own reference geometry, while the source uses an SS planar construction and a nominal UT-like label. Source center separation is not an independently observed NASA axis. Consequently the arithmetic comparison does **not** prove which source parameter is erroneous, isolate a same-time vector difference, certify the historical source, or justify substituting NASA radii or positions. It also does not establish a general eclipse-absence theorem. The earlier [node-to-opposition trace](SS_KALI_NODE_PHASE_2026.md) separately documents why a single uniform time shift does not reconcile the two models' reported intervals under their stated conventions.

The four NASA-listed 2026 eclipses were rerun. The source returns necessary solar bounds for February and August, predicts total for March lunar, and total for August lunar; NASA lists annular, total lunar, total solar and partial lunar respectively. Solar bounds are not global visibility or type determinations. NASA's results are model predictions, not measured contact observations. No Swiss data were used.

## Reproduce

```sh
PYTHONPATH=optimized python benchmarks/ss-burgess-august-axis-audit.py \
  --log /tmp/new-burgess-axis.jsonl > /tmp/burgess-axis.json
PYTHONPATH=optimized python -m unittest discover -s tests -p 'test_ss_burgess_august_axis_audit.py'
```

The log file must not already exist. The [machine-readable audit](SS_BURGESS_CALENDAR_AUGUST_AXIS_2026.json) records the calendar arithmetic, each predicted margin, NASA's printed precision, the full four-event source rerun and the qualifications. The original source-state and constants remain unchanged.
