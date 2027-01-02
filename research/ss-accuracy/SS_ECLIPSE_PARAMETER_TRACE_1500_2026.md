# Eclipse parameter trace, 1500–2026

## Scope and status

This trace builds on the continuous 1500–2026 reference-selected eclipse dataset: 1,277 lunar and 1,255 solar events. It evaluates the unchanged SS model at each Swiss geocentric opposition or conjunction instant. Swiss Ephemeris 2.10.03 Lahiri is a reference and is **not** used to initialize, rephase, or modify the SS model; the model runs forward from its existing nominal Kali origin. The jyā manda and latitude witnesses are `UNVE_R94_DECLARED`. No constants or baseline calculations were altered.

The period includes reconstructed Swiss eclipses, not 2,532 independent historical observations. Source nominal Julian dates are treated numerically as UT for this diagnostic; equivalence of clock, mean-node/apsis definitions and physical reference plane remains unproved. Reference-selected events alone do not establish the global false-positive rate.

## Reproducible decomposition

At each reference phase, with `B(M,N)` the **existing SS tabular lunar-latitude function** and `M` and `N` the true Moon longitude and mean node longitude in their respective models, write:

```
SS latitude − Swiss latitude
 = [B(SS Moon, SS node) − B(SS Moon, Swiss mean node)]
 + [B(SS Moon, Swiss mean node) − B(Swiss Moon, Swiss mean node)]
 + [B(Swiss Moon, Swiss mean node) − Swiss latitude].
```

The code checks this identity for every event and also calculates the reverse substitution order. These hypothetical evaluations diagnose sensitivity; they are **not** accepted SS inputs, predictions, calibrations or SS-prescribed corrections. The terms interact and are order-dependent. The last term bundles differences in latitude amplitude, true versus mean node, reference plane and other geometric effects. Mean absolute terms cannot be added to recover the mean absolute total; signed terms may cancel. Consequently, these numbers do not prove a physical cause or isolate a single erroneous parameter.

| Period | Lunar events | Mean absolute latitude difference | Mean absolute node-first term | Mean absolute longitude-second term | Mean absolute remainder |
|---|---:|---:|---:|---:|---:|
|1500–1599|232|8.28′|12.38′|4.09′|4.52′|
|1600–1699|250|10.78′|13.62′|3.04′|4.90′|
|1700–1799|256|13.00′|14.87′|2.04′|4.92′|
|1800–1899|249|15.06′|16.13′|1.43′|4.81′|
|1900–1999|229|17.63′|17.40′|1.48′|4.53′|
|2000–2026|61|19.33′|18.21′|1.69′|4.25′|

The solar-event set gives similar modern diagnostic sizes: mean absolute latitude difference 19.11′ and node-first term 18.19′ over 60 events. Both substitution orders are in the accompanying CSV. The result prioritizes checking node epoch/rate, branch and reference-plane assumptions; it does not establish that adjusting the node is correct or textually authorized.

At the same Swiss phase instant the source longitude residual is independently checked as the wrapped sum of **source mean Sun–Moon phase + source lunar manda − source solar manda**. This is an algebraic accounting identity, not a decomposition of the Swiss orbit or proof that any one term is wrong. Mandocca differences are versus Swiss analytical mean apogee, not an observed lunar apogee; their changing values are in the CSV.

| Reference lunar eclipse | Latitude residual | Node-first term | Longitude-second term | Remainder | Source phase residual at Swiss phase |
|---|---:|---:|---:|---:|---:|
|2025-03-14|+14.85′|+18.54′|−2.13′|−1.56′|+0.548°|
|2025-09-07|−18.89′|−18.54′|−3.10′|+2.75′|−0.021°|
|2026-03-03|+21.28′|+18.62′|−0.26′|+2.92′|+0.168°|
|2026-08-28|−22.05′|−18.60′|−0.83′|−2.62′|+0.452°|

These are signed same-instant angular differences, **not** eclipse contact-time errors. The alternating latitude signs follow the node geometry and do not by themselves demonstrate an ayana-dependent correction. The 2026 reference eclipse types agree with [NASA's 2026 listing](https://eclipse.gsfc.nasa.gov/OH/OH2026.html); independent observation accounts are linked in the preceding eclipse report.

## Source and code checks

SS I.68–70 specifies a maximum lunar latitude of 270 arcminutes, and II.6, II.29–33 and II.57 discuss node deflection, anomaly/jyā and latitude. See [SS I.68](https://indike.org/pramana/in.astro.siddhanta.early.suryasiddhanta.1.68) and [Burgess's SS II translation and commentary](https://indike.org/pramana/in.astro.siddhanta.early.suryasiddhanta~en-burgess.2). IV.1–5 describes mean and corrected diameters and the shadow taper: [SS IV.1–5](https://www.siva.sh/surya-siddhanta/4/1-5). These establish the rules checked here, not full authentication of the engine or all commentary readings.

New checks cover zero and signed maximum lunar latitude at node/quadrature, lunar manda signs and zeros in the four quadrants, separate IV disk-rule implementation agreement, substitution units/signs, and rejection of an archived source-state mismatch. The event trace checks both the latitude and source phase identities at all 2,532 events. These checks found no verified error in the tested implementation. **The eclipse discrepancies remain unresolved**; no engine change, adjusted constant, or observational correction has been promoted. Further work needs a documented transformation between SS and Swiss planes/nodes and independent measured position and contact data with uncertainty; a fit to the reference would not establish an SS rule.

## Reproduction

Use the Swiss 2.10.03 library and file-backed ephemerides described in `SS_KALI_MANDA_CENTURY_WINDOWS.md`, together with the two prior event CSVs:

```sh
PYTHONPATH=optimized python benchmarks/eclipse_parameter_trace.py \
 --library /path/libswisseph.so --ephe-dir /path/ephe \
 --lunar-csv research/ss-accuracy/SS_LUNAR_ECLIPSES_1500_2026.csv \
 --solar-csv research/ss-accuracy/SS_SOLAR_ECLIPSES_1500_2026.csv \
 --csv /tmp/parameter-trace.csv --json /tmp/parameter-summary.json \
 --log /tmp/parameter-trace.log --debug
PYTHONPATH=optimized python -m unittest discover -s tests -p 'test_eclipse_parameter_trace.py'
```

The CSV includes all 2,532 reference-event diagnostics, including both substitution orders; JSON contains per-century summaries. Debug logging is opt-in and contains one record per event. Validate external Swiss files against the hashes in the prior provenance report.
