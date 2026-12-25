# SS-ACCURACY-07 — single continuous source-accuracy pass

## Scope and outcome

The frozen baseline and archived data are unchanged. All 125 formula groups
are linked to 141 opt-in SS-only operations (78 exact declared arithmetic,
47 declared-input procedures); the three formerly textual-construction-only
groups now have the source-defined procedures below. This is implementation
coverage, **not** a claim that the complete physical machines, every Sanskrit
reading, or observed astronomy have been certified. No fitted constants,
modern ephemerides, or other siddhāntas are used.

| Remaining V6 group | V7 executable source scope | Source limit |
|---|---|---|
| Motion classification | Eight classes based on signed true motion, relative-to-mean speed and motion trend; a separate Parameśvara arc-context predicate | Exact extrema, unspecified low-motion cutoff and observational classification |
| Clocks | Nominal water-clock recipe and explicit sidereal count, clay-marker count; retain clear-day shadow procedure | Actual orifice, fluid flow, sand and release mechanism |
| Armillary | Ring and axis geometry, zodiac parallels, stellar parallels, declared planetary nodes and westward rotation target | Physical drive, missing stellar declinations and unprovided assembly dimensions |

### Motion: II.12–14

Kamalākara's *Sauravāsanā*, commentary on II.12–14, distinguishes the
variation of the retrograde magnitude and the direct motion above and below
mean motion. Let v be signed true daily motion, m positive mean daily
motion, and d the signed trend in v. The executable mapping is:

| Condition | Classification |
|---|---|
| v < 0, d > 0 | Vakrā |
| v < 0, d < 0 | Ativakrā |
| v = 0 at a directional transition | Vikalā |
| 0 < v < m, d < 0 | Mandatarā |
| 0 < v < m, d > 0 | Mandā |
| v = m | Samā |
| v > m, d < 0 | Śīghrā |
| v > m, d > 0 | Śīghratarā (atiśīghrā) |

The sign of d is the opposite of the trend in retrograde magnitude.
When source criteria do not select a unique class, candidates are returned
instead of a made-up threshold. The finite-difference estimator is explicitly
a declared numerical sampling convention, not a certified instantaneous derivative.
Parameśvara's anuvakrā as eastward motion through the prior retrograde arc
is retained separately; his low-motion description has no numerical cutoff.

### Clocks: XIII.19–24, I.11–12

Raṅganātha's Hall print commentary on XIII.23 gives an embedded recipe:
copper 10 pala, height 6 aṅgula, mouth twice height, lower half of a jar,
water capacity 60 pala, gold perforation pin 4 aṅgula and 10/3 māṣa.
These are source native quantities, not SI conversions. The commentator
specifies a nākṣatra ahorātra for 60 immersions; I.11–12 provides the
sidereal nāḍī ladder. For n completed sinks and a supplied fraction f,
elapsed nāḍī = n+f, prāṇa = 360(n+f), sidereal day = (n+f)/60.
Mean civil day conversion uses the SS civil/sidereal revolution ratio;
the received verse's unspecified ahorātra option remains separate.
XIII.21 commentary describes sixty threaded clay markers, one per ghaṭī,
and a sand alternative. Neither a hydraulic flow law nor a sand calibration
is supplied by these sources. No actual water-clock precision is inferred.

### Armillary: XIII.3–18

The commentary's assembly prescription and native radius scale give the
nominal radius 3438/60 = 57.3 aṅgula and circumference 360 aṅgula.
The native jyā/interpolation yields declination parallels; at radius r,
axis offset is r·jyā(δ)/3438 and the circle radius is the enclosed square
root of r² minus offset². Twelve sign boundaries share seven distinct
parallels including the equator. Twenty-eight junction stars and seven
additional catalogue stars use their source polar position conventions.
Other stellar circles, ring projections and planetary node/inclination
inputs are not invented. A westward turn per sixty sidereal nāḍī is the
source target, not an assertion that a working physical drive has been built.

## Reading adjudication: all 204 V6 queue records

| Edition-level decision | Count |
|---|---:|
| GRETIL reading corroborated at every changed site | 81 |
| Archive reading corroborated at every changed site | 30 |
| Extra boundary material removed; normalized agreement | 4 |
| All sites attested, but mixed editions | 27 |
| Competing readings, all sites attested | 20 |
| Competing readings, incomplete attestation | 4 |
| Incomplete evidence | 38 |
| **Total reviewed** | **204** |

115 records have an edition-scoped decision and leave the V6 open queue;
89 stay open. In 162 records every changed site is attested (or the verse
boundary is normalized); 42 have incomplete site evidence. The 47 with
complete site evidence but mixed/competing readings remain open. The 500
archive verse records are preserved, not silently replaced. The 189 prior
normalized agreements and 107 prior corroborated readings are historical
decisions. The two prior numbering corrections were not added twice.

Normalized numbered half-lines are aligned to a contiguous verse grouping
with a unique candidate margin. Exact context-aligned change sites are
recorded with witness digests and locators. OCR approximate matches are
useful for alignment, not sufficient to adjudicate a reading. A change
assembled from competing witnesses is not automatically a complete attested
verse. Related Hall/GRETIL lineages and linked quotations do not constitute
independent manuscript agreement. The edition apparatus was checked but no
explicit whole-half variant was resolved by it. No critical Sanskrit
authentication is certified. This audit is reproducible with the separately
retrieved source extracts and the recorded hashes; full modern digitizations
are not redistributed.

## Sources consulted (Sūrya Siddhānta and its commentaries only)

- [GRETIL, Yano 2020, SS](https://gretil.sub.uni-goettingen.de/gretil/corpustei/transformations/html/sa_sUryasiddhAnta.htm), existing numbered text witness.
- [MUM text, eBhāratī](https://www.ebharatisampat.in/pdfs/ebharati-pdf-1621407056Suryasidhanta-text-only.pdf), received edition witness.
- [Raṅganātha commentary digital print](https://www.sanskrit.nic.in/DigitalBook/S/suryasiddhanta.pdf), existing numbered printed witness.
- [Kamalākara, Sauravāsanā, 1991 printed commentary](https://wilbourhall.org/pdfs/SuryaSiddhanta.pdf), especially II.12–14, new numbered reading witness.
- [Hall printed SS with Raṅganātha commentary, digital transcription](https://vishvasa.github.io/jyotiSham/observation/history/hindu/sUrya-siddhAntaH/sUrya-siddhAntaH_saTIkaH_BI/), especially XIII.3–23; related to the Hall basis of GRETIL.
- Existing Parameśvara, Raṅganātha and Kamalākara commentary excerpts with hashes and locators in the earlier audit.

## Certification gates

Source-derived procedure tests and baseline regressions validate declared
implementation behavior. They do not establish astronomical accuracy
against independent observations, physical clock error, full manuscript
authentication, or textual authority where readings conflict. These
certification gates remain open. See the V7 decision CSV, remaining text
queue, formula-binding audit, and validation log.
