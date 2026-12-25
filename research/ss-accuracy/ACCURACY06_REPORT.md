# SS-ACCURACY-06 — Single-run source completion audit

## Outcome

The 13 remaining V5 textual groups and all 311 reading issues were reviewed in
one pass. This is an additive source profile, SS_SOURCE_RULES_V6, with 135
operators and 125 mapped formula groups. Ten groups now have additional
declared-input procedures; three (armillary, clocks, motion taxonomy) still
contain genuinely unspecified source details. All 13 have named tests and
source gates. No claim of complete critical authentication is made.

| Scope | V5 | V6 |
| --- | ---: | ---: |
| Exact declared arithmetic | 78 | 78 |
| Declared procedures | 34 | 44 |
| Textually underdetermined constructions | 13 | 3 |
| Total | 125 | 125 |
| Operations | 122 | 135 |

SOURCE_GAP_RESOLUTION_06.csv provides the individual source locus, exact
implementation scope, test and unsolved gate of every formerly partial group.
The V5 formula statements and verse corpus remain archival, not silently
rewritten. The newer per-group fields and active bindings supersede the V5 ones.

## Source readings

In addition to the previous SS and three commentary witnesses:

- [GRETIL, Yano 2020](https://gretil.sub.uni-goettingen.de/gretil/corpustei/transformations/html/sa_sUryasiddhAnta.htm), Hall 1854/C-D 1987 basis; all 500 prior numbered digests reproduced before regrouping.
- [eBharati SS Sanskrit text-only PDF](https://www.ebharatisampat.in/pdfs/ebharati-pdf-1621407056Suryasidhanta-text-only.pdf), numbered Devanagari OCR extract; 1956 indexed lines.
- [Rashtriya Sanskrit Sansthan digital SS with Raṅganātha](https://www.sanskrit.nic.in/DigitalBook/S/suryasiddhanta.pdf), numbered Devanagari print transcription/OCR; 3835 indexed lines.
- [Raṅganātha](https://indike.org/pramana/in.astro.siddhanta.early.suryasiddhanta!ranganatha),
  [Parameśvara](https://indike.org/pramana/in.astro.siddhanta.early.suryasiddhanta!paramesvara),
  and [Kamalākara](https://indike.org/pramana/in.astro.siddhanta.early.suryasiddhanta!kamalakara),
  commentary text from the previous pass, contextual phrase comparison only.
  The portal's verse headings are sometimes shifted; exact prose phrases are
  located in the chapter extract, not reattributed to the portal heading.

The variants are compared at same-chapter, explicit verse-number loci, with
conservative alignment and exact local anchors for each edit. The PDFs are
OCR/print transcriptions, not independent collated manuscripts. The digitization
may contain errors. Exact entire-verse matches and exact local edit support
are distinguished; similarity alone never authenticates a reading.

| Disposition | Count |
| --- | ---: |
| Received GRETIL reading corroborated at entire-verse or all local edit sites | 67 |
| Archive reading corroborated at entire-verse or all local edit sites | 40 |
| Both readings attested; retain alternatives | 3 |
| GRETIL edition-specific reading selected, evidence insufficient to adjudicate | 199 |
| Numbering corrections with reading differences still open | 2 |
| Total | 311 |

GRETIL labels II.34b as III.34b at indexed line 222. Its sequence between II.34a
and II.35a proves the intended grouping; III.34 then contains only its own a,b.
The V6 derived digests reflect this; the earlier witness labels and archive
readings are preserved. The two underlying variant reviews remain open.
There are **204 open edition-level reading records**, including 3 competing
readings and both corrected numbering records. The prior 189 normalized
agreements are unchanged, and all 500 verse records now carry a V6 disposition.
There is no manuscript-critical certification of the entire text.

VERSE_ADJUDICATION_06.csv records actual normalized edit spans, witness locators,
hashes, and supports per site. TEXT_REVIEW_QUEUE_06.csv contains the residual
queue. TEXT_ADJUDICATION_SUMMARY_06.json contains extract hashes and counts.
The short spans and the exact numbered source URLs enable targeted review
without redistributing the modern editorial apparatus or whole digitizations.
To reproduce, use numbered web extracts (L<number>: text, with original line
numbering) as inputs to accuracy06_text_adjudicate.py in order GRETIL, eBharati,
Rashtriya Sanskrit Sansthan, optional commentary directory as used in V5.

## Precision-specific work

- XI.6–15,19: fixed-bhukti local signed equality model, using exact rational
  jyā interpolation and inverse-jyā segments. Partition time at every
  forward-table knot and every induced inverse-table knot. On each segment
  both declinations are affine; solve both signed equality equations exactly.
  Retain simultaneous, tangent and interval equalities and explicit ayana
  screens. Separate literal half/full arc adjustment uses bounded numerical
  iteration with observable residuals; neither approach certifies all roots of
  the nonlinear time-varying planetary engine. Near-sum/near-equator windows
  are caller choices, not numerical constants attributed to the text.
- XIII.3–15: scale-declared ring arrangement and radii (enclosing radicals),
  source degree divisions, equal-projection axis, ecliptic and horizon.
  Unspecified sphere mechanics and unprovided circle coordinates stay unknown.
- XIII.16–24: source water clock count and exact prāṇa mapping; III.37–39
  existing shadow hour-angle procedure reused only for a declared clear day
  and complete geometry. No invented hydraulic calibration.
- VII.15–17: 5-hasta staff, 1 buried, 24 aṅgula per hasta, shadow reversal for
  mirrors and scaled two-rod sight lines (Raṅganātha). The sight tips coincide
  only when their calculated coordinates agree.
- VII.18–24: contact and division vs half-sum diameters, ray conjunction and
  one-degree alternatives. Aṇu is a small disc, not merely a faint disc.
  Observational conditions are explicit rather than computed from modern
  brightness models; ambiguous classifications remain candidates.
- IX.2–4,6–8: slow direct Mercury/Venus classified separately by commentary
  relative-speed rationale; no unsupported numerical kālāṃśa threshold.
- IX.12–18: fixed-star thresholds and six exception names; the commentary
  limits its statement with the phrase aṣṭākṣamāyām. The context must be
  explicitly established; no assumed translation into modern latitude.
- VI.13,23; VIII.13,16–21: received and commentary alternative predicates,
  observer horizon context, star group candidate selection and tie handling.
  No numerical visibility or photometric claim.
- II.12–14: eight motion-class names and exact ratios; class cutoffs absent.

## Validation and publication

The frozen baseline and data trees remain unchanged. Only SS sources and
commentaries were used; no new external ephemeris, other siddhānta, fitted
constants or performance changes. See VALIDATION_06.log for full engine
baseline parity and fresh source tests. The static reader preserves archival
Sanskrit display and surfaces edition-specific V6 decisions without replacing
the archival text. Full critical Sanskrit and physical astronomical accuracy
still need independent adjudication; these are not implied by passing tests.
