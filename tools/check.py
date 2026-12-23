"""Checks everything and prints one line for each check. Exits with an error if any fails.
Run: python tools/check.py            every check. Four to eight minutes
     python tools/check.py --quick    leaves out the rebuild and FontBakery. A few seconds
     python tools/check.py css site   only these"""
import filecmp, glob, html, json, os, re, subprocess, sys, tempfile, time, urllib.parse
from library import *

class Fail(Exception): pass
def need(ok, why):
    if not ok: raise Fail(why)
def some(items, n=4): items = list(items); return ', '.join(map(str, items[:n])) + (f' and {len(items) - n} more' if len(items) > n else '')
def shaper(p):
    """a function from text to glyph names"""
    import uharfbuzz as hb
    from fontTools.ttLib import TTFont
    t = TTFont(p, recalcTimestamp=False); names = t.getGlyphOrder(); blob = read_bytes(p)
    if t.flavor:            # HarfBuzz reads plain fonts only
        import io
        o = io.BytesIO(); t.flavor = None; t.save(o); blob = o.getvalue()
    t.close()               # Windows cannot delete a file that is open
    font = hb.Font(hb.Face(blob))
    def shape(text):
        b = hb.Buffer(); b.add_str(text); b.guess_segment_properties(); hb.shape(font, b)
        return [(names[i.codepoint], q.x_advance, q.x_offset, q.y_offset) for i, q in zip(b.glyph_infos, b.glyph_positions)]
    return shape

def files_match():
    """fonts, web fonts and stylesheets are the ones the data lists"""
    want = set(files())
    for folder, ext in ((OTF, '.otf'), (WOFF2, '.woff2')):
        have = {n[:-len(ext)] for n in os.listdir(folder) if n.endswith(ext)}
        need(have == want, f'{ext} files differ from data/families.json: {some(have ^ want)}')
    return f'{len(want)} styles in {len(families())} typefaces'

def rebuild():
    """a fresh build gives the same bytes"""
    import build as tool           # tools/build.py
    keep = {n: getattr(tool, n) for n in ('OTF', 'WOFF2', 'CSS', 'START', 'PLATES')}
    with tempfile.TemporaryDirectory() as tmp:
        for n in keep: setattr(tool, n, os.path.join(tmp, n))
        try:
            for step in (tool.fonts, tool.web, tool.css, tool.start, tool.plates): step()
            bad = []; n = 0
            for k, real in keep.items():
                a, b = (set(os.listdir(d)) for d in (os.path.join(tmp, k), real)); bad += sorted(a ^ b); n += len(a)
                bad += [f for f in sorted(a & b) if not filecmp.cmp(os.path.join(tmp, k, f), os.path.join(real, f), shallow=False)]
        finally:
            for k, v in keep.items(): setattr(tool, k, v)
    need(not bad, f'{len(bad)} files changed: {some(bad)}'); return f'{n} files identical'

def sanitizer():
    """browsers accept every font"""
    import ots
    bad = []; every = sorted(glob.glob(os.path.join(OTF, '*.otf')) + glob.glob(os.path.join(WOFF2, '*.woff2')) + glob.glob(os.path.join(START, '*.woff2')))
    with tempfile.TemporaryDirectory() as tmp:
        for p in every:
            if ots.sanitize(p, os.path.join(tmp, 'x'), capture_output=True).returncode: bad.append(os.path.basename(p))
    need(not bad, f'rejected: {some(bad)}'); return f'{len(every)} fonts'

def shaping():
    """Bangla words and conjuncts come out as the right glyphs"""
    d = json.loads(read(path('tests', 'shaping.json'))); bad = []; n = 0
    for f in families():
        if f['script'] != 'beng': continue
        for s in f['styles']:
            go = shaper(os.path.join(OTF, s['file'] + '.otf')); n += 1
            for w, want in d['words'].items():
                got = [g[0] for g in go(w)]
                if got != (want.split() if isinstance(want, str) else want): bad.append(f'{s["file"]} {w}')
            bad += [f'{s["file"]} {c}' for c in d['conjuncts'] if len(go(c)) != 1]
    need(not bad, some(bad)); return f'{len(d["words"])} words and {len(d["conjuncts"])} conjuncts in {n} fonts'

def bangla():
    """every Bangla font has every sign of modern Bangla. Browsers can build o and au from two parts, other programs may not"""
    from fontTools.ttLib import TTFont
    want = [chr(c) for a, b in ((0x981, 0x983), (0x985, 0x98b), (0x98f, 0x990), (0x993, 0x9a8), (0x9aa, 0x9b0), (0x9b2, 0x9b2), (0x9b6, 0x9b9), (0x9bc, 0x9bc), (0x9be, 0x9c3), (0x9c7, 0x9c8), (0x9cb, 0x9ce), (0x9d7, 0x9d7), (0x9dc, 0x9dd), (0x9df, 0x9df), (0x9e6, 0x9ef), (0x9f3, 0x9f3), (0x964, 0x965)) for c in range(a, b + 1)]
    for f in families():
        if f['script'] == 'beng':
            for s in f['styles']:
                have = TTFont(os.path.join(OTF, s['file'] + '.otf')).getBestCmap(); miss = [f'U+{ord(c):04X}' for c in want if ord(c) not in have]
                need(not miss, f'{s["file"]} has no {some(miss)}')
    return f'{len(want)} characters'

def english():
    """Dolna has basic English"""
    from fontTools.ttLib import TTFont
    for f in families():
        if f['script'] == 'latn':
            for s in f['styles']:
                have = TTFont(os.path.join(OTF, s['file'] + '.otf')).getBestCmap(); miss = [chr(c) for c in range(0x20, 0x7f) if c not in have]
                need(not miss, f'{s["file"]} has no {some(miss)}')
    return 'U+0020 to U+007E'

def starters():
    """the small fonts show the opening text exactly like the full ones"""
    bad = []
    for f in families():
        full, small = (shaper(p) for p in (os.path.join(OTF, cover(f) + '.otf'), os.path.join(START, f['name'] + '.woff2')))
        bad += [f'{f["name"]} {w}' for w in start_words(f) if full(w) != small(w) or any(g[0] == '.notdef' for g in small(w))]
    need(not bad, some(bad)); return f'{len(families())} fonts'

def names():
    """family, style, weight, version and license are right inside each font"""
    from fontTools.ttLib import TTFont
    v = version().split('.'); rev = f'{v[0]}.{int(v[1]):02d}{v[2]}'; bad = []
    for f in families():
        for s in f['styles']:
            for p in (os.path.join(OTF, s['file'] + '.otf'), os.path.join(WOFF2, s['file'] + '.woff2')):
                t = TTFont(p); g = lambda i: str(t['name'].getDebugName(i) or '')
                ok = (g(16) or g(1)) == f['name'] and (g(17) or g(2)) == s['name'] and t['OS/2'].usWeightClass == s['weight'] and g(5) == 'Version ' + rev and 'SIL Open Font License' in g(13) and g(6) == s['file']
                if not ok: bad.append(os.path.basename(p))
    need(not bad, some(bad)); return f'version {rev}'

def old_name():
    """the draft name of Dolna is nowhere: it belongs to another font"""
    word = 're' + 'kha'; skip = {'.git', '.venv', 'handover', '_to_delete', 'Claude outputs', 'dist', '__pycache__', 'node_modules'}; bad = []
    for r, d, fs in os.walk(ROOT):
        d[:] = [x for x in d if x not in skip]
        for n in fs:
            b = read_bytes(os.path.join(r, n)).lower()
            if word.encode() in b or word.encode('utf-16-be') in b or word in n.lower(): bad.append(os.path.relpath(os.path.join(r, n), ROOT))
    need(not bad, some(bad)); return 'not found'

def fontbakery():
    """no failures in FontBakery's universal profile, one family at a time"""
    # fontdata_namecheck asks another website whether a name is taken. It only ever notes that, but it fails when that site is busy
    total = {}; bad = []; warn = set(); env = dict(os.environ, PYTHONUTF8='1')
    with tempfile.TemporaryDirectory() as tmp:
        for f in families():
            out = os.path.join(tmp, f['slug'] + '.json')
            r = subprocess.run([sys.executable, '-m', 'fontbakery', 'check-universal', '-C', '-x', 'fontdata_namecheck', '--json', out] + [os.path.join(OTF, s['file'] + '.otf') for s in f['styles']], capture_output=True, env=env)
            need(os.path.exists(out), f'FontBakery did not run: {r.stderr.decode("utf-8", "replace")[-300:]}')
            for sec in json.loads(read(out))['sections']:
                for c in sec['checks']:
                    for l in c['logs']:
                        if l['status'] in ('FAIL', 'ERROR', 'FATAL'): bad.append(f'{f["name"]}: {l["message"]["code"]}')
                        if l['status'] == 'WARN': warn.add(l['message']['code'])
    need(not bad, some(sorted(set(bad)))); return 'no failures. Warnings: ' + (some(sorted(warn)) or 'none')

def css():
    """every stylesheet points to fonts that exist, and every font is used"""
    U = re.compile(r'url\("([^"]+)"\)'); used = {}
    for p in glob.glob(os.path.join(CSS, '*.css')):
        t = read(p); L = U.findall(t); need(L and t.count('{') == t.count('}') == len(L), f'{os.path.basename(p)} is malformed'); need(version() in t.split('\n')[0], f'{os.path.basename(p)} has an old version')
        for u in L:
            q = os.path.normpath(os.path.join(CSS, u)); need(os.path.exists(q), f'{os.path.basename(p)} points to {u}'); used.setdefault(os.path.basename(p), set()).add(os.path.basename(q)[:-6])
    need(used.get('all.css') == set(files()), 'all.css does not have every font')
    for f in families(): need(used.get(f['slug'] + '.css') == {s['file'] for s in f['styles']}, f'{f["slug"]}.css is wrong')
    return f'{len(used)} stylesheets'

def site():
    """links and assets in docs/ exist, and no page loads anything from another domain"""
    docs = path('docs')
    if not os.path.exists(os.path.join(docs, 'index.html')): return 'skipped: docs/ does not exist yet'
    A = re.compile(r'<(\w+)\b([^>]*)>'); V = re.compile(r'\b(href|src|srcset|poster|action|data)\s*=\s*(?:"([^"]*)"|\'([^\']*)\')', re.I); U = re.compile(r'url\(\s*["\']?([^"\')]+)'); bad = []; pages = 0
    def local(u, base, where):
        u = html.unescape(u.strip()); q = urllib.parse.urlsplit(u)
        if not u or u[0] == '#' or q.scheme in ('mailto', 'data'): return
        if q.scheme or u.startswith('//'): return True
        t = os.path.normpath(os.path.join(docs if q.path.startswith('/') else base, urllib.parse.unquote(q.path).lstrip('/')))
        if q.path.startswith('/'): bad.append(f'{where}: {u} is not relative'); return
        if os.path.isdir(t): t = os.path.join(t, 'index.html')
        if not os.path.exists(t): bad.append(f'{where}: {u} is missing')
    for r, _, fs in os.walk(docs):
        for n in fs:
            p = os.path.join(r, n); where = os.path.relpath(p, docs)
            if n.endswith('.html'):
                pages += 1; t = re.sub(r'<!--.*?-->', '', read(p), flags=re.S)
                for tag, attrs in A.findall(t):
                    canon = re.search(r'rel\s*=\s*["\']?(canonical|alternate|me|license)', attrs)
                    for k, a, b in V.findall(attrs):
                        for u in ([x.split()[0] for x in (a or b).split(',') if x.strip()] if k.lower() == 'srcset' else [a or b]):
                            if local(u, r, where) and not (tag.lower() == 'a' or canon or k.lower() == 'action'): bad.append(f'{where}: loads {u}')
            if n.endswith(('.html', '.css')):
                for u in U.findall(read(p)):
                    if local(u, r, where): bad.append(f'{where}: loads {u}')
    need(os.path.exists(os.path.join(docs, '.nojekyll')), 'docs/.nojekyll is missing'); need(not bad, some(bad)); return f'{pages} pages'

def posters():
    """the poster files are the ones posters/make.py writes, and every poster keeps the print rules"""
    script = path('posters', 'make.py'); real = path('posters', 'files')
    if not os.path.exists(script): return 'skipped: no posters'
    need(os.path.exists(real), 'posters/files/ is not in git. Run "python tools/build.py posters" first')
    import subprocess
    with tempfile.TemporaryDirectory() as tmp:
        r = subprocess.run([sys.executable, script, tmp], capture_output=True, text=True, encoding='utf-8'); need(not r.returncode, (r.stderr or '').strip()[-300:])
        names = lambda d: {os.path.relpath(os.path.join(a, f), d) for a, _, fs in os.walk(d) for f in fs}; a, b = names(tmp), names(real)
        bad = sorted(a ^ b) + [f for f in sorted(a & b) if not filecmp.cmp(os.path.join(tmp, f), os.path.join(real, f), shallow=False)]
    need(not bad, f'{len(bad)} files changed: {some(bad)}'); return f'{len(a)} files identical'

def size():
    """jsDelivr serves a GitHub repo only while a version is under 50 MB. Over that, every stylesheet and font on the CDN stops"""
    import subprocess
    r = subprocess.run(['git', 'ls-files', '-co', '--exclude-standard', '-z'], cwd=ROOT, capture_output=True)
    if r.returncode: return 'skipped: not a git folder'
    mb = sum(os.path.getsize(p) for p in map(path, filter(None, r.stdout.decode().split('\0'))) if os.path.exists(p)) / 1e6
    need(mb < 45, f'{mb:.0f} MB. Keep it under 45'); return f'{mb:.0f} MB of 50'

CHECKS = [files_match, names, bangla, english, shaping, starters, css, sanitizer, old_name, posters, site, size, fontbakery, rebuild]; SLOW = (fontbakery, rebuild)
if __name__ == '__main__':
    args = sys.argv[1:]; quick = '--quick' in args; want = [a for a in args if a != '--quick']; every = [c.__name__ for c in CHECKS]; wrong = [w for w in want if w not in every]
    if wrong: sys.exit(f'Unknown check {wrong[0]}. Checks: {", ".join(every)}')
    failed = 0
    for c in CHECKS:
        if (want and c.__name__ not in want) or (quick and c in SLOW): continue
        t = time.time()
        try: r = c(); mark = 'skip' if str(r).startswith('skipped') else 'ok  '
        except Fail as e: r, mark = e, 'FAIL'; failed += 1
        except Exception as e: r, mark = f'{type(e).__name__}: {e}', 'FAIL'; failed += 1
        print(f'{mark} {c.__name__:11} {r} ({time.time() - t:.0f} s)', flush=True)
    sys.exit(f'{failed} failed' if failed else 0)
