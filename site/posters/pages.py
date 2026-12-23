"""The poster library: the carousel on the landing page, docs/posters/ and one page per poster.
site/build.py calls carousel() and write(). Everything else about the posters stays in this folder and in posters/."""
import html, json, os, shutil, tempfile
from library import ROOT, path, read, version
import package

FILES = path('posters', 'files')
if not os.path.exists(os.path.join(FILES, 'posters.json')): raise SystemExit('Run "python tools/build.py posters" first.')
KINDS, P = (json.loads(read(os.path.join(FILES, 'posters.json')))[k] for k in ('kinds', 'posters'))
HERE = os.path.dirname(os.path.abspath(__file__)); esc = lambda s: html.escape(str(s), quote=True)
CAROUSEL = ['internet', 'lost-cat', 'to-let', 'quran', 'electrician', 'tutor', 'admission', 'barber', 'job', 'moving', 'cycle', 'gas', 'medical-camp', 'roommate']
FACE = {'All': 'moving', 'Home': 'to-let', 'Learning': 'quran', 'Services': 'electrician', 'Health': 'medical-camp', 'Events': 'cricket', 'Shops': 'cycle', 'Notices': 'lost-cat'}      # the picture on each category
QUICK = [('To let', 'to let'), ('Tutor', 'tutor'), ('Internet', 'internet'), ('কোরআন', 'কোরআন'), ('Electrician', 'electrician'), ('Job', 'job')]
WORDS = {   # what else people may type, in English, in Bangla and in Bangla with English letters
    'roommate': 'sublet seat mess hostel রুমমেট সিট মেস সাবলেট', 'course': 'computer training office graphic design কম্পিউটার কোর্স প্রশিক্ষণ', 'job': 'hiring vacancy chakri নিয়োগ চাকরি বিজ্ঞপ্তি', 'tutor': 'tuition teacher home পড়াতে চাই টিউশন শিক্ষক',
    'lost-cat': 'missing pet dog biral বিড়াল কুকুর হারানো', 'barber': 'salon hair beard parlour চুল দাড়ি সেলুন', 'internet': 'wifi broadband dish cable net ইন্টারনেট ওয়াইফাই ডিশ লাইন', 'to-let': 'rent flat house apartment basa bhara বাসা ভাড়া ফ্ল্যাট টু-লেট',
    'quran': 'koran arabic hujur madrasa islamic কোরআন আরবি হুজুর মাদ্রাসা', 'admission': 'school coaching college vorti ভর্তি স্কুল কোচিং', 'electrician': 'electric fan wiring বিদ্যুৎ ইলেকট্রিশিয়ান মিস্ত্রি ফ্যান', 'missing': 'lost person child নিখোঁজ হারানো বিজ্ঞপ্তি',
    'moving': 'shifting truck pickup basa bodol বাসা বদল শিফটিং ট্রাক', 'blood': 'donor donation rokto রক্ত রক্তদান', 'opening': 'new shop launch inauguration শুভ উদ্বোধন নতুন দোকান', 'chamber-hours': 'doctor eye clinic schedule ডাক্তার চেম্বার চক্ষু সময়সূচি',
    'medical-camp': 'free health dentist doctor ফ্রি চিকিৎসা ক্যাম্প দাঁত', 'cycle': 'bicycle bike used second hand sell সাইকেল বিক্রি পুরোনো', 'gas': 'lpg cylinder delivery গ্যাস সিলিন্ডার', 'plumber': 'water tap pipe sanitary পানির মিস্ত্রি কল পাইপ স্যানিটারি',
    'ac-repair': 'fridge refrigerator cooling washing machine এসি ফ্রিজ সারাই সার্ভিসিং', 'kazi-office': 'marriage register wedding biye কাজী কাজি বিয়ে নিবন্ধন', 'tailor': 'sewing dress boutique dorji দর্জি সেলাই', 'home-food': 'tiffin catering lunch meal খাবার টিফিন মিল রান্না',
    'tea': 'cha cafe stall চা দোকান', 'ambulance': 'emergency freezer icu অ্যাম্বুলেন্স জরুরি', 'land': 'plot property sale jomi জমি প্লট বিক্রি', 'driving': 'car license school ড্রাইভিং গাড়ি শিখুন', 'event': 'concert music baul programme গান বাউল অনুষ্ঠান কনসার্ট',
    'cricket': 'sport football match tournament khela ক্রিকেট খেলা টুর্নামেন্ট', 'batch': 'coaching tutor tuition teacher class math ব্যাচ পড়াই গণিত', 'spoken-english': 'ielts language ইংরেজি ভাষা', 'sale': 'discount offer half price ছাড় অফার মূল্যছাড়', 'gathering': 'waz islamic mosque ওয়াজ মাহফিল মসজিদ',
    'dengue': 'mosquito health warning মশা ডেঙ্গু পানি', 'phone-repair': 'mobile servicing screen মোবাইল সারাই সার্ভিসিং', 'photocopy': 'print scan xerox ফটোকপি প্রিন্ট', 'fish': 'ilish hilsa market mach মাছ ইলিশ', 'pest-control': 'cockroach bedbug rat termite তেলাপোকা ছারপোকা ইঁদুর উইপোকা',
    'mehndi': 'henna bride eid holud মেহেদি মেহেন্দি বিয়ে ঈদ', 'keep-clear': 'no parking gate garage পার্কিং নিষেধ গেট', 'plants': 'tree nursery garden গাছ চারা নার্সারি টব', 'mango': 'fruit rajshahi aam আম ফল রাজশাহী', 'condolence': 'death funeral janaza শোক সংবাদ জানাজা মৃত্যু',
    'flood-relief': 'donation help bonna বন্যা ত্রাণ সাহায্য', 'winter-clothes': 'donation blanket charity শীত কাপড় কম্বল দান', 'cattle': 'cow qurbani eid farm goru গরু কোরবানি খামার', 'empty-wall': 'no posters clean দেয়াল পোস্টার নিষেধ'}
missing = [p['slug'] for p in P if p['slug'] not in WORDS]
if missing: raise SystemExit(f'site/posters/pages.py has no search words for {", ".join(missing)}')

def tabs(name, items): return ''.join(f'<label class="tab"><input type="radio" name="{name}" value="{esc(v)}"{" checked" if i == 0 else ""} autocomplete="off"><span>{t}</span></label>' for i, (t, v) in enumerate(items))
DIGITS = [('Bangla digits', ''), ('English digits', '-english-digits')]; PAPER = [('A3 and A4', '-a3'), ('18 × 23 inch', '-18x23')]
def card(fill, p, root, eager=False):
    """root: the way from this page to docs/posters/"""
    return fill('../posters/card', slug=p['slug'], name=esc(p['name']), kind=p['kind'], use=esc(p['use']), alt=esc(f'{p["name"]}: {p["headline"]}'), root=root, lazy='' if eager else ' loading="lazy"',
                find=esc(' '.join((p['name'], p['kind'], p['use'], p['headline'], WORDS[p['slug']])).lower()))
def by(slug): return next(p for p in P if p['slug'] == slug)
def carousel(fill):
    """the section on the landing page"""
    items = ''.join(f'<li><a href="posters/{p["slug"]}/"><img src="posters/preview/{p["slug"]}.svg" width="842" height="1191" alt="" loading="lazy" draggable="false"><span class="name">{esc(p["name"])}</span> <span class="free">Free</span></a></li>' for p in map(by, CAROUSEL))
    return fill('../posters/carousel', items=items, count=len(P), version=version())
def zip_size():
    keep = package.DIST
    with tempfile.TemporaryDirectory() as tmp:
        package.DIST = tmp
        try: n = os.path.getsize(package.zipped('bangla-posters.zip', package.posters()))
        finally: package.DIST = keep
    return f'{max(1, round(n / 1e6))} MB'
def write(docs, fill, common, zips, faces):
    """docs/posters/. zips: where the release downloads are. faces: typeface name to its page. Returns the new addresses for the sitemap"""
    out = os.path.join(docs, 'posters'); os.makedirs(out, exist_ok=True); site = common['site']
    for n in ('preview', 'wall'): shutil.copytree(os.path.join(FILES, n), os.path.join(out, n), copy_function=shutil.copyfile)
    for n in ('svg', 'pdf'): shutil.copytree(os.path.join(FILES, n), os.path.join(out, 'files', n), copy_function=shutil.copyfile)
    for n in ('posters.css', 'posters.js'): shutil.copyfile(os.path.join(HERE, n), os.path.join(out, n))
    here = 'posters/">Posters</a>'          # the link in the site's menu, marked as the place you are in
    def put(n, text): text = text.replace(here, here.replace('>', f' aria-current="{"page" if n == "index.html" else "true"}">', 1), 1); p = os.path.join(out, n); os.makedirs(os.path.dirname(p), exist_ok=True); open(p, 'w', encoding='utf-8', newline='\n').write(text.rstrip('\n') + '\n')
    def fonts(up): return '\n'.join(f'<link rel="preload" href="{up}vendor/{f}" as="font" type="font/woff2" crossorigin>' for f in ('Geist-Regular.woff2', 'Geist-Medium.woff2'))
    count = {k: sum(p['kind'] == k for p in P) for k in KINDS}; count['All'] = len(P)
    kinds = ''.join(f'<label class="kind"><input type="radio" name="kind" value="{k}"{" checked" if k == "All" else ""} autocomplete="off"><span class="crop"><img src="preview/{FACE[k]}.svg" width="842" height="1191" alt=""></span><span class="kind-name">{k} <span class="mono">{count[k]}</span></span></label>' for k in ['All'] + KINDS)
    options = dict(digit_tabs=tabs('digits', DIGITS), paper_tabs=tabs('paper', PAPER))
    put('index.html', fill('../posters/index', **common, **options, root='../', home='../', home_anchor='../', canonical=site + 'posters/', count=len(P), kinds=kinds, zip_posters=zips + 'bangla-posters.zip', zip_size=zip_size(), preload=fonts('../'),
        title='Free Bangla poster templates for Figma and Illustrator', description=f'{len(P)} free black and white poster templates in Bangla: to let, tutor, internet line, Quran lessons, electrician, job and more. Edit them, print them on any copier, no sign-up.',
        quick=''.join(f'<button type="button" class="chip" data-search="{esc(q)}">{esc(t)}</button>' for t, q in QUICK), cards='\n'.join(card(fill, p, '', i < 4) for i, p in enumerate(P))))
    for p in P:
        names = list(dict.fromkeys(k.split('-')[0] for k in p['fonts'])); names.sort(key=lambda n: n in ('Nirob', 'Dolna')); same = [q for q in P if q['kind'] == p['kind'] and q is not p]; i = P.index(p); more = (same + [q for q in P[i + 1:] + P[:i] if q not in same])[:4]
        put(p['slug'] + '/index.html', fill('../posters/item', **common, **options, root='../../', home='../../', home_anchor='../../', canonical=f'{site}posters/{p["slug"]}/', preload=fonts('../../'), title=f'{p["name"]}, free Bangla poster template', description=esc(f'{p["name"]}: a free black and white poster template in Bangla for Figma and Illustrator. {p["idea"]}'),
            slug=p['slug'], name=esc(p['name']), kind=p['kind'], use=esc(p['use']), idea=esc(p['idea']), headline=esc(p['headline']), digits_hidden='' if p['digits'] else ' hidden', other=f'<li><button type="button" data-digits="-english-digits" aria-label="Show English digits"><img src="../preview/{p["slug"]}-english-digits.svg" width="842" height="1191" alt="" loading="lazy"></button></li>' if p['digits'] else '',
            fonts=', '.join(f'<a href="../../{faces[n]}/">{n}</a>' for n in names), more='\n'.join(card(fill, q, '../') for q in more), more_title=f'More in {p["kind"]}' if len(same) >= 4 else 'More posters'))
    return ['posters/'] + [f'posters/{p["slug"]}/' for p in P]
