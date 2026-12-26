# Static Sūrya Siddhānta sector clock

[Open the GitHub Pages sector clock](https://jayakumarpommala.github.io/native-ss/sector-clock.html).

The static HTML/CSS/JavaScript page is a client-side projection of the native
SS source arithmetic. It preserves the native epoch, revolution counts, mean
phases and the named jyā witnesses; no fitted constants, modern ephemeris, or
changes to the baseline/data trees are involved. It includes UTC time
stepping, the 1500–2030 CE timeline, source star projection, graha-kakṣā,
manda/śīghra/vikṣepa traces and JSON import/export. The three shell radii are
normalized angular visualization radii, not physical distances.

The default chart and search are synthetic model-only examples.
The browser uses conservative interval screening for geocentric longitude,
relative longitude, ecliptic latitude and fixed obliquity. It is not the full
Python sector-clock strategy or rational replay. Searching is bounded by
300,000 evaluated intervals; unfinished searches explicitly report a partial
result, and boundary-only intervals are not certified. UTC labels are rounded
to whole seconds; the exported native-day endpoints retain their precision.
Astronomical-year ranges are proleptic Gregorian; other calendar/zone and
constraint types require the existing Python workflow. Source star
reconstruction is conditional, and matching model output is not independent
observational certification.

## Regenerate and test

From repository root:

```sh
PYTHONPATH=optimized python site/generate_sector_data.py
node site/test_sector_clock.mjs
python site/build.py --output _site
```

The recorded source snapshot is the geometry audit commit
`bc4a07ccc34420074b2521909aa61ebda2fb75a5`. Revalidate when changing the
underlying source. The committed 32 fixture cases test both witnesses, both
ayana signs and eight native epochs, including signed fractional civil days.
896 angular assertions pass with maximum absolute discrepancy
2.2737367544323206e-13 degrees. The synthetic four-constraint search recovers
a single confirmed model window within 1500–2030 CE (6,139 evaluated cells).
Tests also cover no-match, incomplete budgets, cancellation, unsupported
constraints and leap dates. The existing Pages build continues to render
all fourteen chapters.

If opening locally without a complete build, open `site/sector-clock.html`
alongside its four JS/CSS resources. The chapter-reader link requires the
generated site. No backend, remote ephemeris, or external runtime library is
required for the clock's calculations.

See [geometry audit](../research/ss-accuracy/GEOMETRY_FRAME_AUDIT_V1.md) and
[native epoch audit](../research/ss-accuracy/NATIVE_EPOCH_AUDIT_V1.md) for
textual source evidence.
