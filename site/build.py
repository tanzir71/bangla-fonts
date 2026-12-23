"""Builds the website: templates and data/families.json go in, docs/ comes out.
Run: python tools/build.py site"""
import html, json, os, re, shutil, sys, tempfile, unicodedata
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), 'tools'))        # before this folder, so that "build" is tools/build.py
from library import *
import package
from outline import drawing                                             # source/
from plates import Plate, width
sys.path.append(os.path.join(HERE, 'posters')); import pages as poster_pages                          # the poster library, all of it in site/posters/ and posters/

DOCS = path('docs'); D = data(); F = families(); V = version(); SITE = D['site']; REPO = f'https://github.com/{D["repo"]}'
ZIP = REPO + '/releases/latest/download/'
CONJUNCTS = json.loads(read(path('tests', 'shaping.json')))['conjuncts']
WEIGHTS = [('Light', 300), ('Regular', 400), ('SemiBold', 600), ('Bold', 700)]
LETTERS = ['Ka', 'Ja', 'Na', 'Sha', 'Bha']                              # the five in COMPARE
HINT = {'beng': 'এখানে লিখুন', 'latn': 'Type here'}
WIDE = ('bindu', 'dheu', 'dolna')                                       # plates that take a whole row
SMALL = ('dheu', 'dolna')                                               # these have a second plate for phones
PICTURED = {'bindu': 'The word কমলাপুর and the time ৫:৪৫ in Bindu.', 'dolna': 'The name Dolna in its own letters.'}

esc = lambda s: html.escape(str(s), quote=True)
def fill(template, /, **values):
    """a template with its {{words}} filled in. {{> name}} puts another template inside"""
    text = read(os.path.join(HERE, 'templates', template + '.html')).rstrip('\n')
    text = re.sub(r'\{\{> (\w+)\}\}', lambda m: fill(m[1], **values), text)
    return re.sub(r'\{\{(\w+)\}\}', lambda m: str(values[m[1]]), text)

lang = lambda f: 'bn' if f['script'] == 'beng' else 'en'
weight = lambda f, style: next(s['weight'] for s in f['styles'] if s['name'] == style)
plain = lambda f: next((s for s in f['styles'] if s['name'] == 'Regular'), f['styles'][0])      # for the drawing and the glyphs
start_family = lambda f: f"'{f['name']} start','{f['name']}',Geist,sans-serif"
full_family = lambda f: f"'{f['name']}',Geist,sans-serif"
def tabs(name, items, chosen): return ''.join(f'<label class="tab"><input type="radio" name="{name}" value="{esc(v)}"{" checked" if v == chosen else ""} autocomplete="off"><span>{t}</span></label>' for t, v in items)
def facts(f, plate=False): return ''.join(f'<div><dt>{k}</dt><dd>{esc(v)}</dd></div>' for k, v in (('From', f['inspiration']), ('For', f['uses']), ('Plate', plate and f.get('art'))) if v)
def code(f):
    rest = '"Noto Sans Bengali", sans-serif' if f['script'] == 'beng' else 'sans-serif'
    return esc(f'<link rel="stylesheet"\n  href="{D["cdn"].format(version=V)}css/{f["slug"]}.css">\n\n<style>\n  body {{ font-family: "{f["name"]}", {rest}; }}\n</style>')
def values(f):
    """what every template may say about a typeface"""
    return dict(slug=f['slug'], name=esc(f['name']), meaning=esc(f['meaning']), kind=f['kind'], ground=f['ground'], ink=f['ink'], lang=lang(f), script=f['script'], styles=', '.join(s['name'] for s in f['styles']),
                weights=','.join(str(s['weight']) for s in f['styles']), cover=weight(f, f['coverStyle']), zip=f'{ZIP}{f["name"]}.zip', start_family=start_family(f), full_family=full_family(f))

def picture(f, lazy=True, small=False):
    """the plate as an image, with its size, so that nothing jumps"""
    def size(n): return re.search(r'width="(\d+)" height="(\d+)"', read(os.path.join(PLATES, n + '.svg'))[:200]).groups()
    root = '' if lazy else '../'; n = f['slug'] + ('-small' if small and f['slug'] in SMALL else ''); w, h = size(n)
    words = PICTURED.get(f['slug'], f'The word {f["bangla"]} in {f["name"]}.') + ' ' + f.get('art', 'One letter is opened to its outline.')
    img = f'<img src="{root}img/plates/{n}.svg" width="{w}" height="{h}" alt="{esc(words)}"{" loading=" + chr(34) + "lazy" + chr(34) if lazy else " fetchpriority=" + chr(34) + "high" + chr(34)}>'
    if small or f['slug'] not in SMALL: return img
    w, h = size(f['slug'] + '-small')
    return f'<picture><source media="(max-width: 639.98px)" srcset="{root}img/plates/{f["slug"]}-small.svg" width="{w}" height="{h}">{img}</picture>'

def says(c):
    """the name of a character, from its Unicode name"""
    n = unicodedata.name(c); fixed = {'্': 'Hasanta', '৳': 'Taka sign', '।': 'Danda'}
    if c in fixed: return fixed[c]
    for old, new in (('BENGALI LETTER ', ''), ('BENGALI DIGIT ', ''), ('BENGALI SIGN ', ''), ('BENGALI ', ''), ('LATIN CAPITAL LETTER ', 'CAPITAL '), ('LATIN SMALL LETTER ', 'SMALL ')): n = n.replace(old, new) if n.startswith(old) else n
    return 'Capital ' + c if n.startswith('CAPITAL ') else n.capitalize()
def glyphs(f):
    """groups of characters for the grid: what to call one, and the characters"""
    if f['script'] == 'latn': return [('Letter', 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz'), ('Numeral', '0123456789'), ('Sign', '.,:;!?…•\'"‘’“”()[]{}/\\|-–_&@#%*+=<>~^`$£€₹')]
    return [('Letter', 'অআইঈউঊঋএঐওঔ' + 'কখগঘঙচছজঝঞটঠডঢণতথদধনপফবভমযরলশষসহ' + '\u09dc\u09dd\u09df' + 'ৎ'), ('Numeral', '০১২৩৪৫৬৭৮৯'), ('Sign', '৳' + '\u09be\u09bf\u09c0\u09c1\u09c2\u09c3\u09c7\u09c8\u09cb\u09cc' + '\u0981\u0982\u0983\u09cd' + '।'), ('Letters', CONJUNCTS)]
def about(c, kind):
    """label, name and code of a character for the panel"""
    return kind, ' + '.join(says(x) for x in c if x != '\u09cd' or len(c) == 1), ' '.join(f'U+{ord(x):04X}' for x in c)

def preload(*files): return '\n'.join(f'<link rel="preload" href="{p}" as="font" type="font/woff2" crossorigin>' for p in files)
def styles():
    """the font faces, then site/style.css"""
    face = lambda name, src, w, show: f'@font-face {{ font-family: "{name}"; src: url("{src}") format("woff2"); font-weight: {w}; font-display: {show}; }}\n'
    return (face('Geist', 'vendor/Geist-Regular.woff2', 400, 'swap') + face('Geist', 'vendor/Geist-Medium.woff2', 500, 'swap') + face('Geist Mono', 'vendor/GeistMono-Regular.woff2', 400, 'swap')
            + ''.join(face(f['name'] + ' start', f'start/{f["name"]}.woff2', weight(f, f['coverStyle']), 'block') for f in F)
            + ''.join(face(f['name'], f'fonts/{s["file"]}.woff2', s['weight'], 'block') for f in F for s in f['styles']) + '\n' + read(os.path.join(HERE, 'style.css')))
def favicon():
    """the first letter of Janala"""
    p = Plate('favicon', 64, 64, '#0B2923', '#D8C69C'); p.fill('Janala-SemiBold', 'জ', 11, 11, 53, 53); return p.svg()
def zip_size():
    """the size of the zip with everything, as people see it"""
    keep = package.DIST
    with tempfile.TemporaryDirectory() as tmp:
        package.DIST = os.path.join(tmp, 'dist')
        try: n = next(os.path.getsize(p) for p in package.package() if p.endswith('bangla-fonts.zip'))
        finally: package.DIST = keep
    return f'{max(1, round(n / 1e6))} MB'

def landing(common):
    stars, rest = [f for f in F if f['star']], [f for f in F if not f['star']]; shown = [f for f in F if f['showcase']]
    sample = lambda f: esc(SAMPLE[f['script']]); lead = lambda f: 'full' if f['slug'] in WIDE else 'half' if f['star'] else 'third'
    kinds = [(f'All {len(F)}', 'All')] + [(f'{k} {sum(f["kind"] == k for f in F)}', k) for k in D['kinds']]
    letters = tabs('letter', [(t, i) for i, t in enumerate(LETTERS)], 0) + '<span class="tab one"><input type="radio" name="letter" value="own" id="own" autocomplete="off"><label for="own">Type one</label><input type="text" id="one" lang="bn" aria-label="One letter" autocomplete="off" autocapitalize="off" autocorrect="off" spellcheck="false" hidden></span>'
    return fill('landing', **common, root='', home='./', home_anchor='', canonical=SITE, title='Bangla Fonts, 21 open typefaces by Tanzir Rahman',
        description=f'Twenty Bangla typefaces, and one English face that hangs from a matra. {len(files())} styles for desktop and web. Free for any work, personal or commercial.',
        preload=preload('vendor/Geist-Regular.woff2', 'vendor/Geist-Medium.woff2', 'fonts/Janala-Regular.woff2', *(f'start/{f["name"]}.woff2' for f in stars[:3])),
        styles=len(files()), zip_all=ZIP + 'bangla-fonts.zip', zip_size=zip_size(), carousel=poster_pages.carousel(fill), sample=esc(SAMPLE['beng']), hint_beng=HINT['beng'], conjuncts=len(CONJUNCTS), code=code(F[0]),
        weight_tabs=tabs('weight', [(n, w) for n, w in WEIGHTS], 600), kind_tabs=tabs('kind', kinds, 'All'), letter_tabs=letters,
        cards='\n'.join(fill('card', **values(f), sample=sample(f)) for f in stars), rows='\n'.join(fill('row', **values(f), sample=sample(f)) for f in rest),
        cells='\n'.join(fill('cell', **values(f), letters=COMPARE[f['script']], letter=COMPARE[f['script']][0]) for f in F),
        plates='\n'.join(fill('plate', **values(f), size=lead(f), picture=picture(f), facts=facts(f, True)) for f in shown))

def typeface(f, common):
    ring = [g for g in F if g['showcase']]; i = ring.index(f) if f in ring else 0           # Shila sits between the last one and the first
    before, after = ring[i - 1], ring[(i + 1) % len(ring)] if f in ring else ring[0]
    word = lambda g: g['bangla'] if g['script'] == 'beng' else g['name']; beng = f['script'] == 'beng'; other = next(g for g in F if g['slug'] == ('dolna' if beng else 'janala')); p = plain(f)
    svg = drawing(os.path.join(OTF, p['file'] + '.otf'), f['drawGlyph']); h = re.search(r'viewBox="0 0 720 ([\d.]+)"', svg)[1]; cells = ''; draw = None
    for kind, chars in glyphs(f):
        for c in chars:
            a, b, u = about(c, kind); cells += f'<button type="button" data-kind="{a}" data-says="{esc(b)}" data-code="{u}"{"" if kind in ("Letter", "Letters") else f" aria-label={chr(34)}{esc(c + ', ' + b if c.isascii() and c.isalnum() else b)}{chr(34)}"}>{esc(c)}</button>'
            if c == f['drawGlyph']: draw = a, b, u
    n = cells.count('<button'); cells += '<span class="wide"></span>' * (-n % 8) + '<span class="narrow"></span>' * (-n % 5)      # the last row is closed
    style_tabs = (f'<fieldset class="tabs js-only"><legend class="vh">Style</legend>{tabs("weight", [(s["name"], s["weight"]) for s in f["styles"]], weight(f, f["coverStyle"]))}</fieldset>' if len(f['styles']) > 1 else f'<p class="only">{f["styles"][0]["name"]}</p>')
    page = fill('typeface', **common, **values(f), root='../', home='../', home_anchor='../', canonical=f'{SITE}{f["slug"]}/', title=f'{f["name"]}, {"a Bangla" if beng else "an English"} typeface by Tanzir Rahman', description=esc(f'{f["name"]}, {f["bangla"]}. {f["note"]}'),
        preload=preload('../vendor/Geist-Regular.woff2', '../vendor/Geist-Medium.woff2', f'../fonts/{cover(f)}.woff2'), title_class='' if f['showcase'] else ' bare', picture=picture(f, lazy=False, small=True) if f['showcase'] else '',
        note=esc(f['note']), facts=facts(f), code=code(f), line=esc(f['line']), hint=HINT[f['script']], missing='English' if beng else 'Bangla', other=other['name'], other_slug=other['slug'], style_tabs=style_tabs,
        fit=f'{max(width(cover(f), w) for w in f["line"].split()):.3f}', drawing_height=round(float(h)), draw_glyph=esc(f['drawGlyph']), draw_label=draw[0], draw_name=draw[1], draw_code=draw[2], plain=p['weight'],
        notes=''.join(f'<div><h3>{esc(n["title"])}</h3><p>{esc(n["text"])}</p></div>' for n in f['drawNotes']), glyphs=cells,
        **{f'{k}_{x}': y for k, g in (('before', before), ('after', after)) for x, y in dict(slug=g['slug'], lang='bn' if g['script'] == 'beng' else 'en', family=start_family(g), cover=weight(g, g['coverStyle']), name=word(g)).items()})
    return page, svg

def site():
    os.makedirs(DOCS, exist_ok=True)
    for n in os.listdir(DOCS):
        p = os.path.join(DOCS, n); shutil.rmtree(p) if os.path.isdir(p) else os.remove(p)
    put = lambda n, text: write(os.path.join(DOCS, *n.split('/')), text.rstrip('\n') + '\n')
    for src, n in ((WOFF2, 'fonts'), (START, 'start'), (path('site', 'vendor'), 'vendor'), (path('site', 'img'), 'img')): shutil.copytree(src, os.path.join(DOCS, n), copy_function=shutil.copyfile)
    common = dict(site=SITE, repo=REPO, version=V, author_url=D['author']['url'])
    put('index.html', landing(common)); put('404.html', fill('404', **common)); put('style.css', styles()); put('app.js', read(os.path.join(HERE, 'app.js'))); put('favicon.svg', favicon()); write(os.path.join(DOCS, '.nojekyll'), '')
    for f in F: page, svg = typeface(f, common); put(f'{f["slug"]}/index.html', page); put(f'{f["slug"]}/drawing.svg', svg)
    poster_urls = poster_pages.write(DOCS, fill, common, ZIP, {f['name']: f['slug'] for f in F})
    put('sitemap.xml', '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + ''.join(f'<url><loc>{SITE}{p}</loc></url>\n' for p in [''] + [f['slug'] + '/' for f in F] + poster_urls) + '</urlset>')

if __name__ == '__main__': site()
