"""Builds everything that is generated.
Run: python tools/build.py             every step
     python tools/build.py web css     only these steps, in the order given below"""
import os, shutil, subprocess, sys, time
from library import *

def fonts():
    """draw every font from source/. Slow: two to five minutes"""
    from draw import draw              # source/draw.py
    return f'{len(draw(OTF))} OTF'

def web():
    """OTF to WOFF2"""
    from fontTools.ttLib import TTFont
    os.makedirs(WOFF2, exist_ok=True); want = {n + '.woff2' for n in files()}
    for old in set(os.listdir(WOFF2)) - want: os.remove(os.path.join(WOFF2, old))
    for n in files():
        f = TTFont(os.path.join(OTF, n + '.otf'), recalcTimestamp=False, recalcBBoxes=False); f.flavor = 'woff2'
        f.save(os.path.join(WOFF2, n + '.woff2')); f.close()
    return f'{len(want)} WOFF2, {sum(os.path.getsize(os.path.join(WOFF2, n)) for n in want) // 1000} KB'

def face(f, s, folder):
    return ('@font-face {\n' f'  font-family: "{f["name"]}";\n' '  font-style: normal;\n' f'  font-weight: {s["weight"]};\n'
            '  font-display: swap;\n' f'  src: url("{folder}{s["file"]}.woff2") format("woff2");\n' '}\n')
def sheet(items, folder=lambda f: '../fonts/woff2/'):
    title = items[0]['name'] if len(items) == 1 else 'Bangla Fonts'
    return f'/* {title} {version()} | SIL Open Font License 1.1 | github.com/tanzir71/bangla-fonts */\n' + ''.join(face(f, s, folder(f)) for f in items for s in f['styles'])

def css():
    """one stylesheet for each typeface, and all.css"""
    F = families(); want = {f['slug'] + '.css': sheet([f]) for f in F}; want['all.css'] = sheet(F)
    os.makedirs(CSS, exist_ok=True)
    for old in set(os.listdir(CSS)) - set(want): os.remove(os.path.join(CSS, old))
    for n, text in want.items(): write(os.path.join(CSS, n), text)
    return f'{len(want)} stylesheets'

def start():
    """a small font for each typeface with only what the landing page opens with"""
    from fontTools import subset
    from check import shaper
    os.makedirs(START, exist_ok=True); F = families(); total = 0
    for old in set(os.listdir(START)) - {f['name'] + '.woff2' for f in F}: os.remove(os.path.join(START, old))
    for f in F:
        src = os.path.join(OTF, cover(f) + '.otf'); out = os.path.join(START, f['name'] + '.woff2'); words = start_words(f); full = shaper(src)
        for closure in (False, True):       # first only the glyphs on screen, then every form these letters can take
            o = subset.Options(layout_features=['*'], layout_closure=closure, flavor='woff2', notdef_outline=True, recalc_timestamp=False, name_IDs=[1, 2, 6])
            t = subset.load_font(src, o); s = subset.Subsetter(o); s.populate(text=''.join(words), glyphs=[g[0] for w in words for g in full(w)]); s.subset(t); subset.save_font(t, out, o); t.close()
            small = shaper(out)
            if all(small(w) == full(w) for w in words): break
        total += os.path.getsize(out)
    return f'{len(F)} starter fonts, {total // 1000} KB'

def plates():
    """the pictures in Inspiration"""
    from plates import build as make    # source/plates.py
    os.makedirs(PLATES, exist_ok=True); P = make()
    for old in set(os.listdir(PLATES)) - {p.name + '.svg' for p in P}: os.remove(os.path.join(PLATES, old))
    for p in P: write(os.path.join(PLATES, p.name + '.svg'), p.svg())
    return f'{len(P)} plates'

def look():
    """tests/look.html: every style with the words that go wrong first"""
    rows = ''
    for f in families():
        be = f['script'] == 'beng'
        for s in f['styles']:
            text = 'উজ্জ্বল চড়ুই বৃষ্টি ক্ষ সিঁড়ি ইঁদুর উঁচু টুঁটি ঠুঁটো কৌঁসুলি শ্রী স্ত্রী ঊর্ধ্ব লক্ষ্মী পাঞ্জাবি ঘণ্টা জ্ঞান দ্বন্দ্ব ০১২৩৪৫৬৭৮৯ ৳' if be else 'The quick brown fox jumps over the lazy dog 0123456789 KAMALAPUR STATION'
            rows += f'<h2>{f["name"]} {s["name"]}</h2>\n<p lang="{"bn" if be else "en"}" style="font-family:\'{f["name"]}\';font-weight:{s["weight"]}">{text}</p>\n'
    write(path('tests', 'look.html'), '<!doctype html>\n<html lang="en">\n<meta charset="utf-8">\n<title>Every style</title>\n<link rel="stylesheet" href="../css/all.css">\n<style>body{margin:32px;color:#141617}h2{font:12px/1 monospace;color:#5e6467;margin:32px 0 0}p{font-size:52px;line-height:1.6;margin:0}</style>\n' + rows + '</html>\n')
    return 'tests/look.html'

def posters():
    """posters/files: every poster as SVG and PDF, with previews. posters/make.py stops if one breaks a print rule"""
    script = path('posters', 'make.py')
    if not os.path.exists(script): return 'skipped: posters/make.py does not exist'
    subprocess.run([sys.executable, script], check=True, cwd=ROOT, stdout=subprocess.DEVNULL); return 'posters/files/'

def site():
    """docs/, from site/build.py"""
    script = path('site', 'build.py')
    if not os.path.exists(script): return 'skipped: site/build.py does not exist yet'
    subprocess.run([sys.executable, script], check=True, cwd=ROOT); return 'docs/'

STEPS = [fonts, web, css, start, plates, look, posters, site]
if __name__ == '__main__':
    names = [s.__name__ for s in STEPS]; want = sys.argv[1:] or names; bad = [w for w in want if w not in names]
    if bad: sys.exit(f'Unknown step {bad[0]}. Steps: {", ".join(names)}')
    for s in STEPS:
        if s.__name__ in want: t = time.time(); r = s(); print(f'{s.__name__:7} {r} ({time.time() - t:.0f} s)', flush=True)
