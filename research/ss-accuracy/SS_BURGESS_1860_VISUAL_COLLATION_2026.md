# Burgess 1860: visual collation, lunar node and NASA 2026

## Scope and evidence

The page images of the 1935 Calcutta reprint held in the user's Library were visually checked: printed appendix pp. 339–340, 347–350 (PDF pages 392–393, 400–403), SHA-256 `f765db0ab38947af21e394d2ceac308712d05d571e01b7827128c13656d2d231`. These are images of one reprint, not an independent collation of the 1860 journal printing or a Sanskrit manuscript. Burgess explicitly describes his example as his own arrangement of the rules without bīja. The original publication is available [here](https://upload.wikimedia.org/wikipedia/commons/a/a3/Journal_Of_The_American_Oriental_Society_Vol._6_%28IA_in.ernet.dli.2015.55129%29.pdf#page=173); the [SS IV text and translation](https://indike.org/pramana/in.astro.siddhanta.early.suryasiddhanta.4) and [Raṅganātha II.57](https://indike.org/pramana/in.astro.siddhanta.early.suryasiddhanta!ranganatha.2.57) provide the source context. This is an audit of that interpretation, not a claim that every SS reading is settled.

## Calendar: confirmed inconsistency, not a proven correction

| Page-image reading | Existing SS calendar arithmetic | Interpretation |
|---|---:|---|
| 4,960 elapsed Kali years, 10 months, 14 tithis; ahargaṇa 1,811,981 | Literal 14 gives 1,811,982 | One-day mismatch is present in the printed reprint. |
| Same elapsed year/month, 13 elapsed tithis | 1,811,981 | Reproduces printed day; does not establish whether the source used a different convention or made a mistake. |

At Burgess’s printed Washington mean midnight the source model gives 13 completed **true** tithis but 14 completed **mean** tithis. The older diagnostic used the true count at Washington without establishing the date and meridian relationship; that numerical match is not proof of the input. See [mean and true boundary audit](SS_CALENDAR_AUGUST_2026_AUDIT.md). Neither count is an observation or proof that 14 is a typo. Strict replay stops at the mismatch. Explicit `PRINTED_DAY` replay uses 1,811,981 to examine downstream arithmetic and is conditional. The `.42453` meridian fraction is applied as Burgess's fraction of a sidereal day; it is not an independently certified UTC conversion. No general calendar input or epoch has been changed.

## Inner-duration arithmetic: cause isolated

The scan on p. 348 prints the half-difference of shadow and Moon diameters as 27′55″ and its square as 724. The latter should be **779.3403 square arcminutes**. Replaying the source's 793′48″ relative daily motion with its printed contact latitudes isolates the effect:

| Inner contact | Printed latitude | Printed half-duration (ghaṭī) | Reconstructed with printed 724 | Correct square, same latitude |
|---|---:|---:|---:|---:|
| Immersion | 14′36″ | 1.708333 | 1.708373 | 1.798529 |
| Emergence | 18′13″ | 1.494444 | 1.496814 | 1.598945 |

The printed-square reconstruction agrees within 0.0024 ghaṭī (about 3.5 sidereal seconds); rounding and Burgess's one-pass procedure explain why it is not exact. Correcting the arithmetic increases these same-latitude estimates by roughly 0.09–0.10 ghaṭī per side. This does not by itself give corrected final contacts: the contact latitude must be recomputed and the source's IV.14–15 correction repeated. The existing source calculation does that and returns about 1.8088 and 1.6002 ghaṭī. It was already using the actual squared half-difference, so no formula or constant was changed to force the printed result.

## Node and latitude trace

Conditioned on the printed day, the selected source witness reproduces the appendix's lunar node at Ujjain mean midnight, then Washington mean midnight, then opposition within the stated rounding tolerances. The opposition Moon–node bhujā is 3.4782° against printed 3°29′, interpolated jyā 208.69 against 209, and latitude **−16.389′** against **16′25″ south**. The relevant `Rahu` here is the lunar node, not a planet's separately corrected node. The source's signed lunar latitude is calculated using the declared jyā witness and 270′ scale. These checks support internal reproduction of the appendix; they do not validate the node physically or establish the cause of the 1860 mismatch with observation.

The following are source states at each source-model syzygy, in the model's own longitude reference. They are not NASA node measurements and are not values fitted to NASA:

| 2026 event | Source Moon | Source lunar pāta | Moon − pāta | Source lunar mandocca | Source latitude |
|---|---:|---:|---:|---:|---:|
| Feb 17 solar | 304.465° | 319.384° | 345.081° | 228.279° | −69.525′ |
| Mar 3 lunar | 138.548° | 318.644° | 179.904° | 229.835° | +0.452′ |
| Aug 12 solar | 115.218° | 310.046° | 165.172° | 247.910° | +69.104′ |
| Aug 28 lunar | 310.004° | 309.230° | 0.774° | 249.624° | +3.647′ |

August's source Moon lies near its source node, and its source umbral and lunar diameters at opposition are 79.410′ and 30.851′. The inner-containment threshold is therefore about 24.280′, well above the 3.647′ source latitude. This explains **why this source model returns totality**, but does not uniquely identify whether the phase, node, latitude rule, shadow dimensions, time scale, frame, or their combination accounts for the discrepancy with NASA.

## NASA 2026 comparison

NASA's [2026 catalog](https://eclipse.gsfc.nasa.gov/OH/OH2026.html) provides predictions, not independently measured contacts. The model's Julian-date/UT labels remain nominal; different time scales and eclipse conventions may affect direct contact differences.

| Event | NASA catalog | Source rerun | Result |
|---|---|---|---|
| 17 February solar | Annular | `NOT_EXCLUDED` necessary bound | Bound is not an eclipse classification. |
| 3 March lunar | Total | Total; source inner contacts 10:29:08–12:07:32 nominal | Classification agrees; timings and duration disagree with NASA. |
| 12 August solar | Total | `NOT_EXCLUDED` necessary bound | Bound is not an eclipse classification. |
| 28 August lunar | Partial | Total; source inner contacts 02:33:37–04:11:25 nominal | False totality remains. |

The four NASA-listed eclipses do not by themselves resolve the separate March/September solar false-positive question. The solar necessary bound cannot prove a surface intersection, visibility or eclipse type.

## Reproduction and change boundary

```sh
PYTHONPATH=optimized python benchmarks/ss-burgess-1860-nasa-2026.py \
  --log /tmp/new-burgess-trace.jsonl > /tmp/burgess-replay.json
PYTHONPATH=optimized python -m unittest discover -s tests -p 'test_ss_burgess_1860_replay.py'
```

The JSONL path must be new. The replay now logs the visually verified printed-square arithmetic and the lunar node, true longitude, manda and signed latitude for each 2026 event. The accompanying `SS_BURGESS_1860_NASA_2026_REPLAY.json` contains the full reproducible results. Baseline, Kali epoch and constants were not modified; no Swiss inputs, bīja, NASA-derived initialization or observer site were introduced. The calendar's historical cause and 2026 eclipse discrepancies remain open.
