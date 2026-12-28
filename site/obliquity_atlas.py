"""Render person-specific obliquity pages from committed evidence, not new fits.

The atlas keeps source claims, modern comparison and our derivations separate.
All numeric benchmarks are read from the existing research archives.
"""
import csv
import json
from html import escape

GROUP = "Obliquity"
SS = "https://vishvasa.github.io/jyotiSham/observation/history/hindu/sUrya-siddhAntaH/sarva-prastutiH/"
KERALA = "https://articles.adsabs.harvard.edu/pdf/1998BASI...26...11R"

# Each person has their own topic, even if their numerical value shares a
# transmission/observation family. No shared value is counted twice.
PROFILES = (
    ("aryabhata", "Āryabhaṭa", "499 CE · text epoch", "ARYABHATA",
     "Āryabhaṭīya, Gītikāpāda 8: the ecliptic's maximum declination is 24°, and lunar orbital inclination is 4.5°. The separate orbital inclinations complement the geometric treatment of the celestial circles in Golapāda.",
     "Ideal two-plane calculation: 24° + 4.5° = 28.5° and 24° − 4.5° = 19.5°. These are calculated lunar declination envelopes, not dated observations.",
     ["D_major = ε + i = 28.5°", "D_minor = ε − i = 19.5°"], []),
    ("varahamihira", "Varāhamihira", "6th century CE", None,
     "Bṛhat Saṃhitā III.1–3 describes the discrepancy between older solstitial nakṣatra locations (middle of Āśleṣā / beginning of Dhaniṣṭhā) and contemporary solstitial signs. It proposes checking the turning points by horizon marks or gnomon shadows. Pañcasiddhāntikā discusses terrestrial equilibrium by analogy.",
     "A solstitial longitude shift constrains the equinoctial/seasonal reference, not the maximum declination. The independent signed-shadow equation can be applied only if actual extrema are provided.",
     ["ε = (z_S − z_N) / 2"], [("Bṛhat Saṃhitā III.1 (Sanskrit)", "https://www.wisdomlib.org/hinduism/book/brihat-samhita-sanskrit/d/doc1218193.html"),
        ("Bṛhat Saṃhitā III, course of the Sun (translation)", "https://sourcelibrary.org/book/brihat-samhita-the-great-compilation-varahamihira/chapter/4-chapter-3-the-transit-of-the-sun"),
        ("Pañcasiddhāntikā XIII.1–4, Thibaut edition", "https://www.wilbourhall.org/pdfs/pancha_dli.pdf")]),
    ("brahmagupta", "Brahmagupta", "628 CE · globe and instruments", None,
     "Brāhmasphuṭasiddhānta XXI describes the globe and the inclined circles. Al-Bīrūnī separately attributes terrestrial attraction and retention to Brahmagupta. The reported wording remains an indirect witness.",
     "The plumb line on a graduated arc gives a local vertical. With signed solar zenith distances at the two solstices, the common angular zero error cancels.",
     ["ε = (z_S − z_N) / 2"], [("Chapter XXI, OCR transcription", "https://ganita.souravkulkarni.com/brahmasphutasiddhanta/content/chapter_21.html"),
     ("Al-Bīrūnī, India I, chapter XXVI", "https://www.columbia.edu/cu/lweb/digital/collections/cul/texts/ldpd_5949073_001/pages/ldpd_5949073_001_00000328.html"),
     ("SaKHYa on Brahmagupta’s instruments, pp. 3–4", "https://sciamvs.org/files/SCIAMVS_15_003-055_SaKHYa.pdf")]),
    ("bhaskara", "Bhāskara II", "12th century CE", None,
     "Siddhāntaśiromaṇi, Golādhyāya, Bhuvanakośa 6, describes Earth's attractive power (ākṛṣṭi śakti) acting on heavy objects. This is relevant to terrestrial attraction, distinct from a quantified torque on Earth's spin axis.",
     "Earth's tilt is the angle between the spin and orbital-pole vectors. A physical time derivative also requires the evolution of those vectors, including coupling parameters not supplied by this passage.",
     ["ε = acos(s · n)", "dε/dt = −(ṡ · n + s · ṅ) / sin ε"], [("Bhuvanakośa 6, Sanskrit", "https://indike.org/pramana/in.astro.siddhanta.early.siddhantasiromani*caturvedi1981.26.6")]),
    ("mahendra", "Mahendra Sūri", "1370 CE · Śaka 1292", "MAHENDRA",
     "Yantrarāja presents astronomical tables and astrolabe construction in Sanskrit. The 23°35′ table value belongs to the transmitted instrument tradition, not a securely dated fresh measurement by its author.",
     "The table parameter equals 84,900 arcseconds. Compare it with Swiss mean obliquity at the text's nominal epoch only; do not use it as an observation anchor.",
     ["23°35′ = 23 + 35/60 degrees"], []),
    ("malayendu", "Malayendu Sūri", "Yantrarāja commentary", "MAHENDRA",
     "Malayendu's commentary supplements the astrolabe's declination and shadow tables. The 23°35′ maximum is also found in the table tradition engraved on a later Sanskrit instrument.",
     "The declination table can be reproduced geometrically from the adopted maximum. The result is a calculated table, not independently measured declination.",
     ["sin δ = sin λ · sin(23°35′)"], []),
    ("paramesvara", "Parameśvara", "14th–15th centuries", "PARAMESVARA",
     "Vivaraṇa on SS III.11 gives positive ayana of 14° at Kali 4533; this is a longitude correction, not a measurement of the Earth's tilt. His observational research and treatment of inclined planetary circles are relevant, but the reviewed eclipse observations cannot be recast as solstice-shadow observations.",
     "Signed shadows determine zenith distance and, with a latitude or a paired solstice, the solar declination/obliquity. No historical tilt is inferred from the 14° ayana value.",
     ["z = atan2(s, g)", "ε = (z_S − z_N) / 2"], [("Kerala planetary model study, BASI 26 (1998)", KERALA)]),
    ("ulugh-beg", "Ulugh Beg", "Samarkand observatory · nominal 1438 CE", "SAMARKAND",
     "The reported 23°30′17″ result of the Samarkand astronomical programme is attested in later Sanskrit astronomical works. Kaye's chronological table uses 1438; his text gives 1436 as the completion of the tables, not an observation day.",
     "This is the first of the two reported-result anchors used in the independent historical secant. The original observing log and exact date remain unverified.",
     ["ε₁ = 23°30′17″ = 84,617″"], []),
    ("qushji", "ʿAlī al-Qūshjī", "15th century CE · transmission", "SAMARKAND",
     "Hayatagantha, a Sanskrit rendering of an astronomical work attributed to al-Qūshjī, reports 23°30′17″. The critical edition of Bhūdhara's work traces the same result to the Samarkand observational tradition. Its direct route to Bhūdhara is uncertain.",
     "The value is assigned to the same ULUGH_BEG_QUSHJI evidence family. It is not an additional observation or a distinct fitted parameter.",
     ["ε = 84,617″ = 23.504722222…°"], []),
    ("nilakantha", "Nīlakaṇṭha Somayājī", "1501 CE · Tantrasaṅgraha", "NILAKANTHA",
     "Tantrasaṅgraha revised the equation of centre for Mercury and Venus and unified planetary latitude/projection treatments. These were influential corrections to planetary geometry. The solar declination formula in chapter II nevertheless retains sin 24°.",
     "The derived relation explicitly distinguishes solar declination from planetary latitude: rotate a celestial direction from the ecliptic to the equator. It gives the general independent inverse when latitude, longitude and declination are independently known.",
     ["sin δ = sin β cos ε + cos β sin λ sin ε", "For the Sun (β = 0): sin δ = sin λ sin 24°"], []),
    ("ganesa", "Gaṇeśa Daivajña", "1520 CE · Grahalāghava epoch", None,
     "Grahalāghava supplied influential planetary mean-motion parameters and gave rise to the Gaṇeśa-pakṣa school. This is another plausible candidate when discussing accepted astronomical revisions around 1500.",
     "No time-variable obliquity parameter attributable to Gaṇeśa has been authenticated in the current review. Do not infer a tilt change from improved mean planetary motion.",
     [], [("Study of planetary mean motions in the 1520 Grahalāghava", "https://journals.sagepub.com/doi/abs/10.1177/00218286241241812")]),
    ("jyeshthadeva", "Jyeṣṭhadeva", "c. 1550 CE · Yuktibhāṣā", None,
     "Yuktibhāṣā elaborates the Kerala-school method of projecting an inclined planetary orbit onto the ecliptic, as described in the comparative BASI study. Its geometry is relevant to coordinate conversion rather than an Earth-pole torque law.",
     "A common rotation preserves angular separations between all ecliptic directions. Therefore independent equatorial observations or a physical Earth-pole model are required to identify ε, even with complete ecliptic planetary alignment information.",
     ["(Rε u) · (Rε v) = u · v"], [("Kerala planetary model study, BASI 26 (1998), pp. 11–30", KERALA)]),
    ("bhudhara", "Bhūdhara", "1572 CE · SS commentator; later quadrant treatise", "BHUDHARA",
     "Sūryasiddhāntavivaraṇa dates to 1572. The distinct Turyayantraprakāśa 5.9 differentiates the 24° of the ancients (pūrva) and 23°30′17″ of contemporary astronomers (ādhunika); 5.5–8 prescribes the 55-unit cosine line on a radius-60 sine quadrant.",
     "The rounded 55-unit line can be reproduced from the adopted obliquity but is not a third independent measurement. The value 23°30′17″ shares the Samarkand evidence family; the treatise itself does not give an authenticated observation day.",
     ["R = 60; t = R cos ε", "ε = acos(55/60) (rounded construction only)"], []),
    ("ranganatha", "Raṅganātha", "1603 CE · SS commentary", "SS_NATIVE",
     "His commentary on SS III explains signed shadow directions, solstitial turning points and the search for latitude or declination; on XII.68 it explains the circumference fraction that produces a 24° angular arc.",
     "The native geometrical check 360°/15 = 24° is independent of the jyā-table interpolation, but is not an independent dated observation. His discussion of differences in planetary motion with time does not specify an obliquity drift coefficient.",
     ["360° / 15 = 24°", "z = atan2(s, g)"], [("SS I and commentaries", SS+"01/"),("SS III and commentaries", SS+"03/"),("SS XII and commentaries", SS+"12/")]),
    ("sankara-variya", "Śaṅkara Vāriyar", "Kerala · Yukti-dīpikā", None,
     "The commentary on Tantrasaṅgraha describes objects on all sides of the globe as held toward its centre. It relates spherical shape to weight distributed equally in every direction.",
     "A centre-directed pull has zero moment about that centre for any positive magnitude. The passage leaves the strength and the effect of external bodies undetermined.",
     ["r × (−k r) = 0"], [("Yukti-dīpikā excerpt, printed pp. 39–40", "https://www.ms.uky.edu/~sohum/ma330/files/chennai_talks/Tantrasangraha%20%20-%20Ramasubramanian_Sriram%20%282011%29.pdf#page=87")]),
    ("kamalakara", "Kamalākara", "17th century CE · SS commentary", None,
     "Sauravāsanā discusses the maximum declination observationally and treats ayana corrections and their signs. His remarks on fixed revolution counts within a kalpa differ from a general claim of time-varying counts.",
     "Retain the distinction: ayana shifts solar longitude/seasonal reference, whereas ε specifies the angular separation of the poles. Signed meridian shadows can estimate ε if actual recorded measurements exist.",
     ["sin δ = sin(λ + ayana) sin ε", "Changing λ does not change the maximum |δ| = ε"], [("SS I.8–9 with commentary",SS+"01/"),("SS III.10–17 with commentary", SS+"03/"),("Sauravāsanā print", "https://wilbourhall.org/pdfs/SuryaSiddhanta.pdf")]),
    ("manirama", "Maṇirāma", "1644 CE · instrument evidence", "MANIRAMA",
     "A dated astrolabe made for Maṇirāma preserves the 23°35′ declination table associated with the Yantrarāja/Malayendu tradition. This page concerns evidence from the instrument, not an attribution of a new observation to its owner.",
     "Its value is a retention of the earlier table parameter. It is not used as an independent historical observation or as a validation point.",
     ["23°35′ = 84,900″"], []),
    ("jagannatha", "Jagannātha Samrāṭ", "Śaka 1651 · 1729–30 CE", "JAGANNATHA",
     "A reported instrument-based maximum declination of 23°28′ was found at Indraprastha, with recorded latitude 28°39′ N, using a meridian wall with double quadrants. The record is corroborated across the published accounts. The exact day, raw altitudes, instrument errors and original manuscript folio are outstanding.",
     "The second anchor is 84,480 arcseconds. With the first anchor (84,617″, nominal 1438), the derived change is −137″ across 291 nominal years. The observed value is recorded at arcminute resolution, not independently certified to arcseconds.",
     ["ε₂ = 23°28′ = 84,480″", "Δε = 84,480″ − 84,617″ = −137″"], []),
    ("jai-singh", "Sawāī Jai Singh II", "c. 1735 CE · updated tables", "JAI_TABLES",
     "The updated Zīj-i Muḥammad Shāhī tables recomputed obliquity-dependent quantities using 23°28′ and the observatory latitude. This corroborates the adoption of Jagannātha's Delhi result, not a second observation.",
     "Independent reconstruction must use the Delhi result only once. The table reference epoch is not the epoch or time of the actual measured maximum declination.",
     ["ε_adopted = 23°28′ = 84,480″"], []),
)

ITEMS = [("obliquity", "Overview & chronology"), ("obliquity-ss", "Sūrya Siddhānta — native"), ("obliquity-ss-inverse", "SS-only inverse algorithms"),
         ("obliquity-instant-speed", "Instantaneous lunar speed"),
         ("obliquity-lunar-velocity", "Radial and transverse motion"),
         ("obliquity-karna-motion", "Lunar distance and speed"),
         ("obliquity-joint-apsis", "Apogee angle and distance"),
         ("obliquity-mandocca", "Moving lunar apogee"),
         ("obliquity-lunar-turns", "Two lunar rotations"),
         ("obliquity-lunar-reflection", "Lunar epicycle test"),
         ("obliquity-lunar-inverse", "Lunar reverse engineering"),
         ("obliquity-lunar-coupling", "Sun–Moon coupling"),
         ("obliquity-manda-karna", "Parameśvara’s manda-karṇa"),
         ("obliquity-lunar-reverse", "Evection error analysis"),
         ("obliquity-lunar-amplitudes", "Lunar amplitudes"),
         ("obliquity-lunar-axes", "Evection & lunar inclination"),
         ("obliquity-lunar", "Lunar orbit & tithi"),
         ("obliquity-kapala", "Gold pin & water clock"),
         ("obliquity-instruments", "Laṅkā & instruments"),
         ("obliquity-ss-inference", "SS motion, force & tilt"),
         ("obliquity-attraction", "Earth’s pull & planetary motion"),
         ("obliquity-dynamics", "Gravity, torque & tilt"),
         ("obliquity-gati", "Motion & orbital inclination")]
ITEMS += [("obliquity-"+p[0], p[1]) for p in PROFILES]
ITEMS += [("obliquity-derived", "Derived historical law & Swiss"), ("obliquity-laskar", "Jacques Laskar — external models"),
          ("obliquity-evidence", "Evidence & outstanding work")]


def dms(deg, decimals=2):
    # Round total arcseconds before splitting, so 60 seconds carries normally.
    sign = "−" if deg < 0 else ""
    scale = 10**decimals
    total = round(abs(deg)*3600*scale)
    d, rem = divmod(total, 3600*scale)
    m, s = divmod(rem, 60*scale)
    return f"{sign}{d}°{m:02d}′{s/scale:0{3+decimals if decimals else 2}.{decimals}f}″"


def table(headers, values, *, raw_first=False):
    def esc(v): return escape(str(v),quote=True)
    body = []
    for row in values:
        body.append("<tr>"+"".join(f'<td data-label="{esc(h)}">{v if i==0 and raw_first else esc(v)}</td>'
                                   for i,(h,v) in enumerate(zip(headers,row)))+"</tr>")
    return '<div class="table-wrap"><table><thead><tr>'+''.join(f'<th scope="col">{esc(h)}</th>' for h in headers)+'</tr></thead><tbody>'+''.join(body)+'</tbody></table></div>'


def attraction_page(root, page, panel, link, equation, callout, report_block):
    counts = json.loads((root/"benchmarks/ss-attraction/summary.json").read_text())["counts"]
    body = panel("From the plumb line to the solstice",
        "<p>A hanging weight establishes the local vertical. Measure the Sun’s signed meridian angle at both solstices from the same site. Subtracting them removes the latitude and any common angular zero error.</p>"+
        equation("z_N = φ − ε + b") + equation("z_S = φ + ε + b") + equation("ε = (z_S − z_N) / 2") +
        "<p>For example, −4° and +44° with a possible 1′ error in each reading give 23°59′ to 24°01′. These are synthetic readings.</p>"+
        "<p>"+link("#obliquity-brahmagupta","Brahmagupta’s instrument")+" · "+link("#SS.3.15","SS III.15")+"</p>")
    body += panel("What a central pull determines",
        table(["Source","What it explains"], [
            ("SS XII.32, 53","Earth’s support in space and each observer’s local vertical."),
            ("Bhāskara II, Bhuvanakośa 6","Heavy objects are drawn toward Earth."),
            ("Śaṅkara Vāriyar, Yukti-dīpikā","Objects on all sides are held toward the centre."),
            ("SS II.1–11","Corrections toward ucca and north–south deviation associated with pāta.")])+
        equation("r × (−k r) = 0")+
        "<p>The line of pull passes through the centre for every positive k. Its moment about that centre is zero. The magnitude and the external effects of the Sun and Moon remain unknown.</p>"+
        "<p>"+link("#obliquity-bhaskara","Bhāskara II")+" · "+link("#obliquity-sankara-variya","Śaṅkara Vāriyar")+" · "+link("#SS.12.32","SS XII.32")+"</p>")
    body += panel("Two readings of the motion rule",
        equation("v = m + (u − m) × (H − R*) / H")+
        "<p>Here m is the manda-corrected daily motion, u the śīghrocca rate and H the final karṇa. The literal rule uses the full radius. Raṅganātha uses the kojyā of the final śīghra correction.</p>"+
        f"<p>On January 1 of each year from 1500 to 2030, two sine tables and seven bodies gave {counts['paired_checks']:,} comparisons. In {counts['direction_disagreements']} cases the recipes disagreed on direct versus retrograde motion.</p>"+
        table(["Body","Disagreements across both witnesses"],[(b.title(),counts["different_direction_"+b]) for b in ("MERCURY","VENUS","MARS","JUPITER","SATURN")])+
        f"<p>Within those disagreements, the centred one-day longitude change agreed with Raṅganātha in {counts['centred_day_agrees_COSINE_FINAL_SIGHRA']} cases and the literal reading in {counts['centred_day_agrees_TRIJYA']}. Both calculations use the engine’s own positions. Each witness counts separately.</p>"+
        "<p>"+link("#SS.2.50","SS II.50")+" · "+link(SS+"02/","Sanskrit commentaries")+" · "+link("data/attraction-disagreements.csv","Disagreement log (CSV)")+" · "+link("data/attraction-summary.json","Annual check (JSON)")+"</p>")
    body += callout("Synthetic experiment","Four artificial campaigns used a known change of −60″ per SS century. The inverse returned −60.69″ to −59.31″ per SS century. This tests recovery of a supplied trend. The physical tilt law remains undetermined.")
    body += panel("Why the season of observation matters",
        "<p>At nearly the same season each century, a solar phase relationship and a time trend both matched the synthetic readings. Changing the two interior seasons ruled out all three tested phase relationships for these data.</p>"+
        table(["Quantity tested alone","Varied-season result"], [
            ("Elapsed SS centuries","Compatible with both interior readings"),
            ("Solar anomaly jyā","Inconsistent"), ("Lunar anomaly jyā","Inconsistent"),
            ("Lunar node jyā","Inconsistent")]))
    body += "<p>"+link("#obliquity-dynamics","Explore the force, torque and tilt derivations")+"</p>"
    body += panel("Run the experiment",
        "<p>Use independent readings to test a time trend and three separate phase hypotheses. Omitting all readings returns only the motion and direction calculations.</p>"+
        "<p>"+link("examples/ss_attraction.json","Input JSON")+" · "+link("data/attraction.json","Calculated results")+" · "+link("data/ATTRACTION.md","Methods and references")+"</p>")
    body += report_block(root/"research/siddhantic-obliquity/ATTRACTION.md","Read the derivations and sources")
    return page("obliquity-attraction","Earth’s pull and planetary motion",body,
                "How terrestrial attraction supplies a vertical reference for measuring obliquity.",GROUP)


def apogee_plot(folder, h):
    import math
    with (folder/"apogees.csv").open() as f:
        rows = [r for r in csv.DictReader(f) if r["year"]=="2011"]
    def point(x,y):
        return 46+1.2*x,135-19*y
    svg = ['<svg viewBox="0 0 520 296" role="img" style="width:100%;max-width:760px" '
           'aria-label="2011–2030. Swiss apogee offsets have larger excursions than the experimental angle shift.">'
           '<g font-size="18" fill="currentColor">']
    for v in (-6,-3,0,3,6):
        y = point(0,v)[1]
        svg.append(f'<path d="M46 {y}H478" stroke="currentColor" opacity="{.55 if not v else .15}"/>'
                   f'<text x="40" y="{y+6}" text-anchor="end">{v}°</text>')
    for angle in range(0,361,90):
        x = point(angle,0)[0]
        svg.append(f'<path d="M{x} 21V249" stroke="currentColor" opacity=".15"/>'
                   f'<text x="{x}" y="277" text-anchor="middle">{angle}°</text>')
    for row in rows:
        x,y = point(float(row["axis_deg"]),float(row["offset_deg"]))
        svg.append(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="2.35" fill="#9a481c" opacity=".75"/>')
    path = []
    for i in range(361):
        phi = math.radians(i)
        f = math.degrees(math.atan2(-h*math.sin(phi),1-h*math.cos(phi)))
        x,y = point(i,f)
        path.append(f"{x:.2f},{y:.2f}")
    svg.append('<polyline points="'+" ".join(path)+'" fill="none" stroke="#115d56" stroke-width="3"/></g></svg>')
    return "".join(svg)


def instant_plot(folder):
    with (folder/"speed-trace.csv").open() as f:
        data = list(csv.DictReader(f))
    def x(deg):
        return 55+14*(deg-75)
    def y(value):
        return 129-5.3*value
    parts = ['<svg viewBox="0 0 520 285" role="img" style="width:100%;max-width:740px" '
             'aria-label="The local excess rate steps down across 90 degrees while the centered daily average changes smoothly.">'
             '<g font-size="17" fill="currentColor">']
    for rate in (-20,-10,0,10,20):
        parts.append(f'<path d="M55 {y(rate)}H475" stroke="currentColor" opacity="0.2"/>'
                     f'<text x="45" y="{y(rate)+6}" text-anchor="end">{rate}′</text>')
    for angle in (75,82.5,90,97.5,105):
        parts.append(f'<path d="M{x(angle)} 23V235" stroke="currentColor" opacity="0.12"/>'
                     f'<text x="{x(angle)}" y="262" text-anchor="middle">{angle}°</text>')
    for field,color,dash in (("local_arcmin_day","#98401e","none"),("centered_arcmin_day","#07665f","7 4")):
        points = " ".join(f'{x(float(r["M_deg"])):.2f},{y(float(r[field])):.2f}' for r in data)
        parts.append(f'<polyline points="{points}" stroke="{color}" stroke-width="3" stroke-dasharray="{dash}" fill="none"/>')
    return "".join(parts)+"</g></svg>"


def instant_page(root, page, panel, link, equation, callout, report_block):
    folder = root/"benchmarks/ss-instant-speed"
    n = json.loads((folder/"native.json").read_text())
    swiss = json.loads((folder/"comparison.json").read_text())["daily"]
    primary = n["variants"]["RANGANATHA_RECURRENCE_REPOSITORY"]
    r = primary["grids"]["8"]
    body = callout("How much does lunar speed change?",
        f'The ordinary rate varies by {r["speed_amplitude_deg_day"]:.4f}° per day on either side of the mean at the fundamental frequency. Swiss gives {swiss["M"]["local_deg_day"]:.4f}° per day. Both SS readings leave the evection term at zero.')
    folder_loop = root/"benchmarks/ss-lunar-loop"
    native = json.loads((folder_loop/"native.json").read_text())
    replay = json.loads((folder_loop/"comparison.json").read_text())
    paired = [(year+"–"+str(int(year)+19), f'{row["samples"]:,}',
               f'{native["windows"][year]["longitude_deg"]:.6f}°', f'{row["longitude_deg"]:.6f}°')
              for year,row in replay["windows"].items()]
    body += panel("Why the lunar calculation stops",
        f'<p>At the same angle from lunar perigee, {native["rejected"]} of {native["checked"]} calculations gave no change in the longitude correction as the Sun–Moon angle changed. The table shows evection at matching dates.</p>'+
        table(["UT years","Dates","SS","Swiss"],paired)+
        "<p>The lunar longitude calculation uses the Moon’s angle from its apsis. The tithi calculation uses the Sun–Moon angle after both longitudes are known.</p><p>"+
        link("data/LUNAR_LOOP.md","Method and stopping rule")+" · "+
        " · ".join(link("data/loop-"+name,label) for name,label in
            (("native.json","Screen"),("comparison.json","Swiss replay"),
             ("native.jsonl","Native log"),("comparison.jsonl","External log")))+"</p>")
    path = native["solar_path"]
    body += panel("Where the solar angle enters",
        "<p>Each pair has the same lunar anomaly. The counts show how often each quantity changed. "
        "The last column measures the part of the separate apparent-time correction at the evection frequency.</p>"+
        table(["Start year","Pairs","Elongation changed","Lunar correction changed","II.46 projection"],
              [(year,f'{row["comparisons"]:,}',f'{row["changed"]["elongation_deg"]:,}',
                f'{row["changed"]["longitude_correction_deg"]:,}',f'{row["clock_projection_deg"]:.8f}°')
               for year,row in path.items()])+
        "<p>The apparent-time correction stays separate from the UT comparison. The evection discrepancy remains unresolved.</p><p>"+
        link("#SS.2.43","Lunar manda")+" · "+link("#SS.2.46","Solar time")+" · "+
        link("#SS.2.66","Tithi")+"</p>")
    body += panel("The current interval and the whole day",
        "<p>Excess longitude rate in arcminutes per day against angle from lunar perigee. The solid brown line uses the current sine difference. The dashed green line averages the rate over a day centered at the same instant.</p>"+
        instant_plot(folder)+
        equation(f'Largest step · {primary["limits"]["max_step_arcmin_day"]:.3f}′ per day')+
        f'<p>Dating a daily change at its start produces a {r["apparent_phase_lead_deg"]:.3f}° phase lead. Centering it reduces the RMS rate difference from {r["start_rms_arcmin_day"]:.3f}′ to {r["midpoint_rms_arcmin_day"]:.3f}′ per day.</p><p>'+
        link("#SS.2.47","Lunar anomaly rate")+" · "+link("#SS.2.49","Daily correction")+" · "+
        link("#SS.12.83","Travel and angular speed")+" · "+link("data/speed-trace.csv","Plot samples")+"</p>")
    rows = []
    for label,row in (("SS local integral",r["local"]),("SS daily difference",r["commentary"]),
                      ("Swiss ordinary",swiss["M"]["mean_circle"]),("SS evection",r["evection"]),
                      ("Swiss evection",swiss["E"]["mean_circle"])):
        rows.append((label,f'{row["positive_size"]:.8f}',f'{row["negative_size"]:.8f}',f'{row["longitude_deg"]:.6f}°'))
    body += panel("Angular contribution to the rotations",
        "<p>These dimensionless magnitudes use a fixed reference circle for both sources. The longitude column gives the corresponding angular semiamplitude.</p>"+
        table(["Calculation","Positive","Negative","Longitude"],rows)+
        "<p>The specified passages leave instantaneous distance undetermined. Any real distance variation adds a conjugate pair, so it cannot supply the missing angular signal.</p>")
    body += panel("Sources and checks",
        "<p>"+link("data/INSTANT_SPEED.md","Derivation and references")+" · "+
        link("#obliquity-lunar-velocity","Radial and transverse motion")+"</p><p>"+
        " · ".join(link("data/speed-"+name,label) for name,label in
            (("native.json","SS results"),("comparison.json","Swiss results"),
             ("native.jsonl","SS log"),("comparison.jsonl","Swiss log")))+"</p>")
    body += report_block(root/"research/siddhantic-obliquity/INSTANT_SPEED.md","Calculations and reproduction")
    return page("obliquity-instant-speed","Instantaneous lunar speed",body,
                "Lunar angular speed and daily travel in SS II and XII.",GROUP)


def velocity_page(root, page, panel, link, equation, callout, report_block):
    folder = root/"benchmarks/ss-lunar-velocity"
    native = json.loads((folder/"native.json").read_text())
    comparison = json.loads((folder/"comparison.json").read_text())
    daily = comparison["daily"]
    grid = native["grids"]["RANGANATHA_RECURRENCE"]["16"]
    ratio = daily["E"]["path_speed_term"]/daily["E"]["projection_term"]
    body = callout("Does radial motion explain the missing evection?",
        f"At evection the Swiss signal from changing orbital speed is {ratio:.1f} times the combined effect of radial motion and latitude. The SS reconstruction already has a larger peak radial fraction in all three windows.")
    rows = []
    for year,row in comparison["paired"].items():
        rows.append((year+"–"+str(int(year)+19),str(row["samples"]),
                     f'{native["windows"][year]["peak_radial_fraction"]:.3%}',f'{row["peak_radial_fraction"]:.3%}'))
    body += panel("Motion along the line of sight",
        "<p>Radial speed describes how quickly distance changes. Transverse speed describes motion across the sky in longitude and latitude. The table gives the largest absolute radial speed as a fraction of total speed on the same dates.</p>"+
        equation("Path speed² = radial speed² + transverse speed²")+
        table(["UT years","Samples","SS peak","Swiss peak"],rows)+
        "<p>"+link("#SS.12.83","Travel and angular motion")+" · "+link("#SS.2.57","Lunar latitude")+" · "+
        link(SS+"04/","Burgess on IV.2–3")+" · "+link("#obliquity-karna-motion","Inverse speed")+"</p>")
    rows = []
    for key,label,model in (("M","Ordinary anomaly","velocity"),("E","Evection","evection")):
        for source,r in (("SS",grid[model]),("Swiss",daily[key]["velocity"])):
            rows.append((label,source,f'{r["positive_size"]:.9f}',f'{r["negative_size"]:.9f}',
                         f'{r["longitude_deg"]:.6f}°'))
    body += panel("Both rotations from velocity",
        "<p>Positive and negative are dimensionless rotation magnitudes. At fixed lunar anomaly, the SS distance and longitude correction remain unchanged as solar elongation varies. Both rotations at evection therefore vanish.</p>"+
        table(["Clock","Source","Positive","Negative","Longitude"],rows))
    rows = [(name,*(f'{daily[k][field]:.8f}' for k in ("M","E"))) for name,field in
            (("Latitude","latitude_term"),("Radial motion","radial_term"),("Combined projection","projection_term"),
             ("Changing orbital speed","path_speed_term"))]
    body += panel("What changes the Swiss distance estimate?",
        "<p>Mean amplitudes in log units across 52 decades. The combined projection accounts for phase differences between latitude and radial motion.</p>"+
        table(["Contribution","Ordinary anomaly","Evection"],rows)+
        "<p>"+link("data/LUNAR_VELOCITY.md","Derivation and sources")+" · "+
        " · ".join(link("data/velocity-"+name,label) for name,label in
            (("native.json","SS results"),("comparison.json","Swiss results"),
             ("native.jsonl","SS log"),("comparison.jsonl","Swiss log")))+"</p>")
    body += report_block(root/"research/siddhantic-obliquity/LUNAR_VELOCITY.md","Derivation and reproduction")
    return page("obliquity-lunar-velocity","Radial and transverse motion",body,
                "Lunar rotation coefficients from motion toward Earth and across the sky.",GROUP)


def karna_motion_page(root, page, panel, link, equation, callout, report_block):
    folder = root/"benchmarks/ss-karna-motion"
    native = json.loads((folder/"native.json").read_text())
    swiss = json.loads((folder/"comparison.json").read_text())["daily"]
    grid = native["grids"]["RANGANATHA_RECURRENCE_REPOSITORY"]["3840"]
    body = callout("Can lunar speed tell us the distance?",
        "Kamalākara derives distance from inverse speed. Parameśvara’s variant uses the manda hypotenuse. The two constructions disagree even when the angular correction vanishes.")
    disks = []
    for key,name in (("0","Perigee"),("180","Apogee")):
        a = native["anchors"][key]
        disks.append((name,f'{a["disk_k"]:.4f}′',f'{a["disk_speed"]:.4f}′',
                      f'{a["disk_speed"]-a["disk_k"]:+.4f}′'))
    body += panel("Two calculations of the lunar disk",
        equation("Triangle · 32′ × R/K") + equation("Motion · 32′ × true speed / mean speed")+
        table(["Apsis","Triangle","Motion","Motion − triangle"],disks)+
        "<p>Each row uses the same mean Moon and the same apsidal rate. The two formulas are alternative readings.</p><p>"+
        link("#SS.2.39","Manda arc")+" · "+link("#SS.2.47","Lunar rate")+" · "+
        link("#SS.4.2","Disk correction")+" · "+link(SS+"04/","Kamalākara on IV.3")+"</p>")
    rotations = []
    for key,label in (("triangle","Arc and triangle"),("projected","Projected arc and triangle"),
                      ("motion","Arc and inverse speed"),("derivative","Arc and local derivative")):
        r = grid["models"][key]["M"]
        rotations.append((label,f'{r["positive"][0]:+.9f}',f'{r["negative"][0]:+.9f}',
                          f'{r["longitude_deg"]:.6f}°'))
    body += panel("Why the smaller rotation changes sign",
        "<p>At the ordinary anomaly the angular and distance terms nearly cancel in the positive rotation. The table shows signed real coefficients. Positive and negative identify the two directions of rotation.</p>"+
        table(["Construction","Positive","Negative","Longitude"],rotations)+
        "<p>At evection both rotations vanish in all four cases. Holding the lunar anomaly fixed leaves no response to the angle between Moon and Sun.</p>")
    comparison = []
    for key,label in (("M","Ordinary anomaly"),("E","Evection")):
        d = swiss[key]
        a,b = (d[k]["log_range"] for k in ("distance","inverse_speed"))
        comparison.append((label,f"{a:.7f}",f"{b:.7f}",f"{b/a-1:+.2%}"))
    body += panel("What happens with Swiss longitude held fixed?",
        "<p>Use the Swiss distance first. Then estimate it from Swiss speed. The values are amplitudes of log distance averaged over 52 decades.</p>"+
        table(["Phase","Distance","Inverse speed","Excess"],comparison)+
        "<p>The inverse-speed estimate exaggerates the distance change in both cases. No Swiss parameter enters the native prediction.</p><p>"+
        link("data/KARNA_MOTION.md","Derivation and references")+" · "+
        " · ".join(link("data/karna-motion-"+name,label) for name,label in
                   (("native.json","Native results"),("comparison.json","Swiss results"),
                    ("native.jsonl","Native log"),("comparison.jsonl","Comparison log")))+"</p>")
    body += report_block(root/"research/siddhantic-obliquity/KARNA_MOTION.md","Equations and checks")
    return page("obliquity-karna-motion","Lunar distance and speed",body,
                "How manda-karṇa, the angular correction and daily motion affect lunar distance.",GROUP)


def joint_page(root, page, panel, link, equation, callout, report_block):
    folder = root/"benchmarks/ss-joint-apsis"
    native = json.loads((folder/"native.json").read_text())
    peaks = json.loads((folder/"peaks.json").read_text())["windows"]
    scores = json.loads((folder/"comparison.json").read_text())
    daily = scores["daily"]
    bounds = native["bounds"]["RANGANATHA_RECURRENCE"]
    grid = native["grids"]["RANGANATHA_RECURRENCE_REPOSITORY"]["384"]
    body = callout("Does a longer or shorter mandocca vector help?",
        "The full displacement roughly doubles the trial longitude signal. It exceeds the allowed size range for most phases and reverses the main distance variation at lunar apogee.")
    rows = []
    for key,label in (("received","Received SS"),("angle","Angle only"),("radial","Length only"),
                      ("joint","Both, Earth axis"),("lunar_axis_ss","Moon axis, SS size"),
                      ("lunar_axis_joint","Both, Moon axis")):
        r = grid[key]
        rows.append((label,f'{r["positive_size"]:.9f}',f'{r["negative_size"]:.9f}',
                     f'{r["longitude_deg"]:.5f}°',f'{r["outside"]/r["samples"]:.1%}'))
    rows.append(("Swiss, 52 decades",f'{daily["mean_positive"]:.9f}',f'{daily["mean_negative"]:.9f}',
                 f'{daily["mean_longitude_deg"]:.5f}°',"—"))
    body += panel("Two rotations at evection",
        "<p>The first two columns measure positive and negative rotation of the combined log-distance and angular signal. The last column counts phases outside the SS epicycle interval of 31°40′ to 32°. Only the received row represents the unmodified rule.</p>"+
        table(["Trial","Positive","Negative","Longitude","Outside range"],rows)+
        "<p>"+link("#SS.2.38","Corrected epicycle size")+" · "+link("#obliquity-mandocca","Angle-only test")+" · "+
        link("#obliquity-lunar-turns","Rotation definitions")+"</p>")
    events = []
    for year,sample in scores["paired"].items():
        a,b = peaks[year]["lunar_axis_joint"],sample["apogees"]
        events.append((year+"–"+str(int(year)+19),f'{a["offset_sin_deg"]:+.4f}°',f'{b["offset_sin_deg"]:+.4f}°',
                       f'{a["log_radius_cos"]:+.6f}',f'{b["log_radius_cos"]:+.6f}'))
    body += panel("What changes at maximum distance?",
        "<p>Each window contains 265 maxima in each series. The angular sine terms have the same sign. The log-distance cosine terms have opposite signs. These coefficients use twice the angle from the mean lunar apogee to the mean Sun.</p>"+
        table(["UT years","Trial angle","Swiss angle","Trial distance","Swiss distance"],events)+
        "<p>The comparison uses the full Moon-axis hypothesis. Swiss supplies modeled positions for comparison only.</p>")
    body += panel("Limit inside the SS size interval",
        equation(f'Combined magnitude ≤ {bounds["reference_joint_norm_limit"]:.6f} · Swiss minimum {daily["min_pair_norm"]:.6f}')+
        "<p>This bound allows any size variation in the interval and any shift up to the reflected vector’s peak. The derivation assumes the reconstructed manda triangle and independent phases.</p><p>"+
        link("data/JOINT_APSIS.md","Derivation and references")+" · "+
        " · ".join(link("data/joint-"+name,label) for name,label in
            (("native.json","SS projections"),("peaks.json","Maxima"),("comparison.json","Swiss comparison"),
             ("native.jsonl","SS log"),("peaks.jsonl","Maximum log"),("comparison.jsonl","Comparison log")))+"</p>")
    body += report_block(root/"research/siddhantic-obliquity/JOINT_APSIS.md","Methods and reproduction")
    return page("obliquity-joint-apsis","Apogee angle and distance",body,
                "Simultaneous angular and radial displacement of the lunar mandocca.",GROUP)


def mandocca_page(root, page, panel, link, equation, callout, report_block):
    folder = root/"benchmarks/ss-mandocca"
    native = json.loads((folder/"native.json").read_text())
    scores = json.loads((folder/"comparison.json").read_text())
    witness = "RANGANATHA_RECURRENCE"
    trial = native["balanced"][witness]["REPOSITORY"]
    archive = scores["archive"]
    body = callout("Can an angular shift explain both rotations?",
        "A change in mandocca driven only by the Sun–apogee angle must scale both rotation magnitudes equally. The Swiss comparison requires different factors.")
    events = []
    for year,w in scores["windows"].items():
        values = native["windows"][year]["trials"]
        events.append((year+"–"+str(int(year)+19),str(w["apogees"]["count"]),
                       f'{values["along"]["apogees"]["amplitude_deg"]:.4f}°',
                       f'{w["apogees"]["amplitude_deg"]:.4f}°',f'{w["apogees"]["residual_rms_deg"]:.4f}°'))
    body += panel("How the direction of maximum distance changes",
        "<p>Each dot shows the Moon’s longitude at one Swiss distance maximum minus the Swiss mean apogee. The line shows the experimental SS-rate shift along the Sun–Earth axis. The vertical axis is the angular offset. The horizontal axis is twice the angle from the mean lunar apogee to the mean Sun.</p>"+
        apogee_plot(folder,trial["h"])+
        "<p>2011–2030 · 265 modeled apogees. The original SS offset stays at zero.</p>"+
        table(["UT years","Maxima","Trial amplitude","Swiss amplitude","Swiss residual RMS"],events)+
        "<p>"+link("#SS.1.33","Apogee revolutions")+" · "+link("#SS.2.43","Manda correction")+" · "+
        link("#SS.2.47","Apsidal rate")+" · "+link("data/mandocca-apogees.csv","All 795 maxima")+"</p>")
    vals = [(label, *(f'{row[k+"_size"]:.9f}' for k in ("positive","negative"))) for label,row in
            (("Ordinary SS",native["carriers"][witness]),("Received SS at evection",trial["trials"]["received"]),
             ("Experimental shift",trial["trials"]["along"]))]
    vals.append(("Swiss evection",f'{archive["mean_positive"]:.9f}',f'{archive["mean_negative"]:.9f}'))
    body += panel("The two rotations",
        "<p>These dimensionless magnitudes combine the log distance and longitude in radians. The experimental shift is our hypothesis. Both sine tables give the same conclusion.</p>"+
        table(["Calculation","Positive","Negative"],vals)+
        equation(f'Required factors · {archive["required_positive_factor"]:.4f} and {archive["required_negative_factor"]:.4f}')+
        "<p>A shift of the anomaly alone supplies a shared factor of at most one. The result leaves open a separate distance response or a dependence on the Moon’s anomaly.</p>"+
        "<p>"+link("#obliquity-lunar-turns","How the rotations are defined")+" · "+
        link("data/MANDOCCA.md","Derivation and references")+"</p>")
    body += panel("Frozen inputs and diagnostics",
        "<p>The calculation checks 32 input files before and after each run. The warning records the failure of the proposed model to reach the observed comparison magnitude.</p><p>"+
        " · ".join(link("data/mandocca-"+name,label) for name,label in
                  (("freeze.json","Input hashes"),("native.json","SS results"),("comparison.json","Swiss results"),
                   ("native.jsonl","SS log"),("comparison.jsonl","Comparison log")))+"</p>")
    body += report_block(root/"research/siddhantic-obliquity/MANDOCCA.md","Proof, source notes and reproduction")
    return page("obliquity-mandocca","Moving lunar apogee",body,
                "Test how a shift of mandocca relative to the Sun affects lunar evection.",GROUP)


def turns_page(root, page, panel, link, equation, callout, report_block):
    folder = root/"benchmarks/ss-lunar-turns"
    def read(name):
        return json.loads((folder/name).read_text())
    native = read("ss.json")
    comparison = read("comparison.json")
    replay = read("replay.json")
    witness = "RANGANATHA_RECURRENCE"
    bound = read("limits.json")[witness]["each_turn_upper"]
    lunar = native["lunar"][witness]["960"]
    reflection = native["reflection"][witness]["192"]
    body = callout("Two rotations at the ordinary manda period",
        "The lunar manda correction and reconstructed distance produce two rotations at the anomaly period. At the evection period both cancel. Even assigning the epicycle size by speed class would leave a large shortfall.")
    rows = [("SS at ordinary anomaly", *(f'{lunar["M"]["combined"][k+"_size"]:.9f}' for k in ("positive","negative"))),
            ("SS at evection","0","0"),
            ("Experimental B and C at evection", *(f'{reflection["both"][k+"_size"]:.9f}' for k in ("positive","negative"))),
            ("Swiss at evection", *(f'{comparison["swiss"][k]["mean"]:.9f}' for k in ("positive","negative")))]
    body += panel("Which period is present?",
        "<p>Plot log distance on the horizontal axis and the longitude correction in radians on the vertical axis. At each frequency the motion separates into two rotations in opposite directions. The table gives their dimensionless magnitudes.</p>"+
        table(["Series","Positive rotation","Negative rotation"],rows)+
        f'<p>The SS results average over independent angles. The Swiss means cover {replay["daily_samples"]:,} dates in {replay["decades"]} decades. Varying only the size within the SS range bounds each evection rotation by {bound:.9f}.</p>'+
        "<p>"+link("#SS.2.39","Epicycle components")+" · "+link("#SS.2.43","Order of correction")+" · "+link("#obliquity-lunar-reflection","Earlier projection")+"</p>")
    labels = ("Vakrā","Ativakrā","Vikalā","Mandā","Mandatarā","Samā","Śīghratarā","Śīghrā","Unresolved")
    counts = [(name, *(native["lunar"][w]["960"]["by_class"][name.upper()]["anomalies"]
                       for w in (witness,"GRETIL_NUMBER_WORDS"))) for name in labels]
    body += panel("Speed classes and the śīghra correction",
        "<p>At a fixed lunar anomaly the SS speed label stays the same when the solar direction changes. The cancellation holds separately in every populated group. Each column counts 960 equally spaced anomaly samples.</p>"+
        table(["Class","Raṅganātha","GRETIL"],counts)+
        "<p>Unresolved samples lack a stable label at the two sampling intervals. We kept them in the total. Śīghrā denotes a fast direct speed. SS II.43 assigns the separate śīghra operation to the five planets.</p>"+
        "<p>"+link("#SS.2.12","Eight motions")+" · "+link("#obliquity-gati","How speeds are classified")+"</p>"+
        '<details class="report"><summary>Four-stage planetary controls</summary><p>Each planet uses its own conjunction angle and final hypotenuse. These values test the mixing of two angles in the planetary rule.</p>'+
        table(["Planet","Positive rotation","Negative rotation"],
              [(body.title(), *(f'{v["96"]["combined"][k+"_size"]:.8f}' for k in ("positive","negative")))
               for body,v in native["planets"].items()])+"</details>")
    body += panel("Why the positive rotation nearly cancels",
        "<p>The experimental solar reflection changes bhujaphala (B) and koṭiphala (C). The signed contributions oppose each other in the first column and reinforce each other in the second.</p>"+
        table(["Change","Signed positive term","Signed negative term"],
              [(label, *(f'{reflection[k][sign][0]:+.9f}' for sign in ("positive","negative")))
               for k,label in (("B_only","B alone"),("C_only","C alone"),("both","Both"),("projected_arc","Projected arc"))])+
        "<p>"+link("data/LUNAR_TURNS.md","Derivation and sources")+" · "+
        " · ".join(link("data/turns-"+k+".json",v) for k,v in
                  (("ss","SS grids"),("limits","Size bound"),("comparison","Paired results"),("replay","Swiss replay")))+"</p>")
    body += report_block(root/"research/siddhantic-obliquity/LUNAR_TURNS.md","Equations, evidence and tests")
    return page("obliquity-lunar-turns","Two lunar rotations",body,
                "Separate the ordinary manda oscillation from the effect of the solar direction.",GROUP)


def reflection_page(root, page, panel, link, equation, callout, report_block):
    folder = root/"benchmarks/ss-lunar-reflection"
    data = json.loads((folder/"comparison.json").read_text())
    native = json.loads((folder/"ss.json").read_text())
    body = callout("A single reflected circle falls short",
        "We tested a proposed extension using only SS rates and geometry. It produces about 24% of the Swiss evection amplitude and 80% of the variation in pole tilt. The received SS calculation remains unchanged.")
    gains, amplitudes = [], []
    for y,w in data["paired"].items():
        period = y+"–"+str(int(y)+19)
        trial = w["apse_across_node_along"]
        gains.append((period, *(f'{w["ordinary"][k]["gain"]:.6f}' for k in ("ss","swiss"))))
        amplitudes.append((period,f'{trial["longitude"]["amplitude_deg"]:.6f}°',
                           f'{w["swiss_evection_deg"]:.6f}°',f'{trial["pole"]["amplitude_deg"]:.6f}°',
                           f'{w["swiss_pole_deg"]:.6f}°'))
    body += panel("Check the ordinary manda oscillation first",
        "<p>Compare the angular oscillation in radians to the oscillation in log distance. SS gives a smaller longitude variation and a larger range variation. Resizing both together cannot bring them into agreement.</p>"+
        equation("Gain = longitude semiamplitude in radians / log distance semiamplitude")+
        table(["UT years","SS gain","Swiss gain"],gains)+
        "<p>"+link("#SS.2.43","Lunar manda")+" · "+link("#SS.2.57","Lunar latitude")+" · "+
        link("#SS.4.6","Solar axis")+" · "+link("#obliquity-manda-karna","Commentary readings")+"</p>")
    phases = []
    for name,(a,n) in native["signs"].items():
        if a and n:
            directions = {1:"Along", -1:"Across"}
            t = data["paired"]["2011"][name]
            phases.append((directions[a],directions[n],
                           *(f'{t[key]["phase_error_deg"]:+.2f}°' for key in ("longitude","pole"))))
    body += panel("Test the apogee and node along two directions",
        "<p>We projected their motions along and across the Sun–Earth line. This is our hypothesis. Each phase error shows how far apart the peaks are in a cycle of 360° for 2011–2030.</p>"+
        table(["Apogee","Node","Evection phase error","Pole phase error"],phases)+
        "<p>The combination with the smallest overall phase errors projects the apogee across the line and the node along it. We identified this combination after comparison. Even then the two amplitudes remain too small.</p>"+
        table(["UT years","Trial evection","Swiss evection","Trial pole variation","Swiss pole variation"],amplitudes)+
        f'<p>At the evection period this circle forces a gain of one. The average Swiss gain in {data["decades"]} separate decades is {data["swiss"]["gain"]["mean"]:.6f}. The Swiss range and longitude together require two oppositely rotating components in this representation.</p>'+
        "<p>"+link("#obliquity-lunar-inverse","Earlier inverse")+" · "+link("data/LUNAR_REFLECTION.md","Derivation and sources")+"</p>"+
        "<p>"+" · ".join(link("data/reflection-"+k,v) for k,v in
                  (("ss.json","SS trials"),("carrier.json","Manda variants"),("comparison.json","Comparison"),("turns.csv","52 decades")))+"</p>")
    body += report_block(root/"research/siddhantic-obliquity/LUNAR_REFLECTION.md","Derivation and phase tests")
    return page("obliquity-lunar-reflection","Lunar epicycle test",body,
                "Test whether the solar direction and SS rates can explain both lunar signals.",GROUP)


def inverse_page(root, page, panel, link, equation, callout, report_block):
    folder = root/"benchmarks/ss-lunar-inverse"
    report = json.loads((folder/"summary.json").read_text())
    daily = report["swiss"]
    with (folder/"decades.csv").open() as f:
        decades = list(csv.DictReader(f))
    body = callout("Can the two lunar signals be recovered?",
        "Swiss distances reveal the evection signal. Signed lunar directions reveal a change in orbital tilt. The same analysis gives almost zero on SS inputs. The benchmark leaves the engine unchanged.")
    means = []
    for name,proxy,ref in (("Evection","range","evection"),("Pole variation","latitude","pole")):
        means.append((name, *(f'{daily[k]["mean"]:.6f}°' for k in
                      (proxy+"_deg",ref+"_deg",proxy+"_amplitude_error_deg",proxy+"_vector_error_deg"))))
    body += panel("Testing separate dates",
        f'<p>We used {report["training_samples"]:,} Swiss dates in 2011–2020 to measure the relationship between distance and longitude. We then tested both estimates on {daily["samples"]:,} daily samples in {daily["decades"]} other decades. Each row averages the semiamplitudes over those decades.</p>'+
        table(["Signal","Reconstructed","Swiss","Mean absolute error","Error including phase"],means)+
        "<p>These errors measure two oscillations. The calculation requires range and directions for the dates under study. It cannot predict a complete lunar position from SS alone.</p>"+
        '<details class="report"><summary>Compare all test decades</summary>'+
        table(["UT years","From range","Evection","From directions","Pole variation"],
              [(r["year"]+"–"+str(int(r["year"])+9), *(f'{float(r[k]):.6f}°' for k in
                ("range_deg","evection_deg","latitude_deg","pole_deg"))) for r in decades])+"</details>")
    gain = report["empirical_gain"]
    controls = [(name, *(f'{report[s][key]["mean"]:.8f}' for s in ("native_control","matched_swiss")))
                for name,key in (("Latitude term at u − T","lower_tangent"),
                                 ("Evection from range (°)","range_deg"),("Pole variation from directions (°)","latitude_deg"))]
    body += panel("What the native series lacks",
        f'<p>At the evection period the measured longitude signal is shifted by {gain["phase_deg"]:.4f}° from the log distance signal. The conversion comes from Swiss data.</p>'+
        equation(f'Longitude amplitude in radians ≈ {gain["magnitude"]:.6f} × log distance amplitude')+
        "<p>For tilt, u is measured longitude minus the SS node. T is twice the difference between mean solar longitude and the node. We isolate the term at u − T in the tangent of latitude. The SS rates convert it to a pole estimate without fitting a pole coefficient.</p>"+
        "<p>The following comparison uses the same 14,841 dates for both sources, including the calibration interval.</p>"+
        table(["Quantity","SS inputs","Swiss inputs"],controls)+
        "<p>"+link("#obliquity-lunar-coupling","Solar-axis geometry")+" · "+link("data/LUNAR_INVERSE.md","Method and sources")+
        " · "+link("data/inverse-summary.json","Summary")+"</p><p>CSV files · "+
        " · ".join(link("data/inverse-"+k+".csv",v) for k,v in
                  (("calibration","Calibration"),("decades","Test decades"),("native","SS control"),("matched","Swiss control")))+"</p>")
    body += report_block(root/"research/siddhantic-obliquity/LUNAR_INVERSE.md","Equations and validation")
    return page("obliquity-lunar-inverse","Lunar reverse engineering",body,
                "Recover evection and orbital tilt variation from lunar distance and directions.",GROUP)


def coupling_page(root, page, panel, link, equation, callout, report_block):
    data = json.loads((root/"benchmarks/ss-lunar-coupling/summary.json").read_text())
    controls = data["phase_averages"]["RANGANATHA_RECURRENCE"]["projected"]
    body = callout("Where the two periods appear",
        "Distance and the manda correction reinforce each other at the evection period. Lunar latitude introduces the solar-node period. Both appear in the Moon’s squared distance from the Sun–Earth line. Recovering the orbital angles removes the distance factor.")
    rows = []
    for key, label in (("full","Full geometry"), ("constant_radius","Fixed distance"),
                       ("no_manda_angle","Distance without the manda angle"),
                       ("no_latitude","Zero latitude"), ("tabular","Tabular jyā projection")):
        rows.append((label, *(f"{controls[key][term]:+.7f}" for term in
                               ("evection_phase","opposite_phase","solar_node_phase"))))
    body += panel("How the apogee and node enter the geometry",
        "<p>The mandocca determines the anomaly M and the reconstructed distance q in units of the mean reference radius. The pāta gives the node N used in lunar latitude β. Let ψ be true lunar longitude minus solar longitude s, and D be mean lunar longitude minus s.</p>"+
        equation("P = q² / mean(q²) × (sin² ψ + sin² β cos² ψ)")+
        "<p>We extend the eclipse axis to all phases. The signed coefficients of P below are dimensionless. The middle column of coefficients tests the opposite sign of M.</p>"+
        table(["Calculation","2D − M","2D + M","2(s − N)"], rows)+
        "<p>Chapter XI moves the Sun, Moon and node to a new trial time. This changes the predicted event time without adding a longitude correction at a fixed instant.</p>"+
        "<p>"+" · ".join(link("#SS."+ref,label) for ref,label in
            (("2.43","Manda"),("2.57","Latitude"),("4.6","Shadow axis"),("11.11","Node update")))+"</p>")
    angular, projected = [], []
    for year, window in data["windows"].items():
        period = year+"–"+str(int(year)+19)
        angular.append((period, *(f'{window[m]["angular_deg"][k]:.8f}°'
                                  for k in ("evection","inclination") for m in ("ss","swiss"))))
        projected.append((period, *(f'{window[m]["projected"][k]:.6f}'
                                    for k in ("evection_phase","solar_node_phase") for m in ("ss","swiss"))))
    body += panel("Same dates, two measurements",
        "<p>First compare the magnitudes in P using each model’s own distances and directions. Each window contains 4,947 dates.</p>"+
        table(["UT years","SS at 2D − M","Swiss at 2D − M","SS at 2(s − N)","Swiss at 2(s − N)"],projected)+
        "<p>Next recover the angles from the signed coordinates. These semiamplitudes in degrees measure changes in lunar longitude and the direction of the local orbital pole. The reviewed SS rules supply no independent nonzero angular amplitudes.</p>"+
        table(["UT years","SS evection","Swiss evection","SS pole variation","Swiss pole variation"],angular)+
        "<p>"+link("data/coupling-summary.json","Results")+" · "+link("data/LUNAR_COUPLING.md","Derivation and sources")+
        " · "+link("#obliquity-manda-karna","Distance and phase tests")+"</p>"+
        "<p>Geometry by start year · "+" · ".join(link("data/coupling-geometry-"+y+".csv",y) for y in data["windows"])+"</p>")
    body += report_block(root/"research/siddhantic-obliquity/LUNAR_COUPLING.md","Equations and controls")
    return page("obliquity-lunar-coupling","Sun–Moon coupling",body,
                "Trace mandocca, pāta and distance through lunar motion and the eclipse axis.",GROUP)


def karna_page(root, page, panel, link, equation, callout, report_block):
    report = json.loads((root/"benchmarks/ss-manda-karna/summary.json").read_text())
    body = callout("What the hypotenuse determines",
        "Parameśvara’s gloss relates distance to the apparent disk. Holding the lunar anomaly fixed leaves the same disk and manda correction as the Sun changes position. The two historical amplitudes remain undetermined.")
    body += panel("Checking the printed Sanskrit",
        "<p>Shukla’s 1957 edition prints स्वमन्दश्रवणोद्धृतौ on p. 58. The OCR interleaves pp. 58 and 59. Note 4 records the absence of IV.2 in four comparison witnesses. The gloss on IV.3 offers a separate motion rule.</p>"+
        equation("Lunar diameter = 32′ × R / K     ·     Earth sūcī = 1600 × R / K")+
        "<p>R is trijyā and K the lunar manda-karṇa. Page 60 confirms the 10/247 motion shortcut. Note 9 records objections to IV.7–8. IV.3 offers a speed ratio as an alternative to IV.2. For latitude, II.56 on p. 36 divides by R.</p>"+
        "<p>"+link("data/karna-readings.csv","17 print checks")+" · "+
        link("https://archive.org/details/suryasiddhanta-shukla","Shukla edition")+"</p>")
    rows = []
    for year, window in report["windows"].items():
        w = window["SHUKLA_1957"]
        rows.append((year+"–"+str(int(year)+19),str(w["days"]),f'{w["disk_mae_arcmin"]:.4f}′',
                     f'{w["swiss_evection_deg"]:.6f}°',f'{w["swiss_tilt_deg"]:.6f}°'))
    body += panel("A test of the distance construction",
        "<p>The triangle below is a reconstruction using signed koṭiphala C and bhujaphala B. The edition’s revolution counts are isolated from the engine defaults.</p>"+
        equation("K² = (R + C)² + B²")+
        table(["UT years","Days","Mean absolute disk error","Swiss evection","Swiss tilt variation"],rows)+
        "<p>Using R/K in the angle projection changes the correction by up to 0.23024° in 2011–2030. Both count sets give zero explicit solar modulation in the model. The Swiss columns measure semiamplitudes at fixed periods. The 4.5° latitude limit is a separate quantity.</p>"+
        "<p>In a two-term model, exact mean new and full Moon give only the difference of the two longitude coefficients. Quarter phases give their sum. The reviewed passages supply no independent series at those phases.</p>"+
        "<p>"+link("#obliquity-lunar-reverse","Earlier inversion")+" · "+link("examples/ss_manda_karna.json","Request")+
        " · "+link("data/karna-summary.json","Results")+" · "+link("data/karna-daily.csv","Daily predictions")+
        " · "+link("data/MANDA_KARNA.md","Derivation and references")+"</p>")
    phases = json.loads((root/"benchmarks/ss-lunar-phases/summary.json").read_text())
    results = []
    for year,w in phases["windows"].items():
        eight = w["swiss"]["eight"]["expanded"]
        results.append((year+"–"+str(int(year)+19),str(w["ss"]["quarters"]["basic"]["samples"]),
                        str(eight["samples"]),f'{eight["evection"]["amplitude_deg"]:.6f}°',
                        f'{eight["inclination"]["amplitude_deg"]:.6f}°'))
    body += panel("Can quarter Moons separate the two effects?",
        f'<p>We checked {phases["evidence_checks"]} passages and source leads. None yielded an independent dated lunar direction. Whish MS 139 remains unread at the sampled passage. At 90° the drawing rule gives six bright digits and at 270° six dark digits. Both widths come from the input angle.</p>'+
        "<p>At exact mean quadrature the evection term coincides with the main anomaly term. The solar-node term also overlaps a latitude term. In the Swiss test, measurements at 45° intervals separated the signals.</p>"+
        table(["UT years","Quarter samples","Eight-phase samples","Swiss evection","Swiss tilt variation"],results)+
        "<p>The table uses synthetic directions at SS-selected times. Independent historical amplitudes remain unknown.</p>"+
        "<p>With four phases, the expanded model can still measure tilt variation. Two background terms coincide, but the tilt signal remains distinct. Evection overlaps a background term and needs more phase coverage.</p>"+
        "<p>"+link("data/phases-diagnostics.csv","Download all 96 fit decisions")+"</p>"+
        "<p>"+link("#SS.10.9","Disk rule")+" · "+link("data/phases-evidence.csv","Source checks")+
        " · "+link("data/phases-centers.csv","Comparison data")+" · "+link("data/phases-summary.json","Results")+
        " · "+link("data/LUNAR_PHASES.md","Phase analysis and references")+"</p>")
    folder = root/"benchmarks/ss-lunar-phases"
    rerun = json.loads((folder/"resampling.json").read_text())
    windows = rerun["windows"]
    pole_checks,combined = [],[]
    for year,w in windows.items():
        years = year+"–"+str(int(year)+19)
        pole_checks.append((years,f'{phases["windows"][year]["ss"]["four"]["expanded"]["inclination"]["amplitude_deg"]:.8f}°',
                            f'{w["original_direction_pole_deg"]:.8f}°',f'{w["original_velocity_pole_deg"]:.8f}°'))
        combined.append((years,f'{w["ss"]["evection"]:.8f}°',f'{w["swiss"]["evection"]:.6f}°',
                         f'{w["ss"]["inclination"]:.8f}°',f'{w["swiss"]["inclination"]:.6f}°'))
    body += panel("Why SS and Swiss give different tilt variations",
        "<p>The SS lunar latitude scale stays at 4.5°. The table measures how much the trajectory pole varies at the solar-node frequency. Both Swiss methods use the same ephemeris at the original four phases.</p>"+
        table(["Years","SS directions","Swiss directions","Swiss velocity"],pole_checks)+
        "<p>The Swiss estimates agree within 0.0000023°. The received SS equations have no explicit variation in the latitude scale and no separate evection term.</p>")
    with (folder/"refits.csv").open() as f:
        cases = list(csv.DictReader(f))
    url = "https://github.com/JayaKumarPommala/native-ss/blob/feature/native-ss-engine-optimization/benchmarks/ss-lunar-phases/refits.csv?plain=1#L"
    case_rows = [(link(url+str(i),r["year"]+" · "+r["source"].upper()),r["phases"],r["model"],r["channel"],
                  r["original_samples"]+" → "+r["refit_samples"],f'{float(r["amplitude_deg"]):.8f}°')
                 for i,r in enumerate(cases,2)]
    body += panel("Rerunning the 54 ambiguous fits",
        "<p>The original dates alone cannot separate the terms. The new experiment adds dates at offsets of three and six mean tithis on either side. Both components are identifiable in every rerun. The table combines the twenty mean elongations.</p>"+
        table(["Years","SS evection","Swiss evection","SS tilt variation","Swiss tilt variation"],combined)+
        '<details class="report"><summary>See all 54 reruns by original phase selection</summary>'+
        table(["Start and source","Phases","Model","Signal","Samples","New estimate"],case_rows,raw_first=True)+"</details>"+
        "<p>These are synthetic comparisons. The historical amplitudes remain unknown.</p>"+
        "<p>"+link("data/phases-refits.csv","All reruns")+" · "+link("data/phases-resampling.json","Summary")+
        " · "+link("data/LUNAR_RESAMPLING.md","Method and sources")+"</p>"+
        "<p>Direction samples by start year · "+" · ".join(link("data/phases-resampled-"+y+".csv",y) for y in windows)+"</p>")
    body += report_block(root/"research/siddhantic-obliquity/LUNAR_RESAMPLING.md","SS timing and independent checks")
    body += report_block(root/"research/siddhantic-obliquity/LUNAR_PHASES.md","Why the sampling phases matter")
    body += report_block(root/"research/siddhantic-obliquity/MANDA_KARNA.md","Readings, equations and comparison")
    return page("obliquity-manda-karna","Parameśvara’s manda-karṇa",body,
                "Check the printed readings and test what the distance rule predicts about lunar motion.",GROUP)


def reverse_page(root, page, panel, link, equation, callout, report_block):
    report = json.loads((root/"benchmarks/ss-lunar-reverse/summary.json").read_text())
    prior = report["prior_frequency_replay"]
    body = callout("The source limit",
        "Both Sanskrit sine witnesses give a fixed 4.5° lunar latitude scale and a single manda correction. The reviewed passages supply no independent series for measuring the two additional harmonics.")
    body += panel("Why the disk inversion falls short",
        f'<p>IV.2 inverted with Swiss disk sizes gives {prior["linear_disk_deg"]:.6f}° of evection against {prior["longitude_deg"]:.6f}° from longitude. The shortfall is {prior["shortfall_pct"]:.2f}%. The disputed shortcut printed in Shukla IV.7 gives {prior["shortcut_evection_deg"]:.6f}°.</p>'+
        equation("dλ/dt = (x vᵧ − y vₓ) / (r² cos² β)")+
        "<p>A disk tracks inverse distance. Angular speed also depends on another inverse-distance factor, the projected cross product and latitude. The identity above diagnoses the Swiss data.</p>"+
        table(["Disk rule","Evection","Daily speed error, mean absolute"],[
            (name,f'{prior[key+"_disk_deg"]:.6f}°',f'{prior[key+"_speed_mae_deg_day"]:.6f}°/day')
            for key,name in (("linear","Linear"),("square","Squared, diagnostic only"))])+
        "<p>Squaring the disk ratio improves this one harmonic while increasing daily error. The engine retains the original rule.</p>")
    rows = []
    for year, window in report["windows"].items():
        values = window["directions_only"]
        rows.append((year+"–"+str(int(year)+19), f'{values["evection_deg"]:.6f}°',
                     f'{window["speed_equivalent_deg"]:.6f}°', f'{values["inclination_modulation_deg"]:.6f}°',
                     f'{window["pole_amplitude_deg"]:.6f}°'))
    body += panel("Reverse calculation from daily lunar directions",
        "<p>At the two SS-derived periods, compare successive Swiss sky positions with Swiss velocities. The comparison checks the method on a shared ephemeris.</p>"+
        table(["UT years","Evection","Speed check","Tilt variation","Pole check"],rows)+
        "<p>"+link("#SS.2.43","Manda")+" · "+link("#SS.2.57","Latitude")+" · "+link("#obliquity-lunar-amplitudes","Prior inversion")+"</p>"+
        "<p>"+link("examples/ss_lunar_reverse.json","Request")+" · "+link("data/reverse-evidence.csv","Evidence register")+
        " · "+link("data/reverse-summary.json","Results")+" · "+link("data/reverse-geometry.csv","Geometry CSV")+
        " · "+link("data/LUNAR_REVERSE.md","Derivation and references")+"</p>")
    body += report_block(root/"research/siddhantic-obliquity/LUNAR_REVERSE.md","Equations, evidence and reproducibility")
    return page("obliquity-lunar-reverse","Why evection came out low",body,
                "Separate the literal lunar rules, the error in the disk inversion and the signals recovered from directions.",GROUP)


def amplitudes_page(root, page, panel, link, equation, callout, report_block):
    data = json.loads((root/"benchmarks/ss-lunar-amplitudes/summary.json").read_text())
    bands = data["spectra"]["full"]
    events = data["eclipses"]
    recent = data["recent_eclipses"]
    daily = data["daily"]
    body = callout("What can be determined",
        "IV.1–5 and VI let us work backward from measured sizes and positions. Neither passage supplies the independent time series needed to determine both amplitudes. The native orbit remains unchanged.")
    body += panel("Why the shadow cannot determine evection alone",
        "<p>Let M be the Moon’s diameter, U the umbra diameter in arcminutes and s the solar true-to-mean speed ratio. Eliminating lunar speed from the disk and shadow equations gives</p>"+
        equation("U = (1600 / 480) M − 32 (s − 1600 / 6500)")+
        "<p>The shadow repeats the lunar speed information. For a measured disk component δM with period P and mean lunar speed n, the inferred longitude semiamplitude is</p>"+
        equation("A = n P δM / (2π × 32)")+
        "<p>"+link("#SS.4.2","Disk scaling")+" · "+link("#SS.4.5","Shadow taper")+" · "+
        link("#SS.6.8","Signed latitude")+" · "+link("#SS.6.20","Internal contact")+"</p>")
    body += panel("Daily comparison, 2011–2030",
        table(["Component","From Swiss measurements","Swiss reference"],[
            ("Evection",f'{bands["iv_proxy_deg"]:.6f}° via IV.2',f'{bands["swiss_longitude_deg"]:.6f}° longitude'),
            ("Inclination",f'{bands["arc_inclination_deg"]:.6f}° via two directions',f'{bands["pole_inclination_deg"]:.6f}° pole')])+
        "<p>Swiss supplied the test frequencies and observations. The disk method misses about half the evection amplitude. The daily inclination check compares two calculations on the same ephemeris.</p>")
    rows = [(label,count,f'{events[key+"_mae_arcsec"]:.4f}″',f'{events[key+"_max_error_arcsec"]:.4f}″')
            for label,count,key in [("Fixed radius",events["chord_count"],"chord"),
                                    ("Signed offsets",events["n"],"signed"),
                                    ("Offsets and timing",events["n"],"timed"),
                                    ("Absolute positions control",events["n"],"tilt")]]
    body += panel("Reconstructing local inclination at lunar eclipses, 1500–2030",
        table(["Input","Events","Mean absolute error","Maximum error"],rows)+
        f'<p>The fixed-radius assumption failed at {events["outside_radius"]+events["same_side"]} events. Signed offsets and elapsed time let us retain all events.</p>'+
        f'<p>The {recent["n"]} eclipses in 2011–2030 sampled a tilt half-range of {recent["pole"]["half_range_deg"]:.5f}°. The daily half-range was {daily["pole"]["half_range_deg"]:.5f}°. Eclipse selection misses most of the variation.</p>'+
        "<p>"+link("examples/ss_lunar_amplitudes.json","1860 example")+" · "+link("data/amplitude-summary.json","Results")+
        " · "+link("data/amplitude-eclipses.csv","Eclipse CSV")+" · "+link("data/amplitude-daily.csv","Daily CSV")+
        " · "+link("data/LUNAR_AMPLITUDES.md","Derivation and references")+"</p>")
    body += report_block(root/"research/siddhantic-obliquity/LUNAR_AMPLITUDES.md","Methods, limitations and references")
    return page("obliquity-lunar-amplitudes","Lunar amplitudes",body,
                "How much of the Moon’s motion can we recover from an eclipse diagram?",GROUP)


def axes_page(root, page, panel, link, equation, callout, report_block):
    report = json.loads((root/"benchmarks/ss-lunar-axes/summary.json").read_text())
    periods = report["ss"]["candidate_periods_days"]
    bands = report["fixed_frequency"]
    body = panel("What the source clocks determine",
        "<p>Chapter XII gives four circuit lengths. The Sun and its opposite shadow in Chapter IV define an axis. Because alignment repeats after a half-turn, we test twice the elongation against the lunar anomaly.</p>"+
        equation("D = Moon − Sun     M = Moon − apogee − 180°")+
        table(["Candidate","Angle","Period"],[
            (name,angle,f'{periods[key]:.5f} days') for name,angle,key in (
                ("Evection","2D − M","evection"),("Opposite combination","2D + M","mirror"),
                ("Sun and node","2(Sun − node)","solar_node_axis"))])+
        "<p>"+link("#SS.4.6","Sun and shadow")+" · "+link("#SS.12.83","Angular rates")+" · "+
        link("#SS.13.12","Orbital circles")+"</p>")
    body += callout("What remains unknown",
        "The proposed periods follow from the chosen symmetries and the SS rates. The amplitudes below come from Swiss data. No measured coefficient enters the native calculation.")
    rows = [(name,*(f'{bands[part][key]:.5f}°' for part in ("first","second","full")))
            for name,key in [("Evection","mixed_evection_deg"),("Opposite combination","mixed_mirror_deg"),
                             ("Mutual inclination","tilt_axis_deg")]]
    body += panel("Swiss amplitudes at the proposed periods",
        "<p>Four timed directions cancel uniform drift and terms that depend only on anomaly or only on the solar axis. We test the remaining signal on 7,305 daily samples.</p>"+
        table(["Signal","2011–2020","2021–2030","Combined"],rows))
    daily = report["daily_tilt"]
    body += panel("Changing inclination from two observed arcs",
        "<p>Two geocentric directions give a local plane for each body. We compare their mutual tilt with Swiss velocity vectors and with the lunar plane relative to the ecliptic of date.</p>"+
        table(["Daily comparison","Result"],[
            ("Mean error against velocity poles",f'{daily["mae_arcsec"]:.5f}″'),
            ("Mean difference from ecliptic inclination",f'{daily["vs_ecliptic_mae_arcsec"]:.3f}″'),
            ("Ecliptic inclination range",f'{daily["ecliptic_min_deg"]:.5f}° to {daily["ecliptic_max_deg"]:.5f}°'),
            ("Mean error after one solar–node cycle",f'{bands["full"]["tilt_repeat_mae_arcmin"]:.4f}′')])+
        "<p>The position and velocity channels share one ephemeris. This checks the geometry of a reconstruction from observations.</p>"+
        "<p>"+link("examples/ss_lunar_axes.json","Example inputs")+" · "+link("data/axes-summary.json","Results")+
        " · "+link("data/axes-daily.csv","Daily CSV")+" · "+link("data/axes-solstices.csv","Solstice CSV")+
        " · "+link("data/LUNAR_AXES.md","Sources")+" · "+link("#obliquity-lunar","Lunar audit")+"</p>")
    body += report_block(root/"research/siddhantic-obliquity/LUNAR_AXES.md","Derivation, limitations and references")
    return page("obliquity-lunar-axes","Evection and lunar inclination",body,
                "Test the lunar orbital periods implied by the Sun–shadow axis and the line of nodes.",GROUP)


def lunar_page(root, page, panel, link, equation, callout, report_block):
    audit = json.loads((root/"benchmarks/ss-lunar-orbit/summary.json").read_text())
    reference = audit["solstices"]["ranga"]
    daily = audit["daily_2011_2030"]["ranga"]
    body = panel("Three lunar cycles",
        "<p>The Moon moves relative to its apsis, its ascending node and the Sun. The apsis advances and the node regresses. The three relative motions give different periods.</p>"+
        equation("Latitude = 270′ × J(true Moon − node) / 3438")+
        equation("Elongation = (true Moon − true Sun) mod 360°")+
        "<p>"+link("#SS.1.33","Apsis and node")+" · "+link("#SS.2.47","Anomalistic motion")+" · "+
        link("#SS.2.57","Lunar latitude")+" · "+link("#SS.2.66","Tithi")+"</p>")
    fields = [("Mandocca from Sun","mandocca_sun_error_deg","°"),
              ("Pāta from Sun","pata_sun_error_deg","°"),
              ("Elongation","phase_error_deg","°"),
              ("Vikṣepa","viksepa_error_arcmin","′"),
              ("Relative bhukti","relative_bhukti_error_arcmin_day","′/day"),
              ("Next day, fixed speed","frozen_bhukti_error_arcmin","′"),
              ("Next day, recomputed","following_day_error_arcmin","′")]
    rows = [(name,*(f'{series["errors"][key]["mae"]:.4f}{unit}' for series in (reference,daily)))
            for name,key,unit in fields]
    body += panel("Mean absolute error against Swiss Ephemeris",
        "<p>Raṅganātha readings at 1,062 solstices from 1500 through 2030 CE and on 7,305 daily samples from 2011 through 2030 CE.</p>"+
        table(["Quantity","Solstices","Daily grid"],rows))
    body += callout("Where the source limits matter",
        f'Swiss latitude exceeds the SS limit of 270′ at {reference["outside"]["latitude_excess_arcmin"]} solstices. '
        f'At {reference["outside_any_position_or_advance"]} solstices at least one of the longitude, latitude or one-day motion bounds fails.')
    body += panel("Timing the same tithi boundary",
        "<p>Recomputing the Sun, Moon and node closes the internal angular gap. The mean timing error against Swiss increases, so both answers remain available.</p>"+
        table(["Calculation","Mean absolute time error"],
              [(title,f'{reference["errors"][key]["mae"]:.2f} min') for title,key in
               [("II.66 linear","linear_error_minutes"),("Repeated positions","refined_error_minutes")]])+
        "<p>"+link("examples/ss_lunar_orbit.json","Input JSON")+" · "+link("data/lunar-summary.json","Metrics")+
        " · "+link("data/lunar-ranga.csv","Raṅganātha CSV")+" · "+link("data/lunar-gretil.csv","GRETIL CSV")+
        " · "+link("data/LUNAR_ORBIT.md","Source notes")+"</p>")
    body += report_block(root/"research/siddhantic-obliquity/LUNAR_ORBIT.md","Read the derivation and limits")
    return page("obliquity-lunar","Lunar orbit and tithi",body,
                "How mandocca, pāta and vikṣepa affect the Moon’s motion relative to the Sun.",GROUP)


def kapala_page(root, page, panel, link, equation, callout, report_block):
    folder = root/"research/siddhantic-obliquity"
    result = json.loads((folder/"KAPALA.json").read_text(encoding="utf-8"))
    gauge = result["gauge"]
    geom = gauge["conditional_hemisphere"]
    body = panel("What the gold pin fixes",
        "<p>SS XIII.23 gives the bowl’s timing. The commentary specifies the gold pin by weight and length. Those two measurements give its weight per unit length. Turning that value into an aperture needs additional information about the pin.</p>"+
        table(["Quantity","Value"],[
            ("Gold pin","10/3 māṣas over 4 aṅgulas"),
            ("Weight per unit length",gauge["pin_linear_weight_masha_per_angula"]+" māṣa per aṅgula"),
            ("Nominal water throughput",gauge["nominal_water_pala_per_prana"]+" pala per prāṇa"),
            ("Water at half depth, ideal hemisphere",geom["water_at_half_depth_pala"]+" palas")])+
        "<p>"+link("#SS.13.23","SS XIII.23")+" · "+link("#obliquity-instruments","Clock and gnomon")+"</p>")
    body += panel("One constraint on aperture and speed",
        equation("d² × v = "+geom["diameter_squared_times_mean_speed_angula3_per_prana"]+" cubic aṅgulas per prāṇa")+
        "<p>Assume a full hemispherical interior of radius 6 aṅgulas, a circular hole and a 360-prāṇa fill. Dividing the bowl volume by the hole area cancels the circle factor. A smaller aperture requires a higher mean speed for the same filling time.</p>"+
        "<p>The pin calculation gives exactly this same constraint when the unknown material scales are eliminated. The two routes share the bowl capacity and period. They give no separate gravity measurement.</p>")
    rows = []
    for title,r in zip(("Number words","Raṅganātha recurrence"),result["results"]):
        check = r["synthetic_check"]
        lo,hi = check["clock_tilt_deg"]
        low,high = check["conditional_balance_ratio"]
        rows.append((title,f"{lo:.6f}° to {hi:.6f}°",f"{low:.6f} to {high:.6f}"))
    body += panel("A clock test that cancels the common rate",
        equation("Time asymmetry = (day count − night count) / (day count + night count)")+
        "<p>The same factor multiplying both counts leaves this ratio unchanged. If the clock runs differently at night, the cancellation fails. At the equator equal day and night counts cannot distinguish different tilts.</p>"+
        "<h3>Synthetic test using a 24° input</h3>"+
        table(["Sine table","Recovered tilt interval","Required lunar / solar weight"],rows)+
        "<p>These intervals use exact simulated counts and the SS solar-day bounds. Doubling both counts leaves the inferred tilt unchanged and doubles the inferred flow. The last column shows what would balance opposed polar moments under the assumed geometry.</p>")
    body += callout("What remains unknown",
        "The source gives no calibrated relation from filling time to gravitational strength, no external moment weights and no dated sequence establishing a change in tilt.")
    body += "<p>"+link("examples/ss_kapala.json","Input JSON")+" · "+link("data/KAPALA.json","Calculations")+" · "+link("data/KAPALA.md","Sources and derivation")+"</p>"
    audit = json.loads((root/"benchmarks/ss-solar-clock/summary.json").read_text())
    metrics = audit["metrics"]
    stages = [("Original clock","ranga_previous"),("Daily solar motion","ranga_own_period"),
              ("Relative turn","ranga_turn_table"),("Geometric shadow","ranga_turn_shadow"),
              ("Chord inversion","relative_turn"),("Moving Sun with turning time","ranga_moving")]
    errors = [(title, f'{metrics[key+"_error_arcsec"]["mae"]:.4f}″') for title,key in stages]
    body += panel("Solar motion between sunrise and sunset",
        "<p>We tested both solstices in every year from 1500 through 2030 at 24° N, 0° longitude. Swiss Ephemeris supplies ideal times. This measures how accurately the clock recovers tilt from those inputs.</p>"+
        table(["Raṅganātha comparison","Mean absolute error"], errors)+
        "<p>The moving calculation requires the turning time and sunrise interval. Each horizon crossing then has its own declination. The original SS tables and the fixed tilt remain unchanged.</p>"+
        f'<p>The separate Moon–Sun elongation error averages {metrics["ranga_elongation_error_deg"]["mae"]:.3f}°. Lunar motion enters the relative orbital calculation separately from the solar clock.</p>'+
        link("examples/ss_solar_clock.json","Input JSON")+" · "+link("data/solar-clock-solstices.csv","All solstices")+" · "+link("data/solar-clock-summary.json","Error metrics")+" · "+link("data/SOLAR_CLOCK.md","Derivation"))
    body += report_block(folder/"SOLAR_CLOCK.md","Read the orbital and solar clock analysis")
    body += report_block(folder/"KAPALA.md","Read the derivation and uncertainty checks")
    return page("obliquity-kapala","Gold pin and water clock",body,
                "How the pin constrains flow and which clock errors cancel in a solstice measurement.",GROUP)


def instruments_page(root, page, panel, link, equation, callout, report_block):
    folder = root/"research/siddhantic-obliquity"
    result = json.loads((folder/"INSTRUMENTS.json").read_text(encoding="utf-8"))
    clock = result["clock"]
    first, second = result["results"]
    model = first["model_at_xii_68"]
    def interval(pair):
        return f"{pair[0]:.4f}° to {pair[1]:.4f}°"
    body = callout("Evidence status",
        "These are calculated instrument settings. The reviewed passages give no dated pair of solstice shadows. Physical gravity, solar and lunar torque, and the historical rate of tilt change remain open.")
    body += panel("One quarter of the Laṅkā circle",
        "<p>Start at the equinox. One copper bowl cycle measures 360 prāṇas, or 6° of rotation of the globe. The first three signs together take exactly 15 cycles. The individual signs require fractions of a cycle.</p>"+
        table(["Meridian","Duration","Whole bowls","Additional prāṇas"],
              [(f"{r['meridian_from_equinox_deg']}°",f"{r['duration_prana']:,} prāṇas",
                r["whole_cycles"],r["remainder_prana"]) for r in clock["first_quadrant"]])+
        "<p>Raṅganātha’s commentary describes a 60-pala capacity. A complete fill per cycle gives a mean of 1/6 pala of water per prāṇa. The filling rate alone cannot determine the strength of gravity.</p>"+
        "<p>"+link("#SS.3.44","SS III.44")+" · "+link("#SS.13.14","SS XIII.14")+" · "+link("#SS.13.23","SS XIII.23")+"</p>")
    body += panel("Which tilt fits the rising times?",
        "<p>Neither sine table matches all three durations to within half a prāṇa. If the text rounded each duration to the nearest five prāṇas, these ranges fit all three. The rounding convention remains unconfirmed.</p>"+
        table(["Sine table","Conditional tilt range"],
              [(name,interval(r["conditional_nearest_five_tilt_deg"]))
               for name,r in (("Number words",first),("Raṅganātha recurrence",second))])+
        "<p>"+link("#obliquity-ss-inference","How the Laṅkā times were inverted")+"</p>")
    body += panel("What the 12-aṅgula staff and clock would show",
        "<p>Use the fixed 24° geometry of SS XII.68 as a separate check. Positive shadows point north. Values below use the number-word table and give noon shadow lengths in aṅgulas.</p>"+
        table(["Site","Equinox","Northern solstice","Southern solstice"],
              [(site,*(f"{v:.5f}" for v in row["signed_shadows_angula"]))
               for site,row in zip(("Laṅkā","Northern limit"),model["sites"])])+
        equation("Tilt = (southern solstice zenith angle − northern solstice zenith angle) / 2")+
        "<p>At Laṅkā the two solstices give identical day and night lengths. The shadows still separate them. Away from the equator, subtracting the night count from the day count removes the unknown length of the solar day.</p>"+
        "<h3>Clock precision at the northern limit</h3>"+
        table(["Assumed resolution","Range from timing alone"],
              [(name,interval(row["tilt_deg"])) for name,row in zip(
                  ("One bowl","One vināḍī","One prāṇa","Exact calculation"),
                  model["sites"][1]["synthetic_recovery"]["clock_tilt"])])+
        "<p>Each duration has an assumed error of half the indicated unit. The finer divisions test sensitivity. The sources do not demonstrate this timing accuracy for the bowl.</p>")
    body += panel("Can the two turning effects balance?",
        "<p>Place the Sun and Moon at opposite solstitial longitudes on the globe. For hypothetical polar pulls, the radius of each day circle gives a geometric multiplier. The ratio below would cancel their moments in this special alignment.</p>"+
        table(["Lunar latitude","Required lunar / solar weight"],
              [(f"{r['lunar_latitude_deg']:g}°",f"{r['balance_moon_over_sun']:.6f}")
               for r in first["opposed_polar_geometry_at_xii_68"]])+
        "<p>The weights are unknown. A water-driven globe demonstrates rotation but gives no measured torque on Earth.</p>")
    body += "<p>"+link("examples/ss_instruments.json","Input JSON")+" · "+link("examples/ss_instruments_synthetic.json","Synthetic example")+" · "+link("data/INSTRUMENTS.json","All calculations")+" · "+link("data/INSTRUMENTS.md","Sources and input guide")+"</p>"
    body += report_block(folder/"INSTRUMENTS.md","Read the derivation and observation format")
    return page("obliquity-instruments","Laṅkā, shadows and the water clock",body,
                "Connect the Chapter XIII globe to the gnomon and the rising times in Chapter III.",GROUP)


def inference_page(root, page, panel, link, equation, callout, report_block):
    folder = root/"research/siddhantic-obliquity"
    result = json.loads((folder/"SS_INFERENCE.json").read_text(encoding="utf-8"))
    rows = []
    for name, scans in (("Trijyā", result["scans"]), ("Final cosine", result["alternate_scans"])):
        totals = [sum(s["longitude_secant_comparison"].get(k,0) for s in scans)
                  for k in ("same","different","unresolved")]
        rows.append((name, sum(s["identified_classes_recovered_from_latitude"] for s in scans), *totals))
    body = panel("What can the eight motions tell us?",
        "<p>SS II.50–57 uses the same final distance H for speed and latitude. For a fixed planetary phase, a speed gives a predicted latitude. Away from the nodes the calculation also works in reverse.</p>"+
        equation("H = R* (u − m) / (u − v)")+
        equation("β = B J(argument) / H")+
        "<p>Here u is the śīghrocca rate, m the manda-corrected rate and v the signed daily motion. R* is the selected radius. B is the latitude scale. The apparent disk gives a third check on H.</p>"+
        f"<h3>{result['planet_days']:,} planet-days per reading</h3>"+
        "<p>The second column counts labels recovered through latitude. The last three compare the daily motion rule with a second calculation using differences of longitude.</p>"+
        table(["Radius","Recovered","Agree","Differ","Unresolved"],rows)+
        "<p>Six classes occur on this daily grid. The two exact cases, vikalā and samā, have separate arithmetic tests. A change of sign between dates cannot establish the precise instant of a station.</p>"+
        "<p>"+link("#SS.2.13","SS II.13")+" · "+link("#SS.2.50","SS II.50")+" · "+link("#SS.2.57","SS II.57")+" · "+link("#SS.7.14","SS VII.14")+"</p>")
    body += panel("Changing the reference circle",
        "<p>As a geometric test, hold the transverse arc fixed and express it on the smaller śīghra circle. All inputs come from SS I.68–70 and II.36–38.</p>"+
        table(["Planet","SS scale","Circle endpoints","Equivalent angle"],
              [(r["body"].title(),str(r["native_scale_arcmin"])+"′",
                "–".join(map(str,r["sighra_endpoints_deg"]))+"°",
                "–".join(f"{v:.4f}" for v in r["equivalent_deg"])+"°")
               for r in result["conditional_circle_projection"]])+
        "<p>These conditional angles describe a change of scale. The native latitude coefficients remain in use.</p>")
    body += panel("Recovering tilt from Laṅkā rising times",
        "<p>Withhold the 24° value. Invert the first two cumulative rising times separately using each SS sine table. Both boundaries would yield the same angle if the tabular construction were exact at the stated times.</p>"+
        table(["Table","From 1,670 prāṇas","From 3,465 prāṇas","Largest time residual at 24°"],
              [(title,*(f"{v['roots'][0]['tilt_deg']:.5f}°" for v in r["boundary_inverses"]),
                f"{max(map(abs,r['residual_prana'])):.3f} prāṇas")
               for title,r in zip(("Number words","Raṅganātha recurrence"),result["lanka"])])+
        "<p>Neither table fits all three durations within half a prāṇa. Rounding to the nearest five prāṇas would explain the difference. The timings have no observation dates, so the spread supplies no rate of change.</p>"+
        "<p>"+link("#SS.3.42","SS III.42")+" · "+link("#SS.3.43","SS III.43")+" · "+link("#SS.3.44","SS III.44")+"</p>")
    independent = sum(r["moment_directions_independent"] for r in result["polar_geometry"])
    body += panel("Can the Sun and Moon cancel each other’s turning effects?",
        f"<p>In a hypothetical model with pulls at Earth’s poles, the solar and lunar moment directions were independent at {independent} of {len(result['polar_geometry'])} selected epochs. Two nonzero moments along those directions cannot cancel each other. The test supplies neither strength.</p>")
    body += callout("Three quantities remain open",
        "The SS rules tested here leave the magnitude of terrestrial attraction, the net solar and lunar torque, and the physical time law of Earth’s tilt undetermined.")
    body += "<p>"+link("examples/ss_inference.json","Input JSON")+" · "+link("data/SS_INFERENCE.json","Calculations")+" · "+link("data/SS_INFERENCE.md","Methods and references")+"</p>"
    body += report_block(folder/"SS_INFERENCE.md","Read the SS evidence and proofs")
    return page("obliquity-ss-inference","Motion, inclination and Earth’s tilt",body,
                "A test using only the Sūrya Siddhānta and its commentaries.",GROUP)


def gati_page(root, page, panel, link, equation, callout, report_block):
    folder = root/"research/siddhantic-obliquity"
    data = json.loads((folder/"GATI.json").read_text(encoding="utf-8"))
    rows = [p for epoch in data["epochs"] for p in epoch["planets"]]
    example = next(e for e in data["epochs"] if e["kali_day"] == "180")
    body = panel("Eight motions in Kamalākara’s reading",
        "<p>Compare the signed daily motion with zero and the mean. For each moving group, check whether the magnitude of the speed is growing or shrinking.</p>"+
        table(["Daily motion","Growing speed","Shrinking speed"],[
            ("Retrograde","Ativakrā","Vakrā"),("Direct below mean","Mandā","Mandatarā"),
            ("Direct above mean","Śīghratarā","Śīghrā")])+
        "<p>Vikalā marks zero speed at a reversal. Samā means exact equality with mean motion. Parameśvara uses another reading for a return along a previously traversed arc.</p>"+
        "<h3>Five planets on Kali day 180</h3>"+
        table(["Body","Rate in ′/day","Mean in ′/day","Class"],
              [(r["body"].title(), f"{r['rates_arcmin_day'][2]:.4f}",f"{r['mean_arcmin_day']:.4f}",
                (r["class"] or "Undetermined").capitalize()) for r in example["planets"]])+
        f"<p>Across six dates, {sum(bool(r['class']) for r in rows)} of {len(rows)} samples have the same assigned class at one-day and half-day spacing. The rest remain open at those resolutions.</p>"+
        "<p>"+link("#SS.2.12","SS II.12")+" · "+link("#SS.2.13","SS II.13")+"</p>")
    body += panel("Orbital inclination, latitude and nodes",
        "<p>A node marks a crossing of the ecliptic. Its longitude can change while the size of the inclination stays fixed. A latitude coefficient also depends on the scale of the circle used for the projection.</p>"+
        table(["Body","SS and Āryabhaṭa scale","Tantrasaṅgraha node","Siddhāntadarpaṇa epicycle"],
              [(r["body"].title(), f"{r['ss_arcmin']}′",
                "—" if r["tantra_node_deg"] is None else f"{r['tantra_node_deg']}°",
                f"{r['darpana_epicycle_arcmin']}′") for r in data["inclinations"]])+
        "<p>The two inner planets share a 120′ coefficient. Projecting the separate 315′ and 165′ angles over the textual epicycle ranges brackets 120′ for each. This checks compatibility under a proportional projection. The texts leave the exact choice of scale open.</p>"+
        "<p>"+link("#SS.1.68","SS I.68–70")+" · "+link("#SS.2.56","SS II.56–58")+"</p>")
    body += panel("Why the Moon’s peak moves",
        "<p>Hold the corrected lunar node fixed and vary the Moon’s longitude through one circle. The peak can move away from 90°. Compare opposite nodes at the same longitude to cancel the lunar term.</p>"+
        equation("[δ(90°, Ω) + δ(90°, Ω + 180°)] / 2 = 24°")+
        table(["Node","At 90°","Highest declination","Longitude of peak"],
              [(f"{r['corrected_node_deg']:g}°",f"{r['at_90_deg']:.4f}°",
                f"{r['peak_deg']:.4f}°",f"{r['peak_at_deg']:g}°") for r in data["node_sweep"]])+
        "<p>These are limits of the interpolated SS table at fixed node. A dated observation would require the Moon and node to reach the specified positions together.</p>")
    body += callout("What the calculation establishes",
        "The motion and latitude rules account for angular changes. They supply no measured pull strength, distribution of solar and lunar forces, or evolution rule for the angle between the equator and ecliptic.")
    body += "<p>"+link("examples/ss_gati.json","Input JSON")+" · "+link("data/GATI.json","All calculations")+" · "+link("data/GATI.md","Source notes")+" · "+link("#obliquity-dynamics","Force and torque")+"</p>"
    body += report_block(folder/"GATI.md","Read the derivations and textual evidence")
    return page("obliquity-gati","Planetary motion and orbital inclination",body,
                "Compare eight motion classes, six nodal periods and the Moon’s shifting declination limit.",GROUP)


def dynamics_page(root, page, panel, link, equation, callout, report_block):
    folder = root/"research/siddhantic-obliquity"
    result = json.loads((folder/"DYNAMICS.json").read_text(encoding="utf-8"))
    rows = result["epochs"]
    counts = result["boundary_audit"]
    circles = result["mean_circles"]
    body = panel("Which angle changes?",
        equation("ε_SS(t) = A(1397) = 360° / 15 = 24°")+
        "<p>Ayana shifts the longitude of the solstice. The angle between equator and ecliptic stays fixed in the source calculation. The two expressions for 24° use the same traditional value.</p>"+
        table(["SS years since Kali","Ayana","Northern solstice longitude","Maximum declination"],
              [(str(year),r["ayana_deg_exact"]+"°",f"{r['north_solstice_native_longitude_deg']:g}°",
                r["maximum_declination_deg_exact"]+"°") for year,r in zip((0,1800,3600,5400,7200),[rows[0],*rows[4:]])])+
        f"<p>Both ayana signs agreed at all {counts['eligible']:,} eligible boundaries. The calculation excludes {counts['pre_creation_excluded']} earlier boundaries. These model checks do not measure historical tilt.</p>"+
        "<p>"+link("#SS.2.28","SS II.28")+" · "+link("#SS.12.68","SS XII.68")+"</p>")
    body += panel("What orbital travel tells us",
        "<p>The Sun and Moon cover equal distances per day on different mean circles in the SS calculation. Take two equal time steps about one point. Their inward displacement gives a measure of the path’s bending.</p>"+
        table(["Mean circle","Radius in yojanas","Short-step bending in yojanas/day²"],
              [(b.title(),f"{v['radius_yojana']:,.3f}",f"{v['short_step_geometry']['yojana_day2']:,.6f}")
               for b,v in circles.items()])+
        "<p>The Moon’s value is 13.368828 times the Sun’s. That ratio follows from the revolution counts. No measured pull or body mass entered the calculation.</p>"+
        "<h3>Solar calculation at shorter intervals</h3>"+
        table(["Step in days","Complement","Half-chord","Right triangle"],
              [(r["step_days"],*(f"{r[k+'_yojana_day2']:,.4f}" for k in ("complement","half_chord","triangle")))
               for r in circles["SUN"]["centred_differences"]])+
        "<p>All three columns use yojanas per civil day squared. Near zero, direct interpolation of the complement doubles the estimate each time the step halves. The other two methods approach a common value because they use the same first sine segment.</p>")
    body += panel("How geometry enters torque",
        equation("Moment of two polar samples = L_N F_N − L_S F_S")+
        "<p>Assume a pull along each line from a terrestrial pole to the Sun or Moon. The perpendicular distance from Earth's centre to each line gives a lever arm in yojanas.</p>"+
        table(["Kali day","Body","North arm","South arm"],
              [(r["kali_day"],b.title(),f"{r[b]['north_arm_yojana']:.4f}",f"{r[b]['south_arm_yojana']:.4f}")
               for r in rows[:4] for b in ("SUN","MOON")])+
        "<p>The two sample points leave the pull strengths unknown. For a fully symmetric globe, equal pulls at reflected points cancel around each Earth-to-body line. A quantitative result for the actual Earth needs a rule for the external pulls and their distribution.</p>")
    body += callout("Limits of the result","The physical force, solar and lunar torques, and secular evolution of tilt remain undetermined. The zero moment applies only under the stated symmetry assumption.")
    body += "<p>"+link("examples/ss_dynamics.json","Input JSON")+" · "+link("data/DYNAMICS.json","All calculations")+" · "+link("data/DYNAMICS.md","Derivations and references")+"</p>"
    body += report_block(folder/"DYNAMICS.md","Read the source analysis and derivations")
    return page("obliquity-dynamics","Gravity, torque and tilt",body,
                "A test of what can be calculated from the Siddhāntic circles, sine table and solar limits.",GROUP)


def build_pages(root, page, panel, metric, link, callout, equation, report_block,
                native_details, physical_details):
    source_dir = root/"research/siddhantic-obliquity"
    physical_dir = root/"research/physical-obliquity"
    evidence = json.loads((source_dir/"EVIDENCE.json").read_text(encoding="utf-8"))
    data = json.loads((source_dir/"SUMMARY.json").read_text(encoding="utf-8"))
    physical = json.loads((physical_dir/"COMPARISON_SUMMARY.json").read_text(encoding="utf-8"))
    R = {r["id"]:r for r in evidence["records"]}
    pkey = data["native_obliquity"]
    epochs = {r["year"]:r for r in data["key_epochs"]}
    # All comparison values come from the frozen benchmark archives; no
    # recalculation with Swiss or fitted correction enters the site build.
    swiss = {int(r["epoch"].split()[0]):float(r["swiss_mean_deg"])
             for r in physical["historical_key_epochs"] if r["epoch"].endswith(" CE")}
    with (physical_dir/"ANNUAL_1500_2030.csv").open(encoding="utf-8",newline="") as f:
        swiss.update({int(r["epoch"].split()[0]):float(r["swiss_mean_deg"]) for r in csv.DictReader(f)})
    swiss.update({y:r["swiss_mean_deg"] for y,r in epochs.items()})
    e=lambda x:escape(str(x),quote=True)
    p=lambda x:"<p>"+e(x)+"</p>"
    generated=[]
    bm=data["benchmark"]["all_1500_2030"]
    a=data["authentication"]
    overview= '<div class="atlas-metrics">'+metric(dms(pkey["ss_tabular_deg"],0),"Native SS constant")+metric(str(a["independent_observation_families_with_reported_epoch_proxy"]),"Reported observation families")+metric(f'{bm["source_secant"]["rmse_arcsec"]:.3f}″',"Historical model vs Swiss RMSE")+metric("0","Native constants changed")+'</div>'
    overview+=panel("Research chronology",p("Select an astronomer to see their work, source references, original value and our separate derivation. Reported results, reused table values, and source-only procedures are distinguished; a date attached to a book is not necessarily the day of observation.")+
         table(["Astronomer / topic","Epoch or attribution","Recorded value","Evidence role"],
               [(link("#obliquity-ss","Sūrya Siddhānta — native"),"Received text","24°00′00″","Fixed native parameter")]+
               [(link("#obliquity-"+key,name),period,
                 dms(sum(v*factor for v,factor in zip(R[rid]["value_dms"],(1,1/60,1/3600))),0) if rid and R[rid]["value_dms"] else "No independent value",
                 R[rid]["classification"].replace("_"," ").capitalize() if rid else "Qualitative / method evidence")
                for key,name,period,rid,*_ in PROFILES],raw_first=True))
    overview+=panel("Explore the derived research","<p>"+link("#obliquity-ss","Native SS geometry and all epochs")+" · "+link("#obliquity-ss-inverse","SS-only inverse algorithms")+" · "+link("#obliquity-kapala","Gold pin and water clock")+" · "+link("#obliquity-instruments","Laṅkā, shadows and instruments")+" · "+link("#obliquity-ss-inference","SS motion, force and tilt")+" · "+link("#obliquity-gati","Comparative orbital inclinations")+" · "+link("#obliquity-dynamics","Gravity, torque and tilt")+" · "+link("#obliquity-attraction","Earth’s pull and planetary motion")+" · "+link("#obliquity-derived","Historical law, solar/lunar inversions and Swiss results")+" · "+link("#obliquity-laskar","Independent external physical models")+" · "+link("#obliquity-evidence","Evidence register and open authentication gates")+"</p>")
    overview+=callout("Research scope","There is no authenticated raw dated solstice or standstill campaign in the current ledger, and no source-derived physical secular law. Neither the historical secant nor the external model modifies SS constants.")
    generated.append(page("obliquity","Obliquity research",overview,"Parama-krānti: original Siddhāntic geometry, astronomers, observational transmission and derived time-dependent models.",GROUP))

    # Native historical rule and original independent measurement section.
    ss=panel("Native source value",p("The received text gives a fixed maximum declination. Chapter II.28 prescribes the jyā 1397 on radius 3438. The tabular value is 24°; the same ratio interpreted with continuous trigonometry is distinct.")+
       equation("ε_tabular = inverse_jyā(1397) = 24°")+
       equation(f"ε_continuous = asin(1397/3438) = {pkey['ss_continuous_deg']:.10f}°")+
       equation("SS XII.68: 360° / 15 = 24°")+
       '<p class="sanskrit" lang="sa">परमापक्रमज्या तु सप्तरन्ध्रगुणेन्दवः ।<br>तद्गुणा ज्या त्रिजीवाप्ता तच्चापं क्रान्तिरुच्यते ॥ २८ ॥</p>'+
       "<p>"+link("#SS.2.28","SS II.28 in chapter reader")+" · "+link("#SS.12.68","SS XII.68 in chapter reader")+"</p>")
    ss+=panel("Native lunar cycles",table(["Native period","Revolution count","SS solar years","Julian years"],
       [(label,f"{r['revolutions']:,}",f"{r['period_ss_years']:.9f}",f"{r['period_julian_years']:.9f}")
        for label,r in [("Lunar nodal regression",data["native_cycles"]["MOON_NODE"]),("Lunar apsidal revolution",data["native_cycles"]["MOON_APOGEE"])]] )+
       p("The source frequency of the lunar node is relevant to nutation, but SS does not quantify terrestrial torque or the amplitude of axial nutation. The 7,200-year ayana clock is a separate longitude quantity."))
    ss+=native_details
    generated.append(page("obliquity-ss","Sūrya Siddhānta — native obliquity",ss,"Original source constants, trigonometry, signed observations and the native epoch register.",GROUP))

    # New source-only inverse, isolated from the earlier comparative pages.
    report = root/"research/ss-accuracy/OBLIQUITY_INVERSE_V1.md"
    result = json.loads((root/"research/ss-accuracy/OBLIQUITY_INVERSE_FIXTURE.json").read_text(encoding="utf-8"))
    cell = result["feasible_cells"][0]
    inv = '<div class="atlas-metrics">'+metric(cell["obliquity_deg"]["exact"][0]+"°","Recovered native synthetic tilt")+metric(cell["maximum_jya"]["exact"][0],"Recovered maximum jyā")+metric(cell["phase_argument_deg"]["exact"][0]+"°","Recovered ayana argument")+metric(result["phase_cells_checked"],"Native clock cells")+'</div>'
    inv += callout("Source-only boundary","All results on this page use SS and its commentaries only. The sample is synthetic, and the reconstructed amplitude is not substituted for SS's original 1397.")
    inv += panel("Inverse maximum declination",p("II.28 and III.13–19 separate observed declination from the longitude phase. At a known corrected longitude, recover maximum jyā directly; equinox observations constrain phase instead.")+equation("P = R × J(δ) / J(λ + a); ε = A(P)")+
                 equation("R = 3438; J = native jyā; A = native inverse jyā"))
    inv += panel("Independent observation channels",table(["Channel","Native reduction","Source"],
         [("Noon shadow","z = A(R s / √(g²+s²)); δ = φ − z","III.8, 13–18"),
          ("Opposite solstices","ε = (z_S − z_N)/2","III.13–18; XIV.7–10"),
          ("Daylight","c = (D − 10800)/120; J(δ) = J(c) K(δ)/(R q)","II.60–63"),
          ("Graha declination","δ_ecliptic = δ_graha − β","II.56–58")])+
         p("Day D is expressed in native prāṇa, q is the signed equinoctial shadow ratio; graha latitude must be independently determined. The native additive rule is retained."))
    inv += panel("Joint amplitude and phase solver",equation("θᵢ = (θ + 360 dᵢ / C) mod 360; C = CIVIL / 600")+
         equation("aᵢ = σ × 0.3 × signed_bhuja(θᵢ)")+
         equation("R J(δᵢ) = bᵢ P + mᵢ U; U = P θ")+
         p("Partition the rotating clock at the source's turn points and 225-kalā jyā segments. Intersect all observation intervals by exact rational arithmetic; retain every feasible region. No assumed value for P, no external coefficients or data. The phase repeats every 7200 native solar years.")+
         p("A phase modulo this period cannot establish an absolute date or unique birth time. Multiple authenticated epochs would be required for an observed tilt trend."))
    inv += panel("Reproduce the native-only result","<p>"+link("examples/ss_obliquity_inverse.json","Input JSON")+" · "+link("data/OBLIQUITY_INVERSE_FIXTURE.json","Executed result JSON")+" · "+link("https://github.com/JayaKumarPommala/native-ss/blob/feature/native-ss-engine-optimization/optimized/ss_accuracy/obliquity_inverse.py","Standalone module")+"</p>")
    inv += report_block(report,"Full native derivation, test coverage and SS references")
    generated.append(page("obliquity-ss-inverse","SS-only inverse algorithms",inv,"Native shadow, daylight, jyā and ayana observations → maximum declination and seasonal-clock phase.",GROUP))

    generated.append(attraction_page(root, page, panel, link, equation, callout, report_block))
    generated.append(dynamics_page(root, page, panel, link, equation, callout, report_block))
    generated.append(instant_page(root, page, panel, link, equation, callout, report_block))
    generated.append(velocity_page(root, page, panel, link, equation, callout, report_block))
    generated.append(karna_motion_page(root, page, panel, link, equation, callout, report_block))
    generated.append(joint_page(root, page, panel, link, equation, callout, report_block))
    generated.append(mandocca_page(root, page, panel, link, equation, callout, report_block))
    generated.append(turns_page(root, page, panel, link, equation, callout, report_block))
    generated.append(reflection_page(root, page, panel, link, equation, callout, report_block))
    generated.append(inverse_page(root, page, panel, link, equation, callout, report_block))
    generated.append(coupling_page(root, page, panel, link, equation, callout, report_block))
    generated.append(karna_page(root, page, panel, link, equation, callout, report_block))
    generated.append(reverse_page(root, page, panel, link, equation, callout, report_block))
    generated.append(amplitudes_page(root, page, panel, link, equation, callout, report_block))
    generated.append(axes_page(root, page, panel, link, equation, callout, report_block))
    generated.append(lunar_page(root, page, panel, link, equation, callout, report_block))
    generated.append(kapala_page(root, page, panel, link, equation, callout, report_block))
    generated.append(instruments_page(root, page, panel, link, equation, callout, report_block))
    generated.append(inference_page(root, page, panel, link, equation, callout, report_block))
    generated.append(gati_page(root, page, panel, link, equation, callout, report_block))
    for key,name,period,rid,source,derived,formulas,extra_refs in PROFILES:
        row=R.get(rid)
        content='<div class="section-actions">'+link("#obliquity","← Obliquity chronology")+'</div>'
        if row and row["value_dms"]:
            value=sum(v*f for v,f in zip(row["value_dms"],(1,1/60,1/3600)))
            content+='<div class="atlas-metrics">'+metric(dms(value,0),"Source / adopted maximum")+metric(f"{value:.8f}°","Decimal degrees")+'</div>'
        content+=panel("Research and source evidence",p(source))
        calculated=p(derived)+''.join(equation(f) for f in formulas)
        if key in ("brahmagupta","bhaskara","sankara-variya","paramesvara","kamalakara","ranganatha","varahamihira"):
            calculated+='<p>'+link("#obliquity-attraction","Earth’s pull and planetary motion tests")+'</p>'
        if key=="bhudhara":
            q=data["bhudhara_quadrant"]
            calculated+='<p class="sanskrit" lang="sa">पूर्वैः परमक्रान्तिर्वेददृगंशात्मिका लब्धा ।</p>'+table(
                  ["Quantity","Result"],[("Earlier 24° cosine length",f'{q["cosine_lengths_from_ancient_and_modern_values"][0]:.8f}'),
                   ("Newer 23°30′17″ cosine length",f'{q["cosine_lengths_from_ancient_and_modern_values"][1]:.8f}'),
                   ("Angle implied by rounded 55",f'{q["angle_from_rounded_cosine_deg"]:.8f}°')])
        if key=="paramesvara": calculated+='<p>'+link("#obliquity-ss","Native paired-solstice method and all epochs")+'</p>'
        if key in ("ulugh-beg","qushji","jagannatha","jai-singh"):
            calculated+='<p>'+link("#obliquity-derived","See the independent two-point historical law")+'</p>'
        if key in ("aryabhata","nilakantha","jyeshthadeva","varahamihira"):
            calculated+='<p>'+link("#obliquity-derived","See the independent solar/lunar inverse geometry")+'</p>'
        content+=panel("Derived calculations and interpretation",calculated)
        if row and row["value_dms"] and row.get("nominal_year") in swiss:
            year=row["nominal_year"]; data_value=swiss[year]
            # Shared families use the same record/epoch, and the labels below
            # explicitly prevent treating inherited numerical rows as observations.
            content+=panel("Swiss comparison at the recorded nominal label",
                table(["Comparison quantity","Value"],[("Nominal label",f"{year} CE (Jan 1 Gregorian TT comparator)"),("Source/adopted maximum",dms(value)),("Swiss mean obliquity",dms(data_value)),("Source minus Swiss",f"{(value-data_value)*3600:+.2f}″")])+
                p("A comparison at a table, text or reported year label, not a verified observation day. For a transmitted or adopted value it is not an independent accuracy test. No adjustment is applied."))
        if row:
            content+=panel("Evidence classification",table(["Field","Details"],[
              ("Evidence ID",row["id"]),("Classification",row["classification"].replace("_"," ").capitalize()),
              ("Independent family",row["family"]),("Source locator",row["reference"]),
              *([("Site",row["site"]),("Instrument",row["instrument"])] if "site" in row else [])])+p(row["reason"]))
        else:
            content+=callout("Evidence boundary","No independent dated maximum-declination value or source-derived secular tilt law is established in the reviewed passage.")
        reference_labels={
            "SS_NATIVE":["SS II and commentaries","SS XII and commentaries"],
            "ARYABHATA":["Āryabhaṭīya Gītikāpāda 8"],
            "MAHENDRA":["Sarma — instrument catalogue","Sarma — Yantrarāja at Edinburgh","Yantrarāja manuscript catalogue"],
            "SAMARKAND":["SaKHYa — critical edition, pp. 43–44","Kaye — observatory report, pp. 3, 136"],
            "PARAMESVARA":["SS III and Vivaraṇa","Plofker — Kerala observing practice"],
            "NILAKANTHA":["Tantrasaṅgraha, 2011 edition, p. 78","Kerala planetary model study, BASI 26"],
            "BHUDHARA":["Turyayantraprakāśa critical edition","SS Vivaraṇa catalogue p. 99","SS Vivaraṇa catalogue p. 100"],
            "MANIRAMA":["Sarma — Yantrarāja at Edinburgh"],
            "JAGANNATHA":["Kaye — observatory report p. 46","Tukaram — Manuscript Heritage on Astronomy pp. 148–149","Van Dalen — Jai Singh tables p. 42","Candidate Sārakaustubha scan (exact folio unresolved)"],
            "JAI_TABLES":["Van Dalen — Jai Singh tables p. 42"],
        }
        if row:
            labels=reference_labels[row["id"]]
            assert len(labels)==len(row["urls"])
            refs=list(zip(labels,row["urls"]))
        else:
            refs=[]
        refs += extra_refs
        content+=panel("Documents and references","<ul>"+''.join("<li>"+link(u,l)+"</li>" for l,u in refs)+
            "<li>"+link("data/SIDDHANTIC_EVIDENCE.json","Structured source evidence register")+"</li>"+
            "<li>"+link("data/SIDDHANTIC_REPORT.md","Complete comparative research report")+"</li></ul>")
        generated.append(page("obliquity-"+key,name,content,period,GROUP))

    derived=panel("Independent historical secant",
         p("Only two distinct reported-result families are used. The nominal-year interval is not a set of authenticated raw observation dates. The 1438 and 1729 labels independently give 84,617″ and 84,480″.")+
         equation("ε(Y) = [84617 − 137(Y − 1438)/291] / 3600 degrees")+
         equation(f"dε/dY = −13700/291 = {epochs[1729]['rate_arcsec_per_nominal_century']:.8f}″ per nominal century")+
         p("Alternative labels 1436/1438 and 1729/1730 give −47.0790 to −46.5986″ per nominal century. These are sensitivity scenarios, not proven observation-date error bounds."))
    derived+=panel("Annual Swiss mean comparison",table(["Range","Samples","Historical RMSE","Fixed SS RMSE"],
        [(label,str(r["source_secant"]["n"]),f'{r["source_secant"]["rmse_arcsec"]:.6f}″',f'{r["native_fixed"]["rmse_arcsec"]:.6f}″')
         for label,r in [("1500–2030",bm),("1500–1729 interpolation",data["benchmark"]["interpolation_1500_1729"]),("1730–2030 extrapolation",data["benchmark"]["extrapolation_1730_2030"])]] )+
        table(["Year","Historical model","Swiss mean","Residual","Model status"],
           [(str(y),dms(r["mean_proxy_deg"]),dms(r["swiss_mean_deg"]),f'{r["historical_minus_swiss_arcsec"]:+.2f}″',r["status"].capitalize()) for y,r in epochs.items()])+
        "<p>"+link("data/SIDDHANTIC_SUMMARY.json","Complete summary (JSON)")+" · "+link("data/SIDDHANTIC_ANNUAL_COMPARISON.csv","531 annual results (CSV)")+"</p>"+
        p("No Swiss-derived adjustment. The nearly 28″ offset remains. Values after 1729 are explicit demonstration extrapolation, not certified measurements."))
    m=data["ideal_native_lunar_standstill"]; lunar=data["lunar_coordinate_check"]
    derived+=panel("Independent solar and lunar inverse geometry",
        equation("z = atan2(s, g); ε = (z_S − z_N)/2; φ = (z_S + z_N)/2")+
        p("Signed north/south solstice shadows cancel site latitude. The current manuscript ledger has no authenticated raw paired readings.")+
        equation(f"D_major = ε + i = {m['obliquity_deg']+m['inclination_deg']}°; D_minor = ε − i = {m['obliquity_deg']-m['inclination_deg']}°")+
        equation("ε = (D_major + D_minor)/2; i = (D_major − D_minor)/2")+
        equation("sin δ = sin β cos ε + cos β sin λ sin ε")+
        p(f"Modern same-model geometry check: {lunar['samples']} Swiss coordinate samples, {lunar['counts']['UNIQUE']} unique inversions, {lunar['counts']['AMBIGUOUS']} ambiguous. Both branches are kept. This is a mathematical consistency check only, not historical observations.")+
        p("The ideal fixed-plane lunar standstill method requires real dated observations with appropriate parallax, frame, nutation and varying inclination corrections."))
    derived+=panel("Planetary projection",p(data["planetary_projection_identifiability"])+
        equation("ε = acos(s · n); dε/dt = −(ṡ · n + s · ṅ)/sin ε")+
        p("Earth spin-pole and orbital-pole evolution are not reconstructed by the native nodal frequencies alone. No physical law was fitted."))
    generated.append(page("obliquity-derived","Derived historical law & Swiss comparison",derived,"Research calculations independent of the Swiss comparator; historical, geometric and physical outputs are explicitly separated.",GROUP))

    # Earlier external-model table/report remain intact, rehomed under Laskar.
    laskar=panel("Published external secular solutions",p("Laskar (1986) integrates orbital-plane motion and Earth's rotational dynamics. La2004 supplies a reduced 16-term spectral approximation. They are published physical models, not derived from the Siddhāntic values and not fitted to Swiss."))
    laskar+=physical_details
    generated.append(page("obliquity-laskar","Jacques Laskar — external physical research",laskar,"Independent published physical models and Swiss Vondrák comparison, outside the native SS engine.",GROUP))

    ev=panel("Observation gates",'<div class="atlas-metrics">'+metric(a["raw_dated_solar_campaigns"],"Raw solar campaigns")+metric(a["raw_dated_lunar_standstill_campaigns"],"Raw lunar campaigns")+metric(a["independent_observation_families_with_reported_epoch_proxy"],"Reported result families")+'</div>'+
        p("Published critical-edition readings and historical reports are available. Original manuscript folio collation, exact observation day, raw instrument readings, calibration and independent holdout remain open."))
    ev+=panel("Evidence register",table(["Evidence ID","Value","Classification","Family"],
       [(r["id"],dms(sum(v*f for v,f in zip(r["value_dms"],(1,1/60,1/3600))),0) if r["value_dms"] else "Not established",r["classification"].replace("_"," ").capitalize(),r["family"]) for r in R.values()])+
       "<p>"+link("data/SIDDHANTIC_EVIDENCE.json","Full evidence and reference URLs")+" · "+link("data/OBLIQUITY_EVIDENCE_V1.csv","Native SS evidence ledger")+"</p>")
    ev+=panel("Remaining questions",p("Retrieve and collate Bhūdhara's underlying manuscripts and Jagannātha's exact observation folio; find independently dated raw solar and lunar extrema with known site and instrument; determine the dynamical Earth-pole response from adequately authenticated parameters.")+
       p("Ādi Parva's calendrical wheel and cosmological rotation imagery do not establish a quantitative axial-tilt law; these passages remain contextual rather than measuring records."))
    ev+=report_block(source_dir/"REPORT.md","Complete comparative report and references")
    generated.append(page("obliquity-evidence","Obliquity evidence & outstanding research",ev,"Textual provenance, independence, access gaps and the next observational gates.",GROUP))
    assert len(generated)==len(ITEMS)
    return generated
