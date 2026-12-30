# Reverse lunar manda and radius checks against NASA's 2026 eclipse predictions

## Result

The SS lunar manda inverse is **not unique** in the four reference comparisons. At each eclipse instant the existing selected jyā-manda equation gives two lunar apsis candidates that reproduce a NASA-conditioned lunar longitude in the declared reference plane. The candidate offsets from the current source apsis differ between dates. This does not derive a physical apsis, prove an omitted rule, or resolve the alternating Sun–Moon phase errors. No candidate was applied to the source model and no constant was adjusted.

The radius reverse check also remains conditionally inconsistent: treating NASA equatorial lunar horizontal parallax as comparable to the source's linearized *sūcī* Earth-radius proxy, the parallax implied by NASA's Moon radius and the fixed SS 480/1600 ratio falls **5.15′–5.48′ below** NASA's printed parallax for the four events. The printed-angle rounding alone is much too small to bridge that gap. The quantities are not exactly the same observable, however, and this calculation does not quantify all geometric or model differences. It is not proof of an implementation bug.

NASA's figures are **calculated predictions**, not measured observations. NASA uses shared lunar-size conventions across events, so the four rows are not independent measurements. The source March state was previously initialized from NASA's predicted geocentric geometry. No observer site, external ephemeris software, source constant, epoch or baseline implementation was changed.

## 1. Reverse the existing SS manda equation

SS II.29–45 gives the selected manda process; II.43 gives a single manda correction for the Sun and Moon. The source core's selected jyā witness and its existing Sun and Moon means, apsides and revolution rates are retained. To compare coordinate changes, NASA's printed geocentric right ascension and declination are mapped into the declared SS plane, and one common longitude origin is removed using the **March Sun**. The same common origin applies to the Moon; it is a reference-coordinate alignment, not a new SS constant.

At each NASA-predicted greatest-eclipse instant, subtract the source mean Moon from the reference-aligned NASA Moon. The result is the **reference-conditioned lunar manda** that would be needed at that instant if the source mean and the coordinate mapping were held fixed. Invert the existing selected SS manda equation independently in its quadrants; replay each candidate to verify the equation. The resulting hypothetical candidate offsets from the current source apsis are:

| 2026 event | Current source lunar manda | NASA-conditioned manda | Candidate apsis minus source apsis |
|---|---:|---:|---|
| Feb 17 solar | −4.98385° | −4.80950° | −26.50° or +8.73° |
| Mar 3 lunar | +5.01384° | +5.01384° | −12.65° or 0.00° |
| Aug 12 solar | +3.48423° | +4.29456° | −78.15° or −14.69° |
| Aug 28 lunar | −4.58367° | −4.34999° | −55.29° or +5.78° |

Within the selected source equation, the two branches arise because a given non-extreme manda correction occurs at two anomaly quadrants. Even the March row has two mathematical candidates; the 0° result is expected because the source state was initialized using that reference. The reported offsets are **not** values to install as *bījas*, observed lunar apsides, or derived lunar rotations. The source means and NASA mapping are held fixed only for the inverse thought experiment. Other mean-motion, solar, time or frame differences can change the conditioned target.

The four sets do not share one exact candidate offset in this numerical model. This rules out a single exact constant apsis shift as a way to reproduce these four *conditioned* instants under the stated reference mapping, not all possible source interpretations or solutions within real model uncertainty. NASA's published solar and lunar prediction tables use different issue dates and time-scale assumptions; their coordinates and printed times have finite precision.

## 2. Reverse the radius and parallax scaling

SS IV.1–5 uses a mean lunar diameter of 480 yojanas and the 1600-yojana Earth diameter, giving the source ratio 0.3. When the same source lunar true/mean motion multiplier is used for the lunar disk and *sūcī* Earth-radius proxy, the source equations imply `Earth-radius proxy = Moon angular radius / 0.3`. The table tests NASA's predicted geocentric Moon radius against its equatorial lunar horizontal parallax under the **explicit approximate equivalence** between the NASA parallax angle and the SS linearized proxy.

| 2026 event | NASA predicted HP − HP implied by NASA radius and SS ratio | Range from printed 0.1″ rounding only |
|---|---:|---:|
| Feb 17 | +5.2333′ | +5.2297′ to +5.2369′ |
| Mar 3 | +5.2561′ | +5.2525′ to +5.2597′ |
| Aug 12 | +5.4794′ | +5.4758′ to +5.4831′ |
| Aug 28 | +5.1539′ | +5.1503′ to +5.1575′ |

The intervals propagate only ±0.05″ rounding of each printed NASA angle. They are **not uncertainty bounds** on the ephemeris, source rules, Earth shape, plane, lunar limb, or historical text. The proxy non-equivalence is a real limit, not eliminated by the rounding calculation. The result establishes a structural incompatibility only if those two differently defined quantities are provisionally equated.

NASA's solar tables explicitly print a lunar-radius convention near 0.2725 in Earth-radius units; NASA's angular semidiameter/parallax ratios across the figures inherit shared model assumptions. Burgess independently discusses the source's 0.3 ratio in his historical commentary. Neither fact authorizes changing the SS source constant, and no such change was made.

## 3. Limits and remaining work

* The inverse apsis branches depend on the chosen NASA coordinate plane, March common origin and the source mean Moon. They are conditional mathematical solutions, not authenticated commentator instructions or an independent Kali-epoch derivation.
* Source pāta remains a separate dependency of lunar latitude and shadow intersection; changing only pāta does not shift the current source Sun–Moon longitude opposition root. March shadow-size and NASA Danjon convention differences are documented in `NASA_SHADOW_CONVENTION_AUDIT_2026.md`.
* The sign-alternating phase residual is still present. Two-source Sun/Moon changes, different time/frame conventions, and the lack of independently measured simultaneous Sun/Moon geocentric values prevent uniquely identifying a missing manda term from these four NASA model snapshots.
* The quadrant inverse reports solutions of the selected jyā witness, with source-domain edge cases checked. It does not certify other textual readings or physical astronomy. Electronic SS texts and historical commentaries are referenced; no fresh manuscript authentication is claimed.

## Reproduction and sources

```sh
PYTHONPATH=optimized python benchmarks/ss-nasa-inverse-manda-2026.py --debug
PYTHONPATH=optimized python -m unittest discover -s tests -p 'test_nasa*.py'
```

Results: `NASA_INVERSE_MANDA_TRACE_2026.json`; input provenance: `NASA_GEOCENTRIC_ECLIPSES_2026.json`; logger: `ss.audit.inverse_manda_2026`.

1. [SS II.29–45 and Burgess translation](https://indike.org/pramana/in.astro.siddhanta.early.suryasiddhanta.2); [SS IV and Burgess notes](https://vishvasa.github.io/jyotiSham/observation/history/hindu/sUrya-siddhAntaH/sarva-prastutiH/04/); [Raṅganātha on IV.1–2](https://indike.org/pramana/in.astro.siddhanta.early.suryasiddhanta!ranganatha.4.1).
2. [NASA February solar geocentric prediction](https://eclipse.gsfc.nasa.gov/SEbeselm/SEbeselm2001/SE2026Feb17Abeselm.html) and [August solar geocentric prediction](https://eclipse.gsfc.nasa.gov/SEbeselm/SEbeselm2001/SE2026Aug12Tbeselm.html). Eclipse Predictions by Fred Espenak, NASA's GSFC.
3. [NASA March lunar eclipse prediction](https://eclipse.gsfc.nasa.gov/LEplot/LEplot2001/LE2026Mar03T.pdf) and [August lunar eclipse prediction](https://eclipse.gsfc.nasa.gov/LEplot/LEplot2001/LE2026Aug28P.pdf).
