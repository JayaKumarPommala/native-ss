# Observed Seville eclipse: SS lunar pāta and contact trace

**Result: the native SS source interval does not include the recorded flash in its global total phase, under the existing nominal-UT clock assumption.** The lunar-node/latitude discrepancy persists, and its cause is not uniquely established. No SS constants, base epoch, or native engine behavior were changed or fitted.

## Independently recorded event

The MIDAS team reports a lunar impact flash recorded from **Seville, Spain**, on 21 January 2019 at **04:41:38.09 UT ± 0.01 s**, during a total lunar eclipse. The paper says the flash occurred about 21 seconds after totality began. Its observational report is available as the [paper](https://arxiv.org/abs/1905.04487) and [full text](https://oup.silverchair-cdn.com/article-minimal/5480892). The quoted 0.01-second uncertainty is **for the flash**, not an independently measured U2 eclipse-contact uncertainty; the paper's approximate totality statement is used as reported event context, not as a precise contact measurement. The exact observing-site coordinates and local visibility are not inferred here.

The source calculation predicts global totality beginning at 05:09:36 nominal UT-like, about **27.97 minutes after the recorded flash**. Swiss calculates totality beginning at 04:41:16 UT, placing the flash 21.63 seconds later. This agrees with the paper's approximate reported context, but the exact Swiss U2 is a model output, not a directly measured contact. `actual_visibility` remains `UNKNOWN` in the SS pipeline. The mismatch is conditional on treating the source clock as UT-like, a mapping not certified by an independent historical epoch observation.

## Pāta source epoch and motion

From the unchanged SS creation-based calculation at the declared Kali 0:

* Lunar mean pāta: **180°**; lunar mandocca: **90°**; mean Sun and Moon: **0°**.
* Lunar node revolution count: **−232,238 per mahāyuga**; corresponding mean rate: **−0.0529848123° per civil day**; period **6794.400 civil days**. These follow the existing SS I.29–34 and I.53–58 calculations, not a fit to this event.
* The epoch label JD 6355425127/10800 and its relation to UT are an existing modeling convention, not an observed 3102 BCE conjunction or a proven ancient UT–TT conversion.

At the flash instant, with source/Sun-relative and Swiss ecliptic-of-date/Sun-relative angles:

| Quantity | Native SS | Swiss reference |
|---|---:|---:|
| Moon − Sun | 179.282° | 179.662° |
| Mean node − Sun | 179.808° | 175.663° |
| Moon − mean node | −0.527° | +3.998° |
| Lunar latitude | −2.48′ | +20.67′ |

SS − Swiss relative phase is −0.380°, node − Sun is +4.145°, and Moon − node is −4.525°; these satisfy the angle-difference identity. Applying the **unchanged SS 270′ jyā rule** to the Swiss Moon–mean-node angle yields +18.83′, closer to Swiss's +20.67′ at this instant. That mixed-model result is an explanatory sensitivity, not an SS prediction or proof of which input is wrong. Swiss mean node and instantaneous node are not identical to each other or automatically identical to SS pāta. A common longitude-zero rotation cancels in the angle differences; different physical planes and apparent/geometric conventions do not.

For context the source-minus-Swiss mean-node-relative-to-Sun difference at nominal 1 January noon is +3.117° in 1800, +3.626° in 1900 and +4.129° in 2000. These isolated dates use different lunar states and the reference frames are not certified equivalent; they do **not** establish an independent physical node drift rate or an epoch correction. The full numerical checkpoints are retained in the JSON.

## Timing decomposition

SS opposition is **43.79 minutes later** than Swiss opposition. For corresponding global umbral contacts:

| Contact | SS − Swiss | Difference relative to each model's own opposition |
|---|---:|---:|
| U1 | +33.13 min | −10.66 min |
| U2 | +28.33 min | −15.46 min |
| U3 | +66.43 min | +22.65 min |
| U4 | +61.62 min | +17.84 min |

These are comparison-model times, not independently observed contact residuals. The nonuniform residual around opposition shows that a single clock translation does not align every contact in this case. It does not uniquely isolate shadow diameter, latitude, speed, coordinate frame or source interpretation.

## Reproduction

```sh
PYTHONPATH=optimized SS_SWISS_EPHE_PATH=/path/to/ephe python benchmarks/ss-observed-seville-node-trace.py --log /tmp/ss-observed-seville.jsonl --output /tmp/ss-observed-seville.json
PYTHONPATH=optimized python -m unittest discover -s tests -p 'test_ss_observed_seville_node_trace.py'
```

The [JSON trace](SS_OBSERVED_SEVILLE_NODE_TRACE.json) records the measured flash separately from source and Swiss predictions, source epoch, three historical checkpoints, the phase/node/latitude stages, contacts and their algebraic decomposition. Diagnostics log each stage and report errors. The Swiss historical files and access details are described in [the earlier pilot](SS_SWISS_KALI_PILOT.md). No site-specific horizon or observationally certified eclipse-contact calculation is claimed.
