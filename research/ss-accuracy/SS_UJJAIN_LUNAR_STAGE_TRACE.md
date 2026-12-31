# Ujjain lunar phase, latitude and contact-stage trace

**Result: the 2022 and 2026 cases have different opposition timing and contact-duration residuals; their latitude differences are strongly associated with the Moon–node angle in this diagnostic. No unique historical clock, source-plane mismatch or faulty SS constant has been established, and the discrepancies remain unresolved.** The native SS baseline, source counts, fixed 270′ maximum latitude and commentary ayana options are unchanged.

## Evidence and method

Use the same Ujjain cases and evidence qualifications in [SS_UJJAIN_AYANA_OBSERVATIONS.md](SS_UJJAIN_AYANA_OBSERVATIONS.md). The 2022 local report describes community activity after an eclipse, without a timed astronomical contact measurement. The Indian government published pre-event predicted timings; Swiss eclipse contacts and positions are computed references, not independent local measurements. The source and Swiss global lunar contacts are geocentric; Ujjain affects horizon visibility, not the instant the Moon meets Earth's umbra.

SS I.68–70 and II.57 supply lunar vikṣepa, and [IV.6–17](https://indike.org/pramana/in.astro.siddhanta.early.suryasiddhanta.4) gives opposition, umbral size and contact rules. Burgess's [IV.13 commentary](https://upload.wikimedia.org/wikipedia/commons/2/2b/Translation_of_the_S%C3%BBrya-Siddh%C3%A2nta%2C_A_Text-Book_of_Hindu_Astronomy%3B_With_Notes%2C_and_an_Appendix_%28IA_jstor-592174%29.pdf#page=137) explains the center-separation geometry and its fixed-latitude illustration. The implementation retains its selected jyā witness and SS IV constants.

Swiss ecliptic-of-date **opposition** is solved independently from its Sun and Moon longitudes; SS opposition is the native source root. The source nominal JD is assumed UT-like. These are different from greatest eclipse, moonrise and local maximum. Reference angles use apparent ecliptic-of-date coordinates. Sun-relative angles cancel a common longitude-zero rotation, but not unequal ecliptic planes, apparent/geometric conventions, different definitions of mean node or an uncertain source clock. Swiss and SS nodal angles are therefore conditional comparisons, not observed absolute nodes.

## Phase and contacts

| Case | SS opposition − Swiss opposition | U1 residual | U2 residual | U3 residual | U4 residual |
|---|---:|---:|---:|---:|---:|
| 8 Nov 2022 | −53.11 min | −49.60 | −52.83 | −45.01 | −48.23 |
| 3 Mar 2026 | −19.64 min | −23.78 | −35.40 | +4.67 | −6.94 |

All contact values are SS minus Swiss in minutes for corresponding global umbral contacts. Subtracting the opposition residual from each contact residual leaves the following differences in contact timing **relative to each model's own opposition**:

| Case | U1 | U2 | U3 | U4 |
|---|---:|---:|---:|---:|
| 8 Nov 2022 | +3.51 min | +0.27 min | +8.10 min | +4.88 min |
| 3 Mar 2026 | −4.14 min | −15.76 min | +24.31 min | +12.71 min |

This is an algebraic decomposition, not a fitted clock correction. For the 2022 case, much of the common offset coincides with the opposition-time difference; for 2026, especially U2 and U3, substantial nonuniform timing remains. It does not prove whether the historical clock, phase model, shadow geometry, or several causes are responsible. Ayana sign is an orientation option in the current code and does not affect these IV contacts.

## Moon–node and latitude at Swiss opposition

| Case | SS latitude | Swiss latitude | SS 270′ jyā rule using Swiss Moon−mean-node angle | SS−Swiss relative phase | SS−Swiss node relative to Sun | SS−Swiss Moon−node angle |
|---|---:|---:|---:|---:|---:|---:|
| 8 Nov 2022 | −4.94′ | +14.50′ | +14.03′ | +0.439° | +4.464° | −4.024° |
| 3 Mar 2026 | −0.41′ | −21.68′ | −18.76′ | +0.168° | +4.064° | −3.897° |

The last three columns obey the angular identity `(Moon−node residual) = (Moon−Sun residual) − (node−Sun residual)`, modulo 360°. The third latitude is a **hybrid sensitivity calculation**, not an SS prediction: it uses Swiss's Moon−mean-node angle with the unchanged SS jyā table and 270′ amplitude. At these two instants, the hybrid accounts for much of the numerical latitude difference, while about +0.47′ and −2.92′ respectively remain relative to Swiss. This does **not** prove the node rate, epoch or missing physical amplitude is wrong. Swiss mean and osculating nodes have different definitions, the ecliptic planes are not certified equal, and the Moon and node can have correlated errors.

The source IV calculated umbral diameters at the source oppositions are 79.750′ in 2022 and 82.817′ in 2026; source lunar diameters are 31.371′ and 32.271′. These are SS model outputs, not independently measured Swiss shadow diameters. The current test does not claim to isolate or resolve the size contribution from the timing/latitude effects.

## Reproduce and limits

```sh
PYTHONPATH=optimized SS_SWISS_EPHE_PATH=/path/to/ephe python benchmarks/ss-ujjain-lunar-stage-trace.py --log /tmp/ss-ujjain-stage.jsonl --output /tmp/ss-ujjain-stage.json
PYTHONPATH=optimized python -m unittest discover -s tests -p 'test_ss_ujjain*.py'
```

The [JSON output](SS_UJJAIN_LUNAR_STAGE_TRACE.json) includes stages at both source and Swiss opposition, the mean- and osculating-node sensitivity, source manda/mandocca values and each contact decomposition. JSONL logging includes the source inputs and results. The same-instant comparison is not an independent measurement of the ancient epoch or a globally validated source plane; no site-specific visibility certification, penumbral eclipse prediction or new formula is asserted.
