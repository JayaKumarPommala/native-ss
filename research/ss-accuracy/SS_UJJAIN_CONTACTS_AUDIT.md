# Ujjain eclipse contacts and frame trace

**Result: contact calculations were compared, but the clock, physical reference frame, lunar latitude and actual visibility remain unresolved.** No source-authorized change has been established, so no SS constant, epoch or baseline was adjusted. This audit uses the **native SS baseline** as well as the previously recorded Swiss-initialized experimental result; those must not be confused.

## Source and clock

Sūrya Siddhānta [I.60–67](https://vishvasa.github.io/jyotiSham/observation/history/hindu/sUrya-siddhAntaH/sarva-prastutiH/01/) and Burgess's commentary use a central meridian and a longitude/time correction; [IV.10–17](https://www.swaveda.com/texts/surya-siddhanta/4/) gives lunar shadow extent and contact-duration rules. The source longitude for Ujjain differs from the adopted observatory coordinate by only 0.28 seconds of local mean solar time. This validates the chosen longitude arithmetic, not the UT/TT interpretation of the historical Kali epoch. The source JD is treated as UT-like for comparison; this remains an assumption. The same numerical JD treated as TT and UT gives different ancient instants, as documented in [the prior trace](SS_SWISS_KALI_INIT_TRACE.md); its 21.82-hour Swiss ΔT is a model estimate, not a measured time error.

## Like-for-like contact comparison

The following values compare the existing native SS source contact rules with Swiss, not the failed Swiss-initialized experiment. They are model calculations; Swiss is not a direct observational record. Signed differences are SS minus Swiss. UT-like and UT are treated as comparable only for this diagnostic. The Swiss-initialized experimental core found **no umbral contact** in the March 2026 target window and **no local solar contact** in the August 2027 target window, so no contact residual can honestly be computed for that experiment.

**3 March 2026 lunar eclipse:** both columns are global geocentric umbral contact instants; they are not necessarily visible at Ujjain.

| Contact | SS, UT-like | Swiss, UT | Difference |
|---|---|---|---:|
| U1 | 09:26:18 | 09:50:05 | −23.78 min |
| U2 | 10:29:08 | 11:04:32 | −35.40 min |
| U3 | 12:07:31 | 12:02:51 | +4.67 min |
| U4 | 13:10:21 | 13:17:17 | −6.94 min |

The contact differences are not a uniform shift. That does not by itself establish which physical or textual model term is responsible. Swiss predicts local moonrise at Ujjain at 13:03:08 UT (18:33:08 IST); only a partial portion of its modeled global total eclipse follows local moonrise. The source contact stream can be calculated while its local drawing projection is `UNKNOWN`, because its middle is below the source geometric horizon. This does not certify source visibility at any contact.

**2 August 2027 solar eclipse:** source local V-rule contact candidates and Swiss local contacts at the same Ujjain site.

| Contact | SS candidate, UT-like | Swiss local, UT | Difference |
|---|---|---|---:|
| C1 | 11:10:54 | 10:21:12 | +49.69 min |
| C4 | 13:04:51 | 11:50:00 | +74.85 min |

The native SS algorithm reports a partial candidate but explicitly leaves actual visibility `UNKNOWN`. These times do not prove a local visible eclipse. Swiss predicts a partial solar eclipse at Ujjain; NASA independently predicts a total eclipse globally on 2 August 2027 ([NASA](https://eclipse.gsfc.nasa.gov/OH/OH2027.html)). A global type and a local partial type are not contradictory. The 2027 Swiss values are predictions, not observed future events.

## Same-time horizon diagnostic

At the Swiss-model moonrise instant in 2026, evaluated at 23.1764° N, 75.7655° E, assumed elevation 0 m:

| Quantity | Native SS | Swiss geocentric |
|---|---:|---:|
| Moon center geometric altitude | +5.323° | +0.602° |
| Moon declination | +21.257° | +6.015° |
| Hour angle | −93.340° | −91.927° |

These are geocentric center quantities at the same **assumed** UT-like instant, without a refraction correction. Swiss's **topocentric apparent** moonrise altitude is different and is not used in the table. The declination discrepancy is substantial, but the source and Swiss use different Sun–Moon states, ecliptic planes and precession/ayana conventions. It cannot be attributed uniquely to a clock bug or an SS formula without separating those inputs. The source's J2000 mixed-plane sensitivity from the earlier investigation remains invalid for inference.

## Evidence and limits

The new audit compares matching contact labels instead of comparing a geocentric phase root with a local maximum. During its development an adapter bug parsing fractional JD strings was found and fixed; a regression test checks fraction parsing and time-difference signs. This was a **new audit adapter issue**, not a demonstrated bug in the SS engine. The source local visibility, frame certification and lunar latitude discrepancy remain open. The reference model's file-backed positions are not independent measurements, and local horizon near moonrise is sensitive to refraction, actual elevation and terrain.

The [machine-readable result](SS_UJJAIN_CONTACTS_AUDIT.json) records each contact and the same-time horizon diagnostic. Reproduce with Swiss files documented in [the Ujjain report](SS_UJJAIN_ECLIPSE_VALIDATION.md):

```sh
PYTHONPATH=optimized SS_SWISS_EPHE_PATH=/path/to/ephe python benchmarks/ss-ujjain-contacts-audit.py --log /tmp/ss-contacts.jsonl --output /tmp/ss-contacts.json
PYTHONPATH=optimized python -m unittest discover -s tests -p 'test_ss_ujjain*.py'
```

Structured diagnostics log each comparison and propagate failures; the test does not certify the SS-to-UT conversion. A physical visibility calculation, independent source-plane authentication, additional dated observations, and a full holdout eclipse search remain necessary.
