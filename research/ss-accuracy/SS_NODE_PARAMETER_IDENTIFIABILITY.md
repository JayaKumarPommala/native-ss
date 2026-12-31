# Which SS parameter is responsible? Sensitivity and observed-eclipse checks

**Result: the present data do not identify a unique responsible SS parameter.** A deliberately limited sensitivity test distinguishes the *effects* of source mean Sun, Moon and node phases, but the clock and phase effects are strongly correlated. A common frame-zero rotation is mathematically invisible to the tested relative angles. Neither local sensitivity nor agreement with Swiss establishes which historical quantity is wrong. No parameter was fitted or installed, and no source constant or baseline changed.

## How to infer responsibility

A parameter is identified only if (1) the models use a documented common time scale, physical plane and matching definitions, (2) independent observations constrain the relevant positions and eclipse geometry, (3) competing explanations have measurably different signatures across multiple events, and (4) the conclusion survives held-out observations with stated uncertainties. A small residual after changing one value is not enough: other changes may produce a similar signature.

The source audit follows SS I.29–34 and I.53–58 for mean motion/epoch, [II.56–58 and Burgess's notes](https://indike.org/pramana/in.astro.siddhanta.early.suryasiddhanta~en-burgess.2) for planetary node treatment and lunar latitude, and IV for lunar eclipse geometry. II.56 names the planetary-node corrections; this test does not assume an unverified extra lunar śīghra correction. The source's initial lunar pāta remains 180°, and the node revolution count remains −232,238.

## Local sensitivity experiment

At the 2019 observed flash, and the 2022 and 2026 Swiss-calculated oppositions, small reversible probes were made **only in an isolated test core**: one common longitude-zero rotation, an initial mean-Sun phase perturbation, an initial mean-Moon phase perturbation, an initial mean-node phase perturbation, and a source clock shift. The original jyā/mānda formulas and rates are used. No probe was selected to fit an event and no output of a probe enters the production baseline. These are sensitivities of the implementation, not newly authenticated SS correction rules or independent measurements.

For example, at the 2019 flash, the local derivatives are:

| Probe | Moon−Sun change | Node−Sun change |
|---|---:|---:|
| Common +1° longitude rotation | 0° | 0° |
| Sun mean phase +1° | −1.037° | −1.037° |
| Moon mean phase +1° | +1.080° | 0° |
| Node mean phase +1° | 0° | +1.000° |
| Source clock +1 hour | +0.550° | −0.0448° |

These are derivatives at that instant, not finite one-degree corrections: jyā/mānda nonlinearity means they are local. A common zero rotation cancels **exactly** from both relative angles, so these observables cannot reveal that rotation. This does not mean different ecliptic-plane tilts cancel. In this implementation a node-only phase probe cannot move the Sun–Moon opposition root; it can change lunar latitude and contacts. This is a code dependency, not a proof that the node is physically responsible.

The stacked six-by-five numerical Jacobian has rank 4 at the declared 10⁻⁸ threshold: one near-zero direction corresponds to common longitude rotation. The smallest nonzero singular value is about 0.0000646 versus a largest of 3.125 under **the stated choice of degrees and hours**; its size changes with parameter units and scaling. Three angular finite-difference steps (0.001°, 0.0001°, 0.00001°) give nearly the same small nonzero value. This demonstrates weak local separation for this chosen model and sample, not a confidence interval, a proof of global nonidentifiability, or a physically validated parameter estimate. No complete measurement-error covariance or physical plane-tilt model is supplied.

## Independent observed eclipse checks

**Seville, 21 January 2019.** The [MIDAS paper](https://arxiv.org/abs/1905.04487) reports a lunar impact flash at 04:41:38.09 UT ± 0.01 s and says it occurred about 21 seconds after totality began. The precision is for the flash, not an independently timed U2 contact. Treating the SS nominal clock as UT-like, the source's global totality interval does **not** include the flash; Swiss's modeled interval does. This is an event-state check under that clock assumption, not a fit or a measured node.

**Louisville, Mississippi, 8 November 2022.** [David Teske's report](https://alpo-astronomy.org/content/Eclipse/Reports/2022-11-08/Crater_Timings_Teske.pdf) lists 24 observed crater entries. Under the same nominal-UT assumption, the source totality interval is 09:23:53–10:56:39 UT-like; **20 reported entries** fall within it, including Langrenus at 10:06:55. Nineteen are more than five minutes after the source start and before the source end. In the Swiss modeled totality interval, 10:16:43–11:41:40 UT, none of the 24 entries falls within totality.

A crater-edge entry is **not** first/last lunar-limb contact. The report does not state clock realization, quantified timing uncertainty or a standardized shadow-edge error. Five minutes is a sensitivity filter, not an uncertainty bound. An entry reported well inside a model interval of complete umbral coverage is a strong discrepancy to investigate, but the precise statistical significance and its assignment to a particular parameter are not established.

## Remaining discriminators

To distinguish the competing causes without changing constants, the missing evidence is: a documented transformation between the SS and reference planes and clock; direct same-frame Sun, Moon and node or signed-latitude observations with uncertainties at more than one epoch; and U1–U4 or suitable feature-edge observations reduced with explicit shadow geometry and clock error. Multiple lunar anomalies and both node branches help separate a phase error from an apsis-dependent error. A verified SS/commentary worked example should pass before any model change. Independent eclipses must be held out; Swiss can remain an external reference, not the target to fit.

## Reproduce

```sh
PYTHONPATH=optimized SS_SWISS_EPHE_PATH=/path/to/ephe python benchmarks/ss-node-parameter-identifiability.py --log /tmp/ss-node-id.jsonl --output /tmp/ss-node-id.json
PYTHONPATH=optimized python -m unittest discover -s tests -p 'test_ss_node_parameter_identifiability.py'
```

The [JSON output](SS_NODE_PARAMETER_IDENTIFIABILITY.json) includes all three Jacobians, finite-difference checks, source and Swiss intervals, observation provenance and limitations. Logs record the stages. The measured observations were not used to initialize the SS state; SS constants, the native baseline and production predictions are unchanged.
