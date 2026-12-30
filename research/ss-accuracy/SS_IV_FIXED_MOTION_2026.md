# SS IV fixed daily motion, jyā and II.47–49: 2026 lunar audit

## Outcome

The remaining lunar eclipse discrepancies are **not resolved**. This run implements an explicit jyā witness in the existing IV.14–15 fixed-daily-motion latitude callback and uses it in an opt-in source audit. Omitting the witness retains the previous continuous-sine callback behavior. No source constants, original Kali epoch, baseline files or observer locations were changed; Swiss was not used.

The explicit source reading and the previously used recomputed-position callback give identical contact labels to the nearest second for all four tested source/event combinations. The existing SS II.47–49 tabular daily-motion reading was also carried all the way through the source IV.1–5 disk sizes and IV.14–17 contact iteration at the same source phase root. It changes a reported contact by at most one second in these cases. Neither choice resolves the NASA discrepancy.

NASA eclipse values are predictions, not measurements. Source times are nominal UT-like labels; equivalence to UT is an assumption. The March reference-initialized scenario uses NASA-predicted geometry and is not an independent prediction from Kali 0. The native Kali scenario is separately identified. Source/numerical roots, frame choices and NASA's shadow convention remain qualifications, not confirmed modern physical observations.

## Source and commentary

[SS IV.12–17 and Burgess translation](https://indike.org/pramana/in.astro.siddhanta.early.suryasiddhanta.4) give separate contact and totality half-durations, motion-based latitude updates and iteration. [Raṅganātha on IV.15](https://indike.org/pramana/in.astro.siddhanta.early.suryasiddhanta!ranganatha.4.15) explicitly describes opposite node direction and separately iterated immersion and separation, including totality. [Raṅganātha on II.47](https://indike.org/pramana/in.astro.siddhanta.early.suryasiddhanta!ranganatha.2.47) discusses subtracting lunar apsis daily motion in calculating the lunar motion correction. [Raṅganātha on IV.1–2](https://indike.org/pramana/in.astro.siddhanta.early.suryasiddhanta!ranganatha.4.1) discusses the true-to-mean speed scaling of disk diameter. These are electronic witnesses, not a fresh collation of every manuscript or commentary.

## Conditions actually applied

* Source syzygy is solved with the existing exact mean phases and jyā-based manda corrections. The Moon and its node are evaluated at that source opposition. The fixed-motion callback advances the Moon with its true daily motion and the node in the opposite (retrograde) direction, with separately signed offsets before and after opposition.
* `UNVE_R94_DECLARED` is selected explicitly for latitude as well as manda. Source disk sizes use the respective true-to-mean rate ratios; IV.4–5 umbral taper is computed by the existing source module. No NASA radius or NASA fitted value enters either source calculation.
* The four IV.12–15 branches are iterated separately. IV.18–23 forward and inverse raw obscuration are also tested at zero obscuration, and their contact offsets agree with the direct source external contacts within the solver tolerance. `NO_SEED` only records a failure to obtain an initial real root, not a proof that there is no contact at any time.
* The alternative II.47–49 source speeds are evaluated at the same opposition and applied consistently to disk sizes, the relative motion and the propagated lunar latitude. They do not change the source phase root, the saved baseline or any constant. This is an alternative source calculation, not a proof that one of the two source speed definitions is physically correct.

| Scenario | Eclipse | Fixed-motion source U1 | Source U2–U3 | Source U4 | NASA reference |
|---|---|---|---|---|---|
| Native Kali | March 3 | 09:26:18 | 10:29:08–12:07:32 | 13:10:21 | Total; U1 09:50:00, U2 11:04:26, U3 12:02:45, U4 13:17:10 UT |
| Native Kali | August 28 | 01:30:27 | 02:33:37–04:11:25 | 05:14:34 | Partial; U1 02:33:48, U4 05:51:55 UT |
| March reference initialized | March 3 | 09:49:58 | 11:08:12–11:59:28 | 13:17:42 | Same March reference |
| March reference initialized | August 28 | 01:58:26 | No inner seed | 05:17:17 | Same August reference |

The prior recomputed-position iteration produces the same rounded-second labels for these rows. With the alternative II.47–49 rate, March reference-initialized U2–U3 becomes 11:08:13–11:59:27; in the other rows individual labels also differ by no more than one second. Those last digits are numerical reporting precision, not accuracy certification. The NASA March and August eclipse sheets are [here](https://eclipse.gsfc.nasa.gov/LEplot/LEplot2001/LE2026Mar03T.pdf) and [here](https://eclipse.gsfc.nasa.gov/LEplot/LEplot2001/LE2026Aug28P.pdf).

## Full coverage is not established

The repository has executable bindings for IV.1–26, but this does **not** establish that every rule, parameter, condition or commentary reading across all 14 SS chapters has been authenticated or applied. The active geocentric lunar test applies the rules detailed above. IV.24–26 concern observer-dependent diagram orientation and projection and cannot be applied as geocentric corrections without adding an observer and a justified frame. Chapter V solar parallax is not a lunar shadow term. Penumbra, actual visibility and external manuscript collation remain outside this run. The IV.18–23 forward/inverse zero-obscuration check is a numerical consistency test, not a source-independent validation.

The phase drift and shadow threshold need further source and convention work. NASA's atmospheric/Danjon shadow and modern reference geometry are not the same definition as SS sūcī and taper; neither the 270′ latitude rule nor any source speed, diameter or epoch has been altered to force agreement.

## Reproduce

```sh
PYTHONPATH=optimized python benchmarks/ss-iv-linear-motion-2026.py \
  --log /tmp/ss-iv-linear-motion.jsonl > /tmp/ss-iv-linear-motion.json
PYTHONPATH=optimized python -m unittest discover -s tests -p 'test_ss_iv_linear_motion_2026.py'
```

The JSONL path must not exist. Logs include derived event dates and positions. Deterministic output: `SS_IV_LINEAR_MOTION_2026.json`. The previous phase/shadow analysis and source-call coverage are in `SS_PHASE_SHADOW_COVERAGE_2026.md`; the additional speed reading had previously been tested only with a fixed-chord sensitivity in `NASA_MANDA_MOTION_AUDIT_2026.md`.
