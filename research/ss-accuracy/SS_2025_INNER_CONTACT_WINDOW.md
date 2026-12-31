# 2025 lunar eclipse: why U2 and U3 return NO_SEED

**Result: the fixed-point routine has no inner-contact seed because the SS source latitude at opposition exceeds its inner shadow threshold. A separate bounded window search finds no inner crossing in the tested ±6-hour window, so the missing U2/U3 is not explained by the seed alone for this case.** The result is conditional on the implemented SS geometry, clock and bounded search. The observed 2025 total eclipse remains a mismatch; no SS constant, source epoch or baseline was changed.

## The source calculation

The existing engine, using its declared Kali-origin source state and `UNVE_R94_DECLARED` jyā witness, finds true opposition at **2025-03-14 05:45:03 nominal UT-like**. Swiss finds geocentric opposition at **06:54:39 UT**, approximately **69.60 minutes later**. These are model phase roots, not measured eclipse contacts.

At source opposition:

| Source quantity | Value |
|---|---:|
| Lunar latitude, signed | +36.771′ |
| Moon diameter | 29.974′ |
| Umbra diameter | 75.373′ |
| Inner-contact threshold `(umbra − Moon)/2` | 22.700′ |
| Inner seed radicand `threshold² − latitude²` | −836.810 arcmin² |

A negative radicand causes the existing IV fixed-point routine to return `NO_SEED`. That result is not itself a proof that no totality could occur away from opposition: changing latitude can shift the separation minimum. The regression test includes a synthetic case where `NO_SEED` at opposition nevertheless has two later inner crossings.

## Search away from opposition

The existing opt-in [bounded IV window search](../../optimized/ss_recovered/lunar_window.py) was run from **−6 to +6 hours** around source opposition with both 5-minute and 1-minute grids. The source diameters and relative speed are held fixed at opposition, as in this opt-in IV.20 implementation; latitude is advanced using the source jyā rule. The local minimum is refined after the grid search.

| Latitude / motion path | Minimum separation | Inner threshold | Margin above threshold | Inner crossings found |
|---|---:|---:|---:|---:|
| Derivative-based source motion | 36.640′ | 22.700′ | +13.940′ | 0 |
| SS II.47–49 source motion | 36.640′ | 22.677′ | +13.962′ | 0 |
| Corrected-position Moon and pāta callback; derivative speed | 36.640′ | 22.700′ | +13.940′ | 0 |

The corrected-position callback recomputes the source lunar longitude and pāta at each sample but retains the opposition diameters and relative speed. The 1- and 5-minute results agree at the displayed precision. This is stronger evidence than the seed status alone, but it is still a **bounded sampled search**, not a proof of no contact outside the window or of the absence of an off-grid tangency or other minimum. The method is a computational interpretation of the source geometry, not a claim that the text prescribes a modern numerical search.

## Observed contacts and phase/pāta

The [visually checked ALPO observer report](https://alpo-astronomy.org/content/Eclipse/Reports/2026-08-28/ALPO_Lunar_Eclipse_Report_Robert_H_Hays_Jr_2025-03-14.pdf) records U1 **05:09:15**, U2 **06:26:05**, U3 **07:31:35**, and U4 **08:47:50 UT**. Its clock calibration and visual-edge uncertainty are not specified. Swiss predicts all four contacts within about 24 seconds of the written times, but those residuals are not a statistical validation without an uncertainty budget. The unchanged SS source predicts U1 04:31:49 and U4 07:11:24 nominal UT-like and does not compute U2/U3. See [the earlier observed-reading comparison](SS_INDEPENDENT_ECLIPSE_READINGS.md).

At the midpoint of the reported U2/U3, SS minus Swiss relative phase is **+0.549°**, and Moon−mean-node angle **−3.497°**; SS latitude is **+33.81′**, Swiss latitude **+18.93′**. The midpoint is a sampling convention, not an observed opposition. Swiss mean node is modeled, not measured; the SS-to-Swiss physical plane and the nominal source clock are not authenticated. This identifies the relevant discrepancies without proving a unique responsibility for any source phase, node count, epoch or shadow constant.

## Text and implementation boundary

SS IV.10–15 supplies the source eclipse size and contact-duration relationships; [Raṅganātha's IV.15 commentary](https://indike.org/pramana/in.astro.siddhanta.early.suryasiddhanta!ranganatha.4.15) discusses recomputing the Moon and pāta for ingress and egress and repeating the calculation. The existing fixed-point `NO_SEED` is a limitation of that numerical route, not a textually established global no-contact result. The bounded alternative was already present and is used here without altering the baseline. For this particular 2025 source state, changing the numerical route alone does not recover the reported total contacts.

No verified implementation bug was established in this run. The observational mismatch, source phase/latitude, physical time and reference-plane conventions and the model's fixed-geometry assumptions remain open. More precisely timed visual or calibrated photographic edge data would improve uncertainty assessment; the 2025 U1–U4 observations already exist and should not be described as unavailable.

## Reproduce

```sh
PYTHONPATH=optimized SS_SWISS_EPHE_PATH=/path/to/ephe python benchmarks/ss-2025-inner-contact-window.py --log /tmp/ss-2025-inner-new.jsonl --output /tmp/ss-2025-inner-new.json
PYTHONPATH=optimized python -m unittest discover -s tests -p 'test_ss_2025_inner_contact_window.py'
```

Use a new log file. The [machine-readable trace](SS_2025_INNER_CONTACT_WINDOW.json) includes source phases, seed radicand, both motion modes, two grid sizes, corrected-position latitude search, reference opposition and the observed contact comparison.
