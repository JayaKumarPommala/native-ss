"""Build a commentary reader and a reproducible calendar audit, without a civil Kali epoch."""
import csv
from datetime import date
from html import escape
from math import gcd
from pathlib import Path

GROUP = 'Commentaries'
ITEMS = [
    ('commentaries', 'Kali 0 and the evidence'),
    ('commentary-ranganatha', 'Raṅganātha'),
    ('commentary-paramesvara', 'Parameśvara'),
    ('commentary-kamalakara', 'Kamalākara'),
    ('commentary-visvanatha', 'Viśvanātha and the copyist'),
    ('kantipura', 'Kāntipura · Viṣṭi at sunrise'),
    ('commentary-burgess', 'Burgess and the appendix'),
    ('commentary-grahas', 'Mean and true conjunctions'),
    ('commentary-calendar', 'Ahargaṇa and weekdays'),
    ('commentary-eclipses', 'Eclipses and dated observations'),
    ('commentary-kali-drift', 'Kali-forward drift experiment'),
]
EDITION = 'https://vishvasa.github.io/jyotiSham/observation/history/hindu/sUrya-siddhAntaH/sarva-prastutiH/'
BOOK = 'https://classicalastrologer.com/wp-content/uploads/2018/04/surya_siddhanta_english.pdf#page='
DAYS = 'Monday Tuesday Wednesday Thursday Friday Saturday Sunday'.split()


def julian_label(jdn):
    # Pure Julian civil calendar inversion. Year 0 denotes 1 BCE.
    c = jdn + 32082
    n = (4*c+3)//1461
    rem = c - (1461*n)//4
    m = (5*rem+2)//153
    year = n - 4800 + m//10
    month = m + 3 - 12*(m//10)
    day = rem - (153*m+2)//5 + 1
    return f'{day} {date(2000, month, 1):%b} {1-year} BCE' if year <= 0 else f'{day} {date(2000, month, 1):%b} {year} CE'


def trace_calendar(rows, out):
    from ss_accuracy import exact
    # I.45–52. The first creation day is Sunday. No absolute epoch or JD axis is read.
    years = exact.elapsed_creation()['kali_start_since_creation']
    start = exact.ahargana(years, 0, 0)['civil_days']
    weekday = DAYS[(start-1) % 7]
    traces = []
    for case in rows('DAY_CHECKS_14.csv'):
        day = date.fromisoformat(case['date'])
        y, m, t = (int(case[key]) for key in ('kali_years', 'months', 'tithis'))
        elapsed = exact.ahargana(years+y, m, t)['civil_days'] - start
        printed = int(case['printed_kali_days'])
        assert elapsed == int(case['engine_kali_days'])
        variants = [('Literal inputs', elapsed)]
        if day.isoformat() == '1854-05-26':
            # The appendix explicitly returns from the following sunrise to the preceding one.
            variants.append(('Preceding sunrise, appendix p. 362', printed-1))
        if printed != elapsed:
            variants.append(('Printed day, appendix p. 340', printed))
        for why, count in variants:
            civil = day.toordinal() + 1721425  # Gregorian ordinal to noon JDN
            origin = civil - count
            traces.append(dict(gregorian=day.isoformat(), source=case['source'], years=y,
                months=m, elapsed_tithis=t, reading=why, raw_days=elapsed, printed_days=printed,
                days_used=count, civil_jdn=civil, origin_jdn=origin, julian=julian_label(origin),
                origin_weekday=DAYS[origin%7], weekday_matches_ss=DAYS[origin%7]==weekday,
                independent_observation=False))
    with (out/'data'/'kali-calendar-trace.csv').open('w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=traces[0])
        writer.writeheader()
        writer.writerows(traces)
    return start, weekday, traces


def table(headers, rows):
    head = ''.join(f'<th scope="col">{escape(h)}</th>' for h in headers)
    body = ''.join('<tr>'+''.join(f'<td data-label="{escape(h)}">{escape(str(x))}</td>'
                   for h, x in zip(headers, row, strict=True))+'</tr>' for row in rows)
    return f'<div class="table-wrap"><table><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div>'


def colophon_check(start, year):
    """Check the copyist's Tuesday and tithi in relative SS days only."""
    from ss_accuracy import exact, ss_only
    from fractions import Fraction

    def rising(lo, hi, residual):
        if not residual(lo) < 0 < residual(hi):
            raise ValueError('Missing upward crossing in the colophon check')
        while hi-lo > Fraction(1, 86400):
            mid = (lo+hi)/2
            if residual(mid) < 0:
                lo = mid
            else:
                hi = mid
        return float((lo+hi)/2)

    def longitude(t, body):
        return ss_only.planet_state(t, body, witness, motion_radius='TRIJYA')['true_longitude_deg']

    def tithi_boundary(t, angle):
        return (longitude(t, 'MOON')-longitude(t, 'SUN')-angle+180) % 360-180

    checks = []
    for witness in ('GRETIL_NUMBER_WORDS', 'RANGANATHA_RECURRENCE'):
        base = Fraction(year*exact.CIVIL, exact.MY)
        ingress = rising(base+250, base+290, lambda t: longitude(t, 'SUN')-270)
        # Bracket the nearby dark fourteenth without using its weekday to choose a day.
        d = int(ingress)
        begin, end = [rising(Fraction(d+15), Fraction(d+23),
                             lambda t: tithi_boundary(t, angle)) for angle in (336, 348)]
        day = int(begin)+1
        checks.append((witness, ingress, begin, end, day, DAYS[(start+day-1)%7]))
    return checks


def build_pages(out, rows, page, panel, metric, link, callout, verse_links, navcard):
    from ss_accuracy import exact, ss_only
    from ss_accuracy.epoch_rules import BODIES
    start, weekday, traces = trace_calendar(rows, out)
    refs = {r['id']: r['url'] for r in rows('REFERENCES_15.csv')}
    titles = dict(ITEMS)
    pages = []

    def add(key, intro, body):
        i = list(titles).index(key)
        next_key, name = ITEMS[(i+1) % len(ITEMS)]
        footer = '<p class="commentary-next">'+link('#'+next_key, 'Next · '+name)+'</p>'
        pages.append(page(key, titles[key], body+footer, intro, GROUP))

    def sources(verses, *documents):
        return panel('Read the evidence', '<p>'+verse_links(verses)+'</p><ul>'+
                     ''.join('<li>'+link(url, name)+'</li>' for url, name in documents)+'</ul>')

    one = (EDITION+'01/', 'Chapter I · Sanskrit text, commentaries and notes')
    three = (EDITION+'03/', 'Chapter III · signs, quadrants and the shadow test')
    notes = (EDITION+'14/', 'Additional note 12 and the eclipse calculations after Chapter XIV')
    kali, saka, vikrama = 4905, 1726, 1861
    checks = colophon_check(start, kali)
    gap = kali-saka
    vs_gap = kali-vikrama
    year = 78-gap
    result = f'{1-year} BCE'
    descriptions = [
        'Read the distinction between a calculated mean and a visible position.',
        'Trace the lunar apogee, node and the positive 14° ayana example.',
        'Follow four quadrants and see why the direction changes at Kali 1800.',
        'Compare the three era labels in the Kāntipura copying note.',
        'Trace the 11-minute gap and compare six other dated commentary records.',
        'Separate the backward-calculation hypothesis from the original verses.',
        'Recompute the recurrence and all seven corrected longitudes.',
        'Inspect every dated input, weekday and Julian calendar result.',
        'Check the 1854 and 1860 calculations and the limits of the evidence.',
        'Compare Kali-forward Sun–Moon drift against a held-out modern ephemeris.',
    ]
    add('commentaries', 'What does Kali 0 mean, and how securely can we date it?',
        callout('A calendar date and a physical event are different claims',
                'The commentaries support a mean conjunction. A copyist’s era labels and the worked calendar recover the traditional date. None of the dated examples examined records a seven-graha sighting at Kali 0.')+
        '<div class="atlas-metrics">'+metric(result, 'Year from the era comparison')+
        metric(weekday, 'Weekday from SS I.51–52')+metric('0°', 'Seven mean longitudes')+
        metric('11.71°', 'Corrected span · Raṅganātha table')+'</div>'+
        '<div class="topic-grid">'+''.join(navcard(label, desc, '#'+key,
         'Text and interpretation' if key not in ('commentary-grahas', 'commentary-calendar', 'commentary-eclipses', 'commentary-kali-drift') else 'Reproduce the calculation', str(i+1))
         for i, ((key, label), desc) in enumerate(zip(ITEMS[1:], descriptions, strict=True)))+'</div>'+
        panel('How to read the evidence', '<p>Start with the Sanskrit verse. Follow the links to its translation and formulas, then compare the named glosses. A copying date dates the manuscript. An eclipse prediction tests a calculation. Only a separately recorded sighting can test an observed event.</p><p>'+
              link('#corpus', 'Browse all 500 verse records')+' · '+link('#library','Source audit')+' · '+link('#issues','Issue ledger')+'</p>'))

    add('commentary-ranganatha', 'Gūḍhārthaprakāśaka · What is equal at the beginning of Meṣa?',
        panel('SS I.57 · End of Kṛta', '<blockquote lang="sa">अस्मिन् कृतयुगस्यान्ते सर्वे मध्यगता ग्रहाः ।<br>विना तु पातमन्दोच्चान् मेषादौ तुल्यताम् इताः ॥</blockquote>'
              '<p>At the end of Kṛta the seven grahas have equal mean longitudes at the start of Meṣa. The verse excludes the nodes and apsides.</p>')+
        panel('A shorter calculation', '<p>Raṅganātha reads I.56 as counting from the start of Tretā. His gloss on I.57 explains equality through calculated longitudes and completed revolutions. The verse itself names the end of Kṛta. The recurrence supplies the link to Kali.</p><p>'+
              link('#commentary-grahas','Compare both epochs and the intermediate return')+'</p>')+
        sources('SS.1.56; SS.1.57; SS.1.58; SS.2.43', one, (refs['RT'],'Raṅganātha · commentary transcription')))

    add('commentary-paramesvara', 'Vivaraṇa · Which quantities carry across the epoch?',
        panel('SS I.24 and I.57', '<blockquote lang="sa">अस्मिन्पक्षे कलियुगादौ सर्वे ग्रहाः मीनान्तं गताः स्युः ।</blockquote>'
              '<p>Under this reckoning the grahas reach the end of Mīna as Kali begins. Parameśvara carries forward three signs for the lunar apogee and six for the ascending node. The word <i>dhruva</i> in the discussion of apsides and nodes denotes a starting value used in computation.</p>')+
        panel('SS III.11 · A calculated checkpoint', '<p>Parameśvara describes comparing the Sun inferred from a midday shadow with the calculated Sun. The example for 4,533 elapsed Kali years gives about +14°. The existing rule yields +13°59′42″. The passage gives no paired shadow measurement, site and independently dated instant.</p>')+
        sources('SS.1.24; SS.1.57; SS.3.11; SS.3.12', one, three, (refs['PS'],'K. S. Shukla edition of the Vivaraṇa')))

    add('commentary-kamalakara', 'Sauravāsanā · The phase advances as the displacement reverses.',
        panel('Bhujā and the four quadrants', '<p>In the gloss on III.10 each quadrant covers 90° of the argument. The folded arc, bhujā, reaches 90° and then decreases. Multiplying by three tenths gives the magnitude of ayana. The side of the origin determines the sign.</p>'+
              table(['Kali years','Phase','Signed correction'],[
                  ('0–1800','0° → 90°','0° → −27°'),('1800–3600','90° → 180°','−27° → 0°'),
                  ('3600–5400','180° → 270°','0° → +27°'),('5400–7200','270° → 360°','+27° → 0°')]))+
        panel('What changes at the turn?', '<p>Kali years 1799, 1800 and 1801 give −26.985°, −27° and −26.985°. The rate reverses while the angle stays continuous. The completed cycles contribute no extra rotation to add at Kali 0.</p>'
              '<p>The earlier seasonal audit found a 57.48° average difference against an external reference over four crossings. That number is not a textual constant or an input to the date calculation. The separate R94 eclipse profile uses the opposite sign. Both signs give zero at Kali 0.</p>')+
        sources('SS.3.9; SS.3.10; SS.3.11; SS.3.12; SS.14.7; SS.14.10', three,(refs['KP'],'Kamalākara · printed commentary')))

    # Use the same assessment in the atlas and the offline reader.
    report = Path(__file__).with_name('kantipura.html').read_text(encoding='utf-8')
    body = report.partition('<main>')[2].partition('</main>')[0]
    if not body or '</main>' not in report:
        raise ValueError('Missing Kāntipura assessment')
    (out/'kantipura.html').write_text(report, encoding='utf-8')
    add('commentary-visvanatha', 'Gahanārthaprakāśikā · Three era labels in one copying note',
        '<p>'+link('#kantipura', 'Kāntipura · Why is Viṣṭi 11 minutes early?')+'</p>'+
        panel('Kāntipura · NAK 5/631, B 355-15', '<p>The catalogue transcribes the colophon after the close of Chapter XI. The copyist gives Vikrama Saṃvat 1861, Śaka 1726 and 4905 elapsed Kali years. The colophon also mentions Māgha, dark fortnight day 14 and Tuesday. These details describe copying the commentary.</p>'
              '<blockquote lang="sa-Latn">śāke 1726 etat kaliyugagatavarṣe 4905</blockquote>')+
        panel('Recovering the traditional year', table(['Source of era conversion','Elapsed difference','Astronomical year'],[
            ('Śaka beginning in 78 CE', f'4905 − 1726 = {gap}', f'78 − {gap} = {year}'),
            ('Vikrama beginning in 58 BCE', f'4905 − 1861 = {vs_gap}', f'−57 − {vs_gap} = {-57-vs_gap}')])+
            f'<p>Astronomical year zero is 1 BCE, so year {year} is {result}. This comparison uses the era starts in Burgess’s additional note 12 and treats the labels as comparable year counts. Solar and lunisolar years can start on different days.</p>')+
        panel('Does the weekday agree with the lunar date?',
              '<p>The copying note gives Tuesday, dark fourteenth and a solar count of 19 in Māgha. Taking Māgha to start at Makara ingress, both SS sine tables put the Sun–Moon elongation between 336° and 348° across this Tuesday midnight. Times below are elapsed SS days on the reference meridian.</p>'+
              table(['Sine table','Makara ingress','Dark fourteenth','Midnight within it'],
                    [(w.split('_')[0].title().replace('Ranganatha','Raṅganātha'), f'{ing:,.3f}',
                      f'{lo:,.3f} to {hi:,.3f}', f'{d:,} · {wd}') for w,ing,lo,hi,d,wd in checks])+
              f'<p>The earlier check added nineteen 24-hour periods to ingress and reached day {checks[0][1]+19:,.3f}. That count differs from the solar degrees defined in XIV.</p>'+
              '<p>The midnight test identifies the weekday and tithi. A karaṇa changes within a tithi, so the copying time requires the separate Kāntipura analysis.</p>')+
        callout('One record, two calculations','Both subtractions share a copyist and an era convention. The note can support a traditional year. It cannot establish an exact midnight or an ancient observation.')+
        sources('SS.1.48; SS.1.51; SS.2.66; SS.2.67; SS.2.68; SS.2.69; SS.14.9; SS.14.10; SS.14.12; SS.14.13; SS.14.18; SS.14.19', (refs['N16'],'Catalogue transcription · end of Chapter XI and copying note'),notes))

    add('kantipura', 'Was Viṣṭi recorded at sunrise? · NAK 5/631 · Kali 4905',
        '<p>'+link('kantipura.html', 'Open the standalone assessment')+' · '+
        link('#commentary-visvanatha', 'Compare the three eras')+' · '+
        link('#issue-KTP-02', 'View the timing issue')+'</p>'+body)

    add('commentary-burgess','Translation and notes · How was the starting date chosen?',
        panel('Three different questions',table(['Question','Finding'],[
            ('Does the model give a mean conjunction?','Yes. The revolution counts force a common return.'),
            ('Did observers see all seven at one longitude?','The examined passages provide no contemporary report of that event.'),
            ('Did astronomers calculate backward?','Burgess proposes this in his notes on I.29–34. He does not supply the original calculation that selected the date.')]))+
        panel('Where the date enters', '<p>The translation places the traditional epoch at midnight on the Ujjayinī meridian. Its worked example connects January 1860 to a particular Kali year, month and tithi. Reversing that correspondence recovers the calendar convention even when the target date is withheld.</p><p>'+
              link('#commentary-calendar','Inspect the complete date calculation')+'</p>')+
        sources('SS.1.29; SS.1.34; SS.1.48; SS.1.56',one,notes,(BOOK+'87','Burgess · calendar example, PDF p. 87')))

    counts = [v for k,v in exact.REV.items() if k not in ('MOON_NODE','MOON_APOGEE')]
    period = exact.MY // gcd(*counts)
    planets = []
    for name in BODIES:
        state = ss_only.planet_state(0, name, 'RANGANATHA_RECURRENCE', motion_radius='TRIJYA')
        planets.append((name.title(), f"{state['mean_state']['mean_longitude_deg']}°",
                        f"{float(state['true_longitude_deg']):.6f}°"))
    add('commentary-grahas', 'Madhyama and sphuṭa · What can a conjunction establish?',
        panel('Why the mean positions recur', f'<p>The greatest common divisor of the seven mean revolution counts and the two inner śīghrocca counts is {gcd(*counts)}. Divide the {exact.MY:,} years of a mahāyuga by this divisor to get {period:,} years per common return. Tretā and Dvāpara together span two such returns.</p>'+
          table(['Boundary','Seven means','Lunar apogee','Lunar node'],[
              ('End of Kṛta','0°','270°','180°'),('One return later','0°','180°','0°'),('Kali 0','0°','90°','180°')]))+
        panel('Applying Chapter II at Kali 0', '<p>The Raṅganātha sine table yields the following model positions. The corrections separate the grahas even at day zero.</p>'+
              table(['Graha','Mean','Corrected'],planets)+
              '<p>The smallest arc containing the seven is 11.7072° with this table and 11.7054° with the GRETIL number-word table. These are model results. Neither calculation needs a Julian date.</p>')+
        sources('SS.1.29; SS.1.30; SS.1.31; SS.1.32; SS.1.57; SS.1.58; SS.2.43; SS.2.44; SS.2.45',one,(EDITION+'02/','Chapter II · corrections')))

    jan = next(x for x in traces if x['gregorian']=='1860-01-01')
    add('commentary-calendar','Count elapsed civil days first. Attach a calendar label only at the end.',
        panel('1 · Determine the weekday',f'<p>From the completion of creation, I.45–52 gives {start:,} elapsed civil days at Kali 0. Dividing by seven leaves {start%7}. Counting from Sunday as zero gives <strong>{weekday}</strong>. The weekday alone repeats every seven days.</p>')+
        panel('2 · Reverse the January example',f'<p>Burgess assigns 1 January 1860 to 4,960 completed Kali years, nine months and seven elapsed tithis. The SS intercalation and omission rules yield {start+jan["days_used"]:,} days since creation. The difference is {jan["days_used"]:,} days since Kali began.</p>'
           f'<div class="equation">{jan["civil_jdn"]:,} − {jan["days_used"]:,} = {jan["origin_jdn"]:,}</div>'
           f'<p>The first number is the Julian day number for 1 January 1860 Gregorian. Converting the difference to the Julian calendar gives <strong>{jan["origin_weekday"]}, {jan["julian"]}</strong>. Sunday minus {jan["days_used"]:,} days gives the same weekday. The number labels a civil day, with no inferred UTC instant.</p>')+
        panel('3 · Keep each alternative visible',table(['Gregorian date','Reading','Days since Kali','Julian origin','Weekday'],
          [(r['gregorian'],r['reading'],f"{r['days_used']:,}",r['julian'],r['origin_weekday']) for r in traces])+
          '<p>'+link('data/kali-calendar-trace.csv','Download the calculation log (CSV)')+' · '+link('#commentary-eclipses','Why the eclipse rows differ')+'</p>')+
        callout('What this establishes','The calculation does not use the engine’s fixed Julian epoch. Its calendar anchor already associates 1860 with Kali years, so this checks the traditional chronology. Independent observational verification remains open.')+
        sources('SS.1.45; SS.1.48; SS.1.49; SS.1.50; SS.1.51; SS.1.52',one,
                ('data/accuracy-DAY_CHECKS_14.csv','Source inputs and original day counts'),('data/accuracy-BOUNDARIES_15.csv','Reference and local midnight checks')))

    add('commentary-eclipses','What was measured, what was calculated, and which date was used?',
        panel('26 May 1854 · Williamstown, solar eclipse',
              '<p>The appendix uses 3,179 years to the Śaka era, then 1,776 completed years. Its initial count gives Kali day 1,809,900. At sunrise the calculated conjunction has already passed. The author explicitly steps back to the preceding sunrise on printed pp. 362–363. Labelling that sunrise with day 1,809,899 recovers the Friday origin. This step belongs to this example alone.</p>'
              '<p>Coffin’s comparison was published in 1845. It is a prediction for 1854.</p>')+
        panel('6 February 1860 · Washington, lunar eclipse',
              '<p>The appendix prints 1,811,981 days. This agrees with the 36 civil days since 1 January. The stated 14 elapsed tithis give 1,811,982 under the literal rule. The local starting midnight falls in tithi 14, with 13 complete. The reference meridian and Washington reach midnight at different instants. The printed inconsistency remains recorded. The comparison is an almanac calculation.</p>')+
        panel('Other dated material', '<p>The Calcutta examples of 1933 and 1935 use corrected or almanac inputs and are excluded from the derivation. The manuscript notes record copying dates. Parameśvara gives an ayana value by calculation. None supplies an independent timed measurement that fixes Kali 0.</p>'
              '<p>A usable observation would need a separately dated measurement, its site and time convention, and enough information to reproduce the comparison without an assumed Kali year.</p><p>'+
              link('#commentary-calendar','Compare the calendar readings')+'</p>')+
        sources('SS.1.60; SS.1.61; SS.2.66; SS.4.1; SS.5.1',
                (BOOK+'409','Solar calculation and era inputs · printed pp. 356–357'),
                (BOOK+'415','Return to the preceding sunrise · printed pp. 362–363'),
                (BOOK+'392','Lunar calculation · printed pp. 339–340'),notes,
                ('data/accuracy-DATE_REVIEW_13.tsv','Manuscript date register (TSV)'),
                ('data/accuracy-DATE_REVIEW_14.csv','Dated calculations and their provenance (CSV)'),
                ('data/accuracy-ACCURACY15_REPORT.md','Washington midnight assessment')))
    add('commentary-kali-drift','Kali-forward drift · Historical fit and modern holdout',
        panel('Epoch and experiment', '<p>The existing SS calculation starts with mean Sun 0°, mean Moon 0°, solar mandocca 77.13°, lunar mandocca 90° and lunar pāta 180°. It uses its declared nominal Kali epoch; the calendar-to-UT conversion remains an assumption. We compared its Sun-relative angles with cached NASA/JPL geometric vectors, using 1400–1900 for the trend and 2000–2026 for validation.</p>')+
        panel('Results',table(['Quantity','1400–1900 trend','2000–2026 raw RMS','RMS about historical trend'],[
            ('Moon − Sun','+0.03096° per century','1.439°','1.433°'),
            ('Pāta − Sun','+0.5263° per century','4.374°','1.073°'),
            ('Moon − pāta','−0.4954° per century','4.452°','1.783°')])+
            '<p>All residuals are SS minus JPL. The phase trend is small compared with the variation from date to date, so a simple time drift does not resolve the eclipse timing errors. The node comparison mixes SS mean pāta with JPL osculating node and does not identify a single physical rate error.</p>')+
        panel('Swiss-initialized Kali test', '<p>A separate experiment initializes both luminary phases, both mandoccas and the lunar mean node from Swiss at the nominal Kali epoch, without changing SS rates. For 2000–2026 its paired SS phases average about 13 hours before Swiss eclipse maxima. All 40 Swiss umbral lunar eclipses have no SS umbral overlap at the paired SS opposition. Solar checks are instantaneous envelopes, not full visibility predictions.</p><p>In 2027 the source leaves two solar-envelope candidates on 7 March and 31 August. It does not model penumbral lunar eclipses; these candidates are not certified eclipses. The assumed apsis mapping, planes and historical clock still require verification.</p><p>'+link('https://github.com/JayaKumarPommala/native-ss/blob/feature/native-ss-engine-optimization/research/ss-accuracy/SS_SWISS_KALI_FULL_ECLIPSES.md','Read the Swiss-at-Kali experiment')+'</p>')+
        panel('Initialization and clock trace','<p>The same numerical Kali Julian day interpreted as TT instead of UT changes the four 2026 phase comparisons by roughly 22 hours. Swiss gives TT−UT about 21.82 hours at that epoch; neither interpretation is established as historically correct. Substituting the osculating node changes the source lunar latitudes by about 4–5 arcminutes but does not change phase times.</p><p>Initialization errors now enter the structured log. Swiss mean-node and mean-apogee values use a separate analytical model, so a returned ephemeris-file flag does not certify their extrapolation to 3102 BCE. The discrepancies remain unresolved.</p><p>'+link('https://github.com/JayaKumarPommala/native-ss/blob/feature/native-ss-engine-optimization/research/ss-accuracy/SS_SWISS_KALI_INIT_TRACE.md','Read the frame and clock trace')+'</p>')+
        panel('Ujjain local eclipse check','<p>The Kali clock uses 75°46′ E; the adopted Vedh Shala longitude differs by only 0.28 seconds of mean solar time. This confirms the meridian used for the comparison, while leaving the ancient UT–TT conversion unresolved.</p><p>Swiss predicts that on 3 March 2026 Ujjain sees the lunar eclipse after moonrise, during its partial phase, with a local maximum at 18:33 IST. The Swiss-initialized SS experiment finds no umbral overlap; the native control calculates a global total eclipse but leaves its local visibility unresolved.</p><p>Swiss predicts a partial solar eclipse at Ujjain on 2 August 2027, peaking near 16:37 IST. The native SS control produces a partial candidate, but the initialized experiment finds no event in the matching window. Neither source pipeline certifies actual visibility.</p><p>'+link('https://github.com/JayaKumarPommala/native-ss/blob/feature/native-ss-engine-optimization/research/ss-accuracy/SS_UJJAIN_ECLIPSE_VALIDATION.md','Inspect the Ujjain calculations and clock')+'</p>')+
        panel('Ujjain contact and horizon trace','<p>For the 3 March 2026 lunar eclipse, the native SS U1–U4 contacts differ from Swiss global umbral contacts by −23.78, −35.40, +4.67 and −6.94 minutes respectively. At Swiss’s modeled moonrise, the source and Swiss geocentric lunar declinations are +21.26° and +6.02°. The difference involves unverified source states, frame and clock assumptions.</p><p>For 2 August 2027, the native SS local solar C1 and C4 candidates are about 49.69 and 74.85 minutes later than the corresponding Swiss local predictions. Source visibility remains unknown; these results do not certify an observable eclipse.</p><p>'+link('https://github.com/JayaKumarPommala/native-ss/blob/feature/native-ss-engine-optimization/research/ss-accuracy/SS_UJJAIN_CONTACTS_AUDIT.md','Compare matching eclipse contacts')+'</p>')+
        panel('Ujjain: ayana sign and recorded-eclipse evidence','<p>The existing R94 ayana sign differs from the earlier Parameśvara checkpoint: at Kali year 4533 the R94 convention gives −13.995°, while the separately declared SUBTRACT convention gives +13.995°, close to the commentary’s calculated +14°. This is conditional on the stated epoch interpretation, not an independently measured shadow.</p><p>At the Swiss-selected Ujjain moonrise instants for 2022 and 2026, the SUBTRACT branch gives lunar declinations of +16.77° and +6.99°, compared with Swiss’s +17.10° and +6.02°. Source lunar latitude and umbral contact times do not change. Actual visibility and the historical clock remain unresolved.</p><p>An Ujjain news report describes activity after the 2022 eclipse; it does not supply an observed contact time. The Indian government’s published Ujjain timing is a prior prediction.</p><p>'+link('https://github.com/JayaKumarPommala/native-ss/blob/feature/native-ss-engine-optimization/research/ss-accuracy/SS_UJJAIN_AYANA_OBSERVATIONS.md','Read the ayana and local evidence trace')+'</p>')+
        panel('Lunar latitude and contact stages','<p>For the 2022 and 2026 Ujjain eclipse cases, native SS opposition precedes Swiss opposition by about 53.11 and 19.64 minutes respectively. Removing those phase differences from the contact comparisons leaves nonuniform duration differences, especially in 2026; no clock correction has been applied.</p><p>At Swiss opposition, the SS Moon–node angle differs by about −4° in both cases. Using the Swiss angle in the unchanged SS 270′ jyā rule explains much of the numerical latitude difference in these two snapshots. This mixed-model sensitivity is not an SS prediction or proof of the node’s physical error: the planes and node definitions differ.</p><p>'+link('https://github.com/JayaKumarPommala/native-ss/blob/feature/native-ss-engine-optimization/research/ss-accuracy/SS_UJJAIN_LUNAR_STAGE_TRACE.md','Inspect the lunar stage trace')+'</p>')+
        panel('Observed Seville eclipse, 2019','<p>On 21 January 2019, an observing team in Seville recorded a lunar impact flash at 04:41:38.09 UT ± 0.01 s and reported that it occurred shortly after eclipse totality began. Under the model’s UT-like clock assumption, the native SS global totality begins about 28 minutes after the flash; Swiss places its start about 22 seconds before the flash.</p><p>The precision belongs to the flash timing, not to an independently timed U2 contact. At the flash, the SS Moon–node angle is −0.53°, compared with +4.00° for the Swiss mean-node reference. Frame and node definitions remain unresolved.</p><p>'+link('https://github.com/JayaKumarPommala/native-ss/blob/feature/native-ss-engine-optimization/research/ss-accuracy/SS_OBSERVED_SEVILLE_NODE_TRACE.md','Read the observed-eclipse node trace')+'</p>')+
        panel('Pāta and Sun in an assumed frame','<p>Using the conditional SUBTRACT ayana convention, the source mean lunar node is about 2.6° ahead of Swiss at the three 2019, 2022 and 2026 eclipse instants, while the source Sun is about 1.4°–1.8° behind. These contribute to the approximately 4° node−Sun difference. The physical SS and Swiss planes are not established as equivalent.</p><p>A descriptive line fitted to 1800–1900 annual node differences was checked against 2000–2026. Its residual fit is not independent observational accuracy, and it was never applied to the SS model. The 2019 flash/contact discrepancy remains unresolved.</p><p>'+link('https://github.com/JayaKumarPommala/native-ss/blob/feature/native-ss-engine-optimization/research/ss-accuracy/SS_PATA_COMMON_FRAME_OBSERVED.md','Inspect the node and Sun decomposition')+'</p>')+
        panel('Which parameter can be identified?','<p>In an isolated sensitivity test, a common longitude-zero rotation cancels from Moon−Sun and node−Sun angles. A node-only probe does not move the existing phase root; Sun, Moon and clock probes affect the relative angles in different but correlated ways. These signatures do not yet identify a unique historical error.</p><p>For 8 November 2022, 20 reported crater entries fall inside the native source totality interval when its nominal clock is treated as UT. None falls inside the Swiss modeled totality interval. Crater entries are not limb contacts, and the reported times do not include quantified uncertainty.</p><p>'+link('https://github.com/JayaKumarPommala/native-ss/blob/feature/native-ss-engine-optimization/research/ss-accuracy/SS_NODE_PARAMETER_IDENTIFIABILITY.md','Read the parameter sensitivity and observation check')+'</p>')+
        panel('Clock and declination closure','<p>At the 2019 observed flash, Swiss’s model TT−UT is about 69.23 seconds. Interpreting the source numerical axis as TT rather than UT changes the source totality-start comparison from 27.97 to 26.81 minutes after the flash. Neither hypothesis establishes the ancient clock.</p><p>Swiss’s own ecliptic-to-equatorial conversion closes numerically in the tested events. An ordered mixed-model declination comparison shows longitude, latitude and obliquity contributions, but it does not authenticate the SS physical plane or identify a unique faulty parameter.</p><p>An independent Ipswich observing report contains eclipse images, but does not supply timestamp uncertainty or independently measured U1–U4 contacts.</p><p>'+link('https://github.com/JayaKumarPommala/native-ss/blob/feature/native-ss-engine-optimization/research/ss-accuracy/SS_ECLIPSE_CLOCK_FRAME_DECOMPOSITION.md','Read clock, frame and observational evidence')+'</p>')+
        panel('Lunar anomaly and eclipse drift','<p>Across 334 Swiss-reference full moons in 2000–2026, the original SS phase residual changes with the source Moon–mandocca angle in both time groups. A fixed source sensitivity probe resembles that pattern, but does not prove a faulty mandocca or justify a correction.</p><p>The two declared jyā tables give the same source window classifications for the four 2018/2022 eclipses. The 2018 total-eclipse mismatch remains unresolved.</p><p>'+link('https://github.com/JayaKumarPommala/native-ss/blob/feature/native-ss-engine-optimization/research/ss-accuracy/SS_LAHIRI_PHASE_ANOMALY_HOLDOUT.md','Read the anomaly, pāta and eclipse checks')+'</p><img src="https://raw.githubusercontent.com/JayaKumarPommala/native-ss/feature/native-ss-engine-optimization/research/ss-accuracy/SS_LAHIRI_PHASE_ANOMALY_HOLDOUT.png" alt="SS lunar anomaly and Swiss reference phase residual" style="width:100%;height:auto">')+
        panel('SS and Swiss Lahiri drift rates','<p>From 1800–2026, the original SS mean-node residual versus the Swiss Lahiri mean node has a descriptive slope of +0.266° per century under the stated clock and frame assumptions. Sun–Moon true-phase slopes vary substantially with the selected interval and sampling.</p><p>No Swiss values initialize SS, and no fitted rate is applied to the engine.</p><p>'+link('https://github.com/JayaKumarPommala/native-ss/blob/feature/native-ss-engine-optimization/research/ss-accuracy/SS_LAHIRI_DRIFT_RATES.md','Read the drift rates, chart and annual data')+'</p><img src="https://raw.githubusercontent.com/JayaKumarPommala/native-ss/feature/native-ss-engine-optimization/research/ss-accuracy/SS_LAHIRI_DRIFT_RATES.png" alt="SS versus Swiss Lahiri modeled lunar node and Sun Moon phase residuals" style="width:100%;height:auto">')+
        panel('Kali clock and four-eclipse gate','<p>Four SS–Swiss opposition errors alternate between early and late. Even the best possible single constant reporting offset leaves at least 70 minutes of error in one of the four model roots. A common tropical-to-Lahiri longitude-zero change leaves the tested relative angles unchanged.</p><p>The SS nominal clock and physical reference-plane equivalence remain unverified; the 2018 eclipse discrepancy is unresolved.</p><p>'+link('https://github.com/JayaKumarPommala/native-ss/blob/feature/native-ss-engine-optimization/research/ss-accuracy/SS_KALI_CLOCK_PLANE_ECLIPSE_GATE.md','Read the clock, frame and four-eclipse gate')+'</p>')+
        panel('Lahiri node and phase ledger','<p>Annual model accounting separates a −13.727° Kali mean-node residual and +17.660° accumulated relative motion, producing +3.933° in 2018 under the stated frame and UT-like clock assumptions. The Kali Sun–Moon phase residual changes sign when the reference numeric time is interpreted as TT.</p><p>The historical cause and eclipse discrepancies remain unresolved; no Swiss state initializes SS and no constants changed.</p><p>'+link('https://github.com/JayaKumarPommala/native-ss/blob/feature/native-ss-engine-optimization/research/ss-accuracy/SS_LAHIRI_NODE_PHASE_LEDGER.md','Read the node, phase and clock ledger')+'</p><img src="https://raw.githubusercontent.com/JayaKumarPommala/native-ss/feature/native-ss-engine-optimization/research/ss-accuracy/SS_LAHIRI_NODE_PHASE_LEDGER.png" alt="Annual lunar-node residual and Sun Moon phase accounting" style="width:100%;height:auto">')+
        panel('Independent Swiss Lahiri backward trace','<p>Swiss Lahiri is sampled independently backward from the 2018 and 2022 opposition dates to the declared Kali 0; the original SS model is evaluated forward from its own source phases. No Swiss state initializes SS.</p><p>Under the common-clock and frame assumptions, the source-minus-Swiss lunar-node residual changes from −13.727° at Kali 0 to about +3.93° at the modern oppositions. Century samples are discrete and do not count revolutions.</p><p>'+link('https://github.com/JayaKumarPommala/native-ss/blob/feature/native-ss-engine-optimization/research/ss-accuracy/SS_SWISS_LAHIRI_BACKWARD.md','Read the independent backward and forward comparison')+'</p><img src="https://raw.githubusercontent.com/JayaKumarPommala/native-ss/feature/native-ss-engine-optimization/research/ss-accuracy/SS_SWISS_LAHIRI_BACKWARD.png" alt="Swiss Lahiri backward sample and original SS forward residual charts" style="width:100%;height:auto">')+
        panel('Swiss Lahiri two-eclipse reverse comparison','<p>Reverse propagation from the Swiss 2018 and 2022 oppositions produces effective Kali pāta values within 0.01° but different effective Sun and Moon phases. Each event-initialized SS cross-test produces a total candidate for the other event while missing its reported image time.</p><p>The clock and common physical plane remain conditional; the inferred values are not authenticated Kali positions.</p><p>'+link('https://github.com/JayaKumarPommala/native-ss/blob/feature/native-ss-engine-optimization/research/ss-accuracy/SS_LAHIRI_TWO_ECLIPSE_REVERSE.md','Compare the Swiss values and reverse cross-tests')+'</p>')+
        panel('2018 and 2022 finite acceptance','<p>All 32 original-versus-Lahiri-seeded starting-value combinations were tested with unchanged source rates. None produces totality in the tested 2018 window; the original SS baseline gives a 2022 total candidate. The historical clock and reference plane remain conditional.</p><p>'+link('https://github.com/JayaKumarPommala/native-ss/blob/feature/native-ss-engine-optimization/research/ss-accuracy/SS_LAHIRI_ECLIPSE_ACCEPTANCE.md','Read the two-eclipse acceptance results')+'</p>')+
        panel('Lahiri interval charts and eclipse trace','<p>Quarterly source and Swiss Lahiri comparisons from 1800–2022 show larger phase and Moon–node/latitude residuals for the Kali-initialized experiment. The intervening ancient centuries have source-only checkpoints; the eclipse discrepancy remains unresolved.</p><p>'+link('https://github.com/JayaKumarPommala/native-ss/blob/feature/native-ss-engine-optimization/research/ss-accuracy/SS_LAHIRI_KALI_INTERVAL_AUDIT.md','Read the charted interval audit and download the data')+'</p><img src="https://raw.githubusercontent.com/JayaKumarPommala/native-ss/feature/native-ss-engine-optimization/research/ss-accuracy/SS_LAHIRI_KALI_INTERVALS.png" alt="Quarterly phase, node, latitude and apsis residual charts" style="width:100%;height:auto">')+
        panel('Lahiri Kali epoch initialization','<p>At the declared Kali epoch under a UT hypothesis, Swiss Lahiri gives Sun 351.161°, Moon 0.459°, mean lunar pāta 193.727° and mean lunar apogee 91.578°. Propagating these experimental initial states with unchanged SS rates misses the 2018 and 2022 umbral windows.</p><p>The ancient time scale, apsis correspondence and physical frame remain unverified; SS constants and the baseline are unchanged.</p><p>'+link('https://github.com/JayaKumarPommala/native-ss/blob/feature/native-ss-engine-optimization/research/ss-accuracy/SS_2018_LAHIRI_KALI_INITIALIZATION.md','Read the Kali values and forward tests')+'</p>')+
        panel('Kali 0 and 2018 reverse trace','<p>The selected SS Kali-zero mean Sun and Moon are at 0°, the lunar pāta at 180°, and the lunar mandocca at 90°. The reverse diagnostic reproduces the 2018 Swiss state only after using that same state to infer offsets, so it is not independent validation or a source correction.</p><p>The phase and node contributions are distinguishable at the sample, but epoch, rate, clock and frame causes remain unresolved. Constants and baseline are unchanged.</p><p>'+link('https://github.com/JayaKumarPommala/native-ss/blob/feature/native-ss-engine-optimization/research/ss-accuracy/SS_2018_KALI_LAHIRI_REVERSE.md','Read the Kali-to-2018 and reverse trace')+'</p>')+
        panel('2018 Lahiri stage trace','<p>The unmodified SS phase root is about 104 minutes earlier than Swiss under the nominal UT-like clock assumption. At the ESA image time, the relative phase differs by 0.803° and latitude by 16.488′. The source shadow remains outside totality in its tested window; the discrepancy is unresolved.</p><p>'+link('https://github.com/JayaKumarPommala/native-ss/blob/feature/native-ss-engine-optimization/research/ss-accuracy/SS_2018_LAHIRI_STAGE_TRACE.md','Read the source, Lahiri and clock trace')+'</p>')+
        panel('2018 eclipse in Lahiri frame','<p>The explicit Swiss Lahiri sidereal frame changes absolute longitudes but leaves the Sun–Moon phase, Moon–node angle and lunar latitude unchanged. The 2018 source totality mismatch remains under the stated clock and frame assumptions.</p><p>'+link('https://github.com/JayaKumarPommala/native-ss/blob/feature/native-ss-engine-optimization/research/ss-accuracy/SS_2018_LAHIRI_FRAME_CHECK.md','Read the Lahiri comparison')+'</p>')+
        panel('2018 independent observations and phase trace','<p>A South African observation report and an ESA photograph provide two observational contexts. At their reported times, the source planar model lies outside its umbral-overlap threshold when its nominal clock is treated as UT-like.</p><p>Diagnostic substitutions show both phase and latitude can affect the mismatch; inserting Swiss inputs is a mixed-model sensitivity, not an SS correction. The discrepancy and historical frame remain unresolved.</p><p>'+link('https://github.com/JayaKumarPommala/native-ss/blob/feature/native-ss-engine-optimization/research/ss-accuracy/SS_2018_PHASE_LATITUDE_DIAGNOSTIC.md','Read the 2018 evidence and diagnostics')+'</p>')+
        panel('Agency eclipse validation trace','<p>The ESA 2018 total-eclipse image remains inconsistent with the SS source bounded totality calculation under the nominal-clock assumption; both source-motion methods and a corrected Moon–pāta latitude path give a roughly 4′ positive inner margin. The 2022 Landsat image time falls within both SS and Swiss modeled totality intervals.</p><p>For the 2009 Chandrayaan-1 solar image, the source necessary bound does not exclude an eclipse but cannot validate spacecraft-specific shadow geometry. No constant or baseline was changed.</p><p>'+link('https://github.com/JayaKumarPommala/native-ss/blob/feature/native-ss-engine-optimization/research/ss-accuracy/SS_AGENCY_VALIDATION_TRACE.md','Read agency validation and unresolved limits')+'</p>')+
        panel('Space-agency eclipse recordings','<p>Indian Kalpana-1 and INSAT-3A tracked the 2009 solar-eclipse shadow; Chandrayaan-1 also imaged it from lunar orbit. For lunar eclipses, ESA published a 2018 Madrid photograph and NASA/USGS Landsat captured timed thermal images in 2022. These are observations; a published image time is not an observed U1–U4 contact.</p><p>Under the nominal-clock comparison, the 2018 ESA image is in Swiss totality but not source totality; both models include the 2022 Landsat image time in totality. Frame and timing uncertainties remain.</p><p>'+link('https://github.com/JayaKumarPommala/native-ss/blob/feature/native-ss-engine-optimization/research/ss-accuracy/SS_AGENCY_ECLIPSE_OBSERVATIONS.md','Read agency sources and comparison')+'</p>')+
        panel('1860 midnight and independent observations','<p>The printed Kali day selects the source-model midnight before the 1860 full Moon; the literal 14-tithi day selects a midnight after it. The historical reason for the arithmetic discrepancy is still unknown. The checked reprint also prints 724 for the square of 27′55″; the correct square is about 779.34.</p><p>Hartwell observations record crater shadow edges during the interval the conditional SS calculation labels total. Swiss models the 1860 eclipse as partial. The source-to-GMT time mapping and visual-edge uncertainty remain conditional.</p><p>'+link('https://github.com/JayaKumarPommala/native-ss/blob/feature/native-ss-engine-optimization/research/ss-accuracy/SS_BURGESS_1860_INDEPENDENT_CHECK.md','Read the 1860 calculation and observations')+'</p>')+
        panel('Finite eclipse acceptance decision','<p>The worked 1860 example remains conditional because of a one-day calendar conflict and two printed-duration discrepancies. In four selected observed eclipse windows the Kali-origin model matches two eclipse categories and differs in two.</p><p>An earlier hybrid using a measured-derived 2019 Moon and Swiss Sun matches three later categories on one unverified node branch, but its 2025 contacts are 109–115 minutes early. This is not a fully observation-initialized validation. Constants and the baseline remain unchanged.</p><p>'+link('https://github.com/JayaKumarPommala/native-ss/blob/feature/native-ss-engine-optimization/research/ss-accuracy/SS_FINITE_ECLIPSE_ACCEPTANCE.md','Read the finite acceptance results')+'</p>')+
        panel('2025 inner-contact investigation','<p>At the source opposition, lunar latitude is 36.77′ while the inner shadow threshold is 22.70′; the fixed-point routine therefore has no real seed. A separate six-hour-per-side IV shadow-window search, with two motion paths and one-minute sampling, finds a minimum separation of 36.64′ and no inner crossing. A bounded search cannot prove global nonexistence.</p><p>The visual 2025 report records U2 and U3, so the source discrepancy remains open. The clock, frame and source shadow geometry require further validation.</p><p>'+link('https://github.com/JayaKumarPommala/native-ss/blob/feature/native-ss-engine-optimization/research/ss-accuracy/SS_2025_INNER_CONTACT_WINDOW.md','Read the source search and observed comparison')+'</p>')+
        panel('Independent eclipse readings','<p>A 2025 observer report gives visual U1–U4 times; its clock and shadow-edge uncertainties are not stated. The SS source reports partial classification at syzygy and its inner-contact solver has no seed, which does not prove that a total contact is globally impossible. Swiss returns four model contacts.</p><p>A 2019 multi-site eclipse image reduction also estimates the Moon’s geocentric J2000 position and distance; its published reduction and frame conventions need further checking before it can authenticate an SS frame.</p><p>'+link('https://github.com/JayaKumarPommala/native-ss/blob/feature/native-ss-engine-optimization/research/ss-accuracy/SS_INDEPENDENT_ECLIPSE_READINGS.md','Read the measured and modeled eclipse results')+'</p>')+
        panel('Kali-forward phase and reference-plane controls','<p>The declared source mean phase closes against its Kali initialization and daily rates at five eclipse windows. Sun and Moon manda terms vary strongly across the windows. This internal check does not authenticate the historical epoch or identify a faulty constant.</p><p>Within Swiss, the tested J2000 and date ecliptic conventions barely change the Sun–Moon phase in these cases; that does not establish the historical SS plane.</p><p>'+link('https://github.com/JayaKumarPommala/native-ss/blob/feature/native-ss-engine-optimization/research/ss-accuracy/SS_ECLIPSE_PHASE_PLANE_EPOCH_AUDIT.md','Read the epoch, manda and plane checks')+'</p>')+
        panel('Phase, pāta and clock trace','<p>Five eclipse windows show a source-minus-Swiss node–Sun difference of about 4.1°–4.6° and a smaller phase difference that changes sign. Both contribute to the Moon–node angle. A modern TT–UT sensitivity is much smaller in the tested windows, but the SS historical clock and physical plane are not yet authenticated.</p><p>'+link('https://github.com/JayaKumarPommala/native-ss/blob/feature/native-ss-engine-optimization/research/ss-accuracy/SS_PHASE_NODE_CLOCK_TRACE.md','Read the phase, node and clock results')+'</p>')+
        panel('Lunar node crossings near observed eclipses','<p>For 2019, 2021, 2022 and March 2026, the unchanged SS and Swiss models reach matching-direction geocentric lunar latitude crossings about 6.77–8.75 hours apart. The eclipse reports anchor the observing context; they do not measure those crossing times. The offset combines phase, node, clock and plane differences and cannot identify a single faulty parameter.</p><p>'+link('https://github.com/JayaKumarPommala/native-ss/blob/feature/native-ss-engine-optimization/research/ss-accuracy/SS_OBSERVED_ECLIPSE_NODE_CROSSINGS.md','Read the crossing results and evidence')+'</p>')+
        panel('Observed 2021 lunar shadow','<p>A Canberra observing team estimated the umbral diameter as 8,800 km, reporting a subjective range of 8,030–9,651 km; another reduction of the same eclipse gave 10,034 km. The range has no stated confidence level.</p><p>At Swiss’s modeled greatest eclipse, the SS angular shadow corresponds to approximately 9,652 km when converted with Swiss’s lunar distance. This is close to the stated range’s upper edge, but the photographic times and complete error budget are unavailable, so it is not an accuracy certification.</p><p>'+link('https://github.com/JayaKumarPommala/native-ss/blob/feature/native-ss-engine-optimization/research/ss-accuracy/SS_ECLIPSE_CLOCK_FRAME_DECOMPOSITION.md','Inspect the observation and clock trace')+'</p>')+
        panel('Kali-to-2026 deviation patterns','<p>The existing SS–Swiss model trace reports a lunar node difference of −13.73° at the nominal Kali starting instant and +3.95° at the July 2026 sample. Its 2026 phase difference is a +0.11° annual mean. The phase and node values are sampled differently; ancient clock, plane and node comparability remain unverified.</p><p>Across 334 modeled full moons in 2000–2026, timing residuals are approximately similar after 14 lunations (correlation 0.899), and tend to reverse after six (−0.779). These are correlated model samples, not historical observations or a proven recurrence for the full Kali interval.</p><p>'+link('https://github.com/JayaKumarPommala/native-ss/blob/feature/native-ss-engine-optimization/research/ss-accuracy/SS_KALI_DEVIATION_PATTERNS.md','Read the deviation and recurrence audit')+'</p>')+
        panel('Fourteen-lunation test across epochs','<p>In 53 selected windows from nominal Kali 0 through 2026, 3,944 modeled full moons show a median 14-lunation timing-residual correlation of 0.956; the 1200 CE window is −0.091. The median absolute difference between paired timing residuals is 19.1 minutes. These are sampled windows, not continuous eclipse observations or a universal correction.</p><p>Fourteen mean synodic periods and fifteen mean anomalistic periods differ by about 157 minutes. Ancient clock and reference-plane uncertainties remain. Swiss was a reference only; SS constants and initial state were unchanged.</p><p>'+link('https://github.com/JayaKumarPommala/native-ss/blob/feature/native-ss-engine-optimization/research/ss-accuracy/SS_KALI_MANDA_CENTURY_WINDOWS.md','Read the methods, results and eclipse checks')+'</p>')+
        panel('Eclipse drift, 1500–2026','<p>A continuous Swiss-reference catalog run covers 1,277 lunar and 1,255 solar eclipse events, using the unchanged SS model from its nominal Kali epoch. Lunar mean absolute opposition difference rises from 18.7 minutes in the 1500s to 42.6 minutes in 2000–2026; the corresponding mean absolute lunar-latitude difference rises from 8.3 to 19.3 arcminutes.</p><p>These are phase comparisons, not observed contact errors. The run uses reference-selected events and cannot count all false positives; solar classification and penumbral-only classification were not tested. Historical clock and reference-plane assumptions remain.</p><p>'+link('https://github.com/JayaKumarPommala/native-ss/blob/feature/native-ss-engine-optimization/research/ss-accuracy/SS_ECLIPSE_DRIFT_1500_2026.md','Read the continuous eclipse audit and data')+'</p>')+
        panel('Pāta, mandocca and latitude trace','<p>Across 2,532 Swiss-reference eclipse events from 1500–2026, an event-by-event diagnostic separates source lunar latitude differences into node, longitude and remaining terms. In 2000–2026 the lunar-event mean absolute node-first diagnostic is 18.2 arcminutes; the latitude difference is 19.3 arcminutes. These are interacting terms, not an additive causal attribution.</p><p>Source jyā signs, manda quadrants and disk arithmetic passed targeted checks. No verified engine error or observational correction was established; constants and baseline remain unchanged.</p><p>'+link('https://github.com/JayaKumarPommala/native-ss/blob/feature/native-ss-engine-optimization/research/ss-accuracy/SS_ECLIPSE_PARAMETER_TRACE_1500_2026.md','Read the trace and limitations')+'</p>')+
        panel('Node, frame and observed contacts','<p>For the 2025–2026 lunar eclipses, Swiss tropical and Lahiri Moon–node angles agree when the same ecliptic plane is used. Comparing SS pāta to the Swiss true node still leaves differences of 3.62°–4.23°; the traditional physical reference plane and source-to-UT clock remain unverified.</p><p>At the independently reported March 2025 total eclipse, both tested SS daily-motion options detect no inner contacts in the sampled window. No constants or baseline were changed and no implementation error was established.</p><p>'+link('https://github.com/JayaKumarPommala/native-ss/blob/feature/native-ss-engine-optimization/research/ss-accuracy/SS_NODE_FRAME_CLOCK_OBSERVATION_AUDIT.md','Read the frame, clock and observation audit')+'</p>')+
        panel('Historical plane and clock feasibility','<p>SS XIII describes an oblique solar circle and node-related latitude; its precise modern physical plane is not yet established. Independent 2025 U1 and U4 contacts require 37.43 and 96.42 minutes of shift in the tested source calculation: a single clock translation cannot align both exactly, and the reported uncertainties are unknown.</p><p>A diagnostic harness error that associated a contact observation with the first CSV row has been fixed by matching unique dates. The SS engine, baseline and constants remain unchanged.</p><p>'+link('https://github.com/JayaKumarPommala/native-ss/blob/feature/native-ss-engine-optimization/research/ss-accuracy/SS_REFERENCE_PLANE_CLOCK_FEASIBILITY.md','Read the source and observation audit')+'</p>')+
        panel('Eclipse phase, latitude and shadow isolation','<p>At the independently reported March 2025 totality contacts, a same-instant source–reference geometry trace identifies latitude and phase differences; source shadow thresholds and observation uncertainty remain separate unresolved questions.</p><p>An opt-in SS IV contact window now checks shallow overlap after opposition that the legacy syzygy screen does not return. For the 1981 reference event the source finds about 5 minutes of overlap versus NASA’s roughly 163 minutes; this workflow correction does not establish eclipse accuracy or resolve 2025 totality.</p><p>'+link('https://github.com/JayaKumarPommala/native-ss/blob/feature/native-ss-engine-optimization/research/ss-accuracy/SS_ECLIPSE_COMPONENT_ISOLATION.md','Read the observation, decomposition and fix')+'</p>')+
        panel('1981 and 2025 eclipse stage trace','<p>The SS and Swiss calculated opposition times differ by −46.10 minutes in 1981 and −69.60 minutes in 2025. Comparing each model at its own opposition, SS lunar latitude is 15.65 and 17.64 arcminutes larger; the physical plane and clock assumptions remain unverified.</p><p>A contemporary 1981 photograph supports partial-eclipse occurrence but does not specify an exact exposure time. The 1981 source overlap is extremely shallow and the 2025 source calculation still misses observed totality. A boundary classification error for exact tangency was fixed in the opt-in route; baseline and constants are unchanged.</p><p>'+link('https://github.com/JayaKumarPommala/native-ss/blob/feature/native-ss-engine-optimization/research/ss-accuracy/SS_1981_2025_STAGE_TRACE.md','Read the two-event source and observation trace')+'</p>')+
        callout('Limits of the test','DE441 and Swiss provide fitted model positions, not individual measurements. A common longitude zero cancels in the relative angles, but the ecliptic planes and clocks are not fully reconciled. No trend was applied to the SS engine, and the result does not independently authenticate Kali 0.')+
        '<p>'+link('https://github.com/JayaKumarPommala/native-ss/blob/feature/native-ss-engine-optimization/research/ss-accuracy/SS_KALI_DRIFT_HOLDOUT.md','Read methods, results and references')+'</p>'+
        sources('SS.1.29; SS.1.53; SS.1.57; SS.2.57',one,(refs['RT'],'Raṅganātha · commentary transcription'),('https://ssd.jpl.nasa.gov/doc/de440_de441.html','NASA/JPL · DE440 and DE441')))
    return pages







