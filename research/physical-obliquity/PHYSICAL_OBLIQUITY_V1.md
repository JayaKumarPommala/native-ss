# EXTERNAL-PHYSICAL-OBLIQUITY-01 — secular law and Swiss comparison

## Scope and conclusion

The source-only SS model remains 24° (tabular) or 23.9751819037° (continuous interpretation of 1397/3438). No source constant, baseline, ayana law, planetary model, or birth calculation is replaced. Our prior [SS historical shadow reconstruction](../ss-accuracy/OBLIQUITY_HISTORY_V1.md) establishes the geometry but supplies no qualified series of dated shadow observations.

The separately named external research profile evaluates two published, physically derived secular solutions using our own standard-library implementation. Neither uses Swiss values to fit its coefficients. This is a reproduction of published physical models, not a newly integrated N-body solution or a law derived from SS verses. Swiss is a model comparison, not independent measurement. In particular, Vondrák et al. (2011), §2.2, used the earlier La93 precession/obliquity integration with updated constants, so the models have related scientific lineage, despite distinct computations. Do not call agreement independent observational certification.

## 1. Why a physical tilt depends on time

Define unit vectors s(t) along the mean Earth spin pole and n(t) along the mean terrestrial orbital pole. Tilt ε(t) is the angle between these normals.

```text
ε(t) = acos(s(t) · n(t))
dε/dt = −(ṡ · n + s · ṅ) / sin ε
```

For a simplified orbit-averaged axisymmetric Earth torque, ṡ = α(s·n)(s×n), where α is a precession constant determined by gravitational torque, rotational angular momentum and Earth flattening. The spin-pole derivative is perpendicular to n. In the fixed-orbit-plane limit this torque alone changes precession longitude but not tilt. With a moving orbital pole, changing inclination and nodal phase, the second term is generally nonzero. Solar and lunar torques, planetary perturbations to Earth's orbit, and (for long durations) evolution of the Earth–Moon system are essential; an ayana angular displacement is not obliquity. This vector identity illustrates the mechanism, not a replacement for the full differential equations. Laskar 1986 §4 (equations 23–35) combines the secular orbital-plane motion with rigid-Earth rotational dynamics and numerically integrates the coupled precession/obliquity equations.

## 2. Independent historical law: Laskar 1986

Table 8 and eq. 35 give the following coefficients, transcribed without alteration. Use TT Julian day and u = (JD_TT − 2451545.0) / 3652500, i.e. multiples of 10,000 Julian years of 365.25 days.

```text
ε (arcseconds) = 84381.448
                − 4680.93 u − 1.55 u² + 1999.25 u³
                − 51.38 u⁴ − 249.67 u⁵ − 39.05 u⁶
                + 7.12 u⁷ + 27.87 u⁸ + 5.79 u⁹ + 2.45 u¹⁰

ε (degrees) = ε (arcseconds) / 3600
dε/dt (arcseconds/Julian century) = Σ(i cᵢ uⁱ⁻¹)/100
```

At J2000: 23°26′21.448″; instantaneous secular rate −46.8093 arcseconds per Julian century. The polynomial is evaluated with Horner's method, its rate analytically. The enforced domain is ±10,000 Julian years from J2000. Laskar's original article gives an estimated internal theoretical precision of order hundredths of an arcsecond after 1,000 years (with exact initial constants) and a few arcseconds after 10,000 years; comparison with a newer model need not meet that original estimate. In fact the far-future endpoint differs by 22.64″. No extrapolation or patch to match Swiss.

## 3. Separate long-period reduced model: La2004

Laskar et al. 2004, §8.3, eqs. 33, 35 and Table 7 specify a 16-frequency reduced approximation. It approximates the full numerical solution and includes a phase term for tidal dissipation. Its main component's period is 40,978 years; other components change the amplitude and phase, so a single 41-kyr sine wave is insufficient.

```text
t = (JD_TT − 2451545.0) / 365.25  [Julian years]
ε(t) = 23.254500° + Σ Aₖ cos(((νₖ + p₁t)t)/3600 + φₖ)
p₁ = −13.526564 × 10⁻⁹ arcsec/yr²
Aₖ, φₖ in degrees; νₖ in arcsec/yr; cosine argument in degrees.
Domain: −15,000,000 through +2,000,000 Julian years from J2000.
```

All 16 published (ν, A, φ) triples are in [physical_obliquity.py](../../optimized/physical_obliquity.py). This coarse spectral approximation is not the full orbit/tilt numerical dataset: at J2000 it differs from Swiss by −62.76″. It has not passed a precision gate on the historical interval and must not replace the historical polynomial or serve a precision birth-time solver. Rates use the derivative of the phase, ν+2p₁t. Do not splice either solution or zero its offset against Swiss.

## 4. Reproducible Swiss data comparison

Installed pyswisseph 2.10.3.2 (Swiss library 2.10.03); direct `swe.calc(jd_tt, swe.ECL_NUT, 0)`. Returned index 1 is mean obliquity; index 0 true obliquity; index 3 nutation in obliquity. Verified true − mean = nutation in obliquity numerically. Actual return flags = 0. The installed source defines both long and short precession defaults as SEMOD_PREC_VONDRAK_2011 (libswe/swephexp.h). No overrides or planetary ephemeris files are used. Swiss Vondrák 2011 domain gate ±200,000 Julian years is for mean precession/obliquity, not planetary ephemerides. True/nutation results are retained only within ±10,000 years, with no claim of reliable ancient instantaneous nutation.

Both independent and Swiss values are evaluated at the same JD TT. Annual dates are proleptic Gregorian Jan 1, 00:00 TT; astronomical year 0 = 1 BCE. The Kali Julian date is explicitly Julian, not a Gregorian reinterpretation. It is a nominal calendar anchor, not a measured TT instant. UT/UTC and historical ΔT estimates are not introduced. The comparator uses mean-to-mean; mixing mean and true would add nutation.

| Epoch | Laskar 1986 mean (°) | Swiss mean (°) | Laskar − Swiss (″) |
|---|---:|---:|---:|
| 5000 BCE | 24.165906189 | 24.165939149 | −0.118657 |
| 4000 BCE | 24.102353909 | 24.102555996 | −0.727515 |
| Kali Julian −3101-02-18, nominal 00 TT | 24.029968069 | 24.030231954 | −0.949984 |
| 2000 BCE | 23.923972792 | 23.924238077 | −0.955027 |
| 1000 BCE | 23.814258414 | 23.814476607 | −0.785497 |
| 499 CE | 23.632565991 | 23.632671838 | −0.381049 |
| 1000 CE | 23.568753912 | 23.568819683 | −0.236776 |
| 1500 CE | 23.504232223 | 23.504258858 | −0.095884 |
| 1860 CE | 23.457492941 | 23.457491956 | +0.003545 |
| J2000.0 TT | 23.439291111 | 23.439279444 | +0.042001 |
| 2026 CE | 23.435910446 | 23.435896795 | +0.049144 |
| 2030 CE | 23.435390347 | 23.435376391 | +0.050243 |

Residual = candidate mean minus Swiss mean, in arcseconds. All included points are used for each metric, not just displayed rows. The archive gives bias, MAE, RMSE and max absolute residual including epoch. Grids overlap; counts are not additive.

| Test grid | Compared model | Samples | RMSE (″) | Max absolute (″) |
|---|---|---:|---:|---:|
| 1500–2030 CE annual | Laskar 1986 | 531 | 0.047937 | 0.095884 |
| 5000 BCE–2030 CE annual | Laskar 1986 | 7,030 | 0.689411 | 0.983213 |
| ±10,000 yr every year | Laskar 1986 | 20,001 | 5.734216 | 22.643272 |
| 1500–2030 CE annual | Native fixed 24° | 531 | 1909.937187 | 2032.644993 |
| 1500–2030 CE annual | Native continuous | 531 | 1820.658160 | 1943.299846 |
| ±200,000 yr every 100 yr | La2004 reduced | 4,001 | 282.728777 | 727.705040 |

**Interpretation:** on the specified modern grid the old published physical polynomial is within 0.1″ of Swiss; on 5000 BCE–2030 CE it is within 1″. That is a sampled model agreement result, not a uniform guarantee between sampled times or observed positional accuracy. The long-period reduction's worst difference is about 12.13 arcminutes at J2000−39,900 years. Use it only as exploratory tilt, not high precision. Comparing native 24° to the newer mean at the Kali label gives −108.835″, and +2032.645″ in 2030. These are model residuals, not SS constants to correct.

There is one bracketed 24° crossing between J2000−10,000 and J2000 in each historical model: around 2772 BCE (old polynomial) and 2769 BCE (Swiss). The ~2.9-year model discrepancy and the recurrent nature of tilt demonstrate why a rounded 24° textual parameter is not an independently dated epoch. The bisection is a model demonstration, not a determination of the age of the SS.

## 5. All native SS epochs and physical coverage

The previous exact 11,945-boundary enumeration is retained unchanged. Map post-creation native civil days *nominally* from the inherited Kali origin (JDN 588466, local reference longitude 75.78°), using the native solar-year length CIVIL/MY and then convert the resulting day offset to a Julian-year difference. This is a comparison of calendars/models; no physical observation or ancient TT timestamp is implied.

| Scope | Distinct boundaries |
|---|---:|
| Total native current-kalpa ledger | 11,945 |
| Pre-creation, no physical mapping | 42 |
| At least one physical model in its stated domain | 45 |
| Laskar 1986 domain | 1 |
| La2004 reduced domain | 45 |
| Swiss mean domain | 3 |
| Post-creation outside all physical domains | 11,858 |

Counts for separate models overlap. Supported rows (including future boundaries) and exact native axes are published. All other physical values remain absent. SS's creation, earlier manvantaras and kalpa endpoints lie far beyond published physical support; neither a 10th-degree polynomial nor a fixed 41-kyr cycle should be extended to billions of years. No physical law for that entire interval is certified. A full published La2004 numerical data comparison (rather than the 16-term approximation) is a distinct possible follow-up.

## 6. Reproduction and artifacts

```sh
python -m pip install -r benchmarks/physical-obliquity/requirements.txt
python benchmarks/physical-obliquity/compare_swiss.py
PYTHONPATH=optimized python -m unittest discover -s tests -p 'test_physical_obliquity.py'
python optimized/solver_v4.py --input examples/physical_obliquity_research.json --output /tmp/tilt.json --log-level INFO
```

The external research API is opt-in, with explicit TT or calendar dates and optional `"compare_swiss":true`. It logs each model's domain status, rejects invalid dates and inputs, and returns null outside the permitted domains. Independent evaluation does not require Swiss; optional validation requires the separately installed library. Do not redistribute the Swiss library without complying with its applicable license.

- [COMPARISON_SUMMARY.json](COMPARISON_SUMMARY.json) — complete metric and key-epoch archive
- [HISTORICAL_KEY_EPOCHS.csv](HISTORICAL_KEY_EPOCHS.csv)
- [ANNUAL_1500_2030.csv](ANNUAL_1500_2030.csv) — full annual modern range
- [POLYNOMIAL_CENTURY_GRID.csv](POLYNOMIAL_CENTURY_GRID.csv) — 201 selected century samples of the 20,001-point benchmark
- [LONG_PERIOD_MILLENNIUM_GRID.csv](LONG_PERIOD_MILLENNIUM_GRID.csv) — 401 selected millennial samples of the 4,001-point benchmark
- [SS_NATIVE_SUPPORTED_EPOCHS.csv](SS_NATIVE_SUPPORTED_EPOCHS.csv) — all 45 in-domain native boundary mappings
- [Input JSON](../../examples/physical_obliquity_research.json)

## References and audit status

- [J. Laskar (1986), Secular terms of classical planetary theories using the results of general theory, A&A 157, 59–70](https://ui.adsabs.harvard.edu/abs/1986A%26A...157...59L/abstract). [Readable primary scan](https://relojesdesol.info/files/Astronomy-and-Astrophysics-1986-J-Laskar-Obliquity.pdf), Table 8 (p. 68), §4 and eq. 35 (p. 69). Coefficients and origin verified against scan.
- [Laskar et al. (2004), A long-term numerical solution for the insolation quantities of the Earth, A&A 428, 261–285](https://doi.org/10.1051/0004-6361:20041335). [Readable primary PDF](https://www.whoi.edu/fileserver.do?id=135324&p=148709&pt=2), §8.3 eq. 33, eq. 35, Table 7 (pp. 274–276); all numerical terms verified in table. Reduced solution only.
- [Vondrák, Capitaine & Wallace (2011), New precession expressions, valid for long time intervals, A&A 534 A22](https://doi.org/10.1051/0004-6361/201117274), especially §2.2 (source of underlying La93 solution) and validity. [Readable PDF](https://www.archaeoastronomy.it/Archaeoastronomy%20Program/Vondrak/Vondrak.pdf).
- [Swiss Ephemeris 2.10 programming interface, §2.2.4](https://www.astro.com/swisseph/swephprg.2.10.htm); [model documentation](https://www.astro.com/ftp/swisseph/doc/swisseph.htm); [pyswisseph 2.10.3.2](https://pypi.org/project/pyswisseph/2.10.3.2/). Actual compiled library queried locally, default macros checked in package source.
- SS references and textual audit remain in [OBLIQUITY_HISTORY_V1.md](../ss-accuracy/OBLIQUITY_HISTORY_V1.md).

**Status:** independently implemented published mean-obliquity laws and actual Swiss comparison complete. Historical physical model agreement measured, reduced long-period precision insufficient, direct dated observational certification and unsupported native epochs remain open. Baseline unchanged.
