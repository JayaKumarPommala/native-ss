# Lunar phase, latitude and shadow: observed-contact isolation

## Status

The 2025 and 2026 discrepancies remain unresolved. This study isolates same-instant **diagnostic** components and adds an opt-in source-window route for a separately verified off-opposition omission. No SS constant or baseline calculation was changed. Swiss is an external computational reference; its positions are not independent measurements and were not used to initialize or calibrate SS.

## Source basis

[SS IV.10–12 and Burgess's translation](https://indike.org/pramana/in.astro.siddhanta.early.suryasiddhanta.4.10) compare the Moon's latitude with the half-sum and half-difference of the eclipse diameters. [IV.14–15](https://indike.org/pramana/in.astro.siddhanta.early.suryasiddhanta.4.14) propagate the relevant motions toward contact and separation; the existing IV.18–20 opt-in window searches away from opposition. These references support the bounded source procedure, not a claim of complete source/commentary authentication or a physical accuracy certificate.

## 2025 measured contacts: same-instant decomposition

[Hays's original observing form](https://alpo-astronomy.org/content/Eclipse/Reports/2026-08-28/ALPO_Lunar_Eclipse_Report_Robert_H_Hays_Jr_2025-03-14.pdf), page 1, reports U1 05:09:15, U2 06:26:05, U3 07:31:35, U4 08:47:50 UT. Observation and clock uncertainty and visual-edge methodology are not stated. These are an independent observation of contacts; the Swiss sky positions below are reference-model outputs evaluated at those reported times, not independent observations.

At each instant calculate the source's planar longitudinal displacement `x = 60 * wrap(Moon − Sun − 180°)` and lunar latitude `y`, and its existing motion-adjusted umbral/lunar diameter threshold. A positive margin is centre separation minus the relevant threshold: it indicates outside that threshold in this planar screen. U1/U4 use the outer contact threshold; U2/U3 use the inner totality threshold. Diameters are recalculated from source motions at each observed time, not borrowed from Swiss.

For diagnosis only, evaluate the same source threshold with `x` and/or `y` replaced by Swiss values at the same instant. Swiss `y` is Moon latitude plus Sun latitude, relative to the anti-solar shadow direction. Two-order averaging shares the nonlinear interaction between the phase and latitude substitutions. Components are signed arcminutes of separation reduction, not timing errors or fitted corrections. Plane/clock compatibility remains assumed, the geometry is planar, and source threshold and visual observation use different shadow/limb conventions.

| Reported contact | Source x | Source y | Swiss reference x | Swiss relative y | Source threshold | Source margin | Phase diagnostic | Latitude diagnostic | Reference geometry against source threshold |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| U1 | −16.93′ | +38.20′ | −48.69′ | +24.03′ | 52.67′ | −10.89′ | −22.51′ | +9.99′ | +1.62′ |
| U2 | +19.39′ | +35.13′ | −13.20′ | +20.45′ | 22.70′ | +17.42′ | +3.22′ | +12.56′ | +1.64′ |
| U3 | +50.35′ | +32.48′ | +17.05′ | +17.41′ | 22.70′ | +37.22′ | +26.07′ | +9.48′ | +1.67′ |
| U4 | +86.39′ | +29.40′ | +52.23′ | +13.86′ | 52.67′ | +38.58′ | +32.38′ | +4.83′ | +1.37′ |

The two diagnostic components add to source margin minus reference-geometry margin for each row; either can be negative. In this comparison latitude contributes more at U2 and phase more at U3. At the reported U2/U3 the source model lies outside its totality threshold. Reference geometry evaluated with that source threshold lies about 1.6–1.7′ outside it. That residual **is not an isolated measured shadow-radius error**: it also includes the reference positions, plane/clock assumptions, planar approximation and visual contact uncertainty. A threshold increase inferred from this residual would be a fit and has not been applied. The result does not identify a unique faulty SS parameter.

The [Orwell Astronomical Society](https://www.oasi.org.uk/archive/observations/20260828_LE/20260828_LE.php) records a partial eclipse and an image around 04:00 UT on 2026-08-28. At exactly 04:00 UT, source separation is 18.76′ against a 24.28′ totality threshold, while reference geometry against that source threshold is 4.32′ outside. The image time is approximate; this is a conditional classification check, not a measured contact or a threshold fit.

## Verified off-syzygy workflow gap and additive fix

The legacy source pipeline classifies at opposition and places nonoverlapping events in `no_overlap_at_syzygy`. This is accurate as a statement about opposition but is insufficient as a **full bounded contact search**: the evolving lunar latitude can permit a later shallow overlap. In the 1500–2026 Swiss-reference-selected lunar set, the existing SS source rules show this behavior for source oppositions associated with 1601-06-15, 1887-08-03 and 1981-07-17. The legacy default returns no eclipse for these after its syzygy-only screen. The new explicit `SS_LUNAR_OFF_SYZYGY_V1` operation calls the **already existing** SS IV-window routine with explicit jyā witnesses and reports whether a bounded, sampled overlap is found. It adds logging and does not change the legacy route, constants, epoch or source geometry.

For the 1981 case, source latitude at opposition exceeds its outer threshold (55.207′ versus 55.031′), but the bounded 1-minute sampled source search brackets two later contacts and a minimum of 55.018′. The resulting **source-model umbral overlap is about 4.97 minutes**, not a validated physical eclipse duration. [NASA's reference catalog](https://eclipse.gsfc.nasa.gov/LEdecade/LEdecade1981.html) lists a partial eclipse with an umbral phase of about 2 h 43 min. Thus recovering the missed source-window event does **not** fix its physical timing or duration, and does not fix 2025 totality. The three cases were found in a reference-selected set, not a complete false-positive/false-negative search; bounded sampling can miss tangencies and multiple minima.

## API and reproduction

Example input, with an already calculated source opposition, and no Swiss input:

```json
{
  "mode": "source_accuracy",
  "profile": "SS_LUNAR_OFF_SYZYGY_V1",
  "operation": "lunar_off_syzygy_window",
  "arguments": {
    "opposition_jd": "2444802.661617655",
    "axis": "R94_NOMINAL_JD",
    "latitude_witness": "UNVE_R94_DECLARED",
    "manda_witness": "UNVE_R94_DECLARED"
  }
}
```

The output `OFF_SYZYGY_UMBRAL_OVERLAP` is a source-plane sampled result only; it is not a global visibility or historical-observation certificate. Other results include `OVERLAP_AT_OPPOSITION`, `TANGENT_AT_OPPOSITION`, `INDETERMINATE_WINDOW_BOUNDARY`, `POSSIBLE_UNBRACKETED_OVERLAP` and `NO_SAMPLED_UMBRAL_OVERLAP`.

With Swiss Ephemeris 2.10.03 and the checksummed external data described in `SS_KALI_MANDA_CENTURY_WINDOWS.md`, reproduce the component trace:

```sh
PYTHONPATH=optimized python benchmarks/eclipse_contact_component_audit.py \
 --library /path/libswisseph.so --ephe-dir /path/ephe \
 --output /tmp/contact-components.json --log /tmp/contact-components.log --debug
PYTHONPATH=optimized python -m unittest discover -s tests -p 'test_lunar_off_syzygy.py'
PYTHONPATH=optimized python -m unittest discover -s tests -p 'test_eclipse_contact_component_audit.py'
```

The companion JSON files provide each contact's component values and the three source-window cases. Tests verify the additive API, three cases, unchanged legacy result, no 2025 totality claim, input validation and component-accounting identity.

