"""Makes the downloads for a release, in dist/.
Run: python tools/package.py"""
import hashlib, json, os, shutil, zipfile
from library import *
from build import sheet

DIST = path('dist')
README = '''{name} {v}

Windows: select the .otf files in the otf folder, right-click, Install.
macOS:   double-click each .otf file, then Install.
Linux:   copy the .otf files to ~/.local/share/fonts and run fc-cache.
Restart the app you want to use the font in.
Website: copy the woff2 folder and the .css file, and link the .css file.

Free for any work under the SIL Open Font License. See OFL.txt.
https://github.com/tanzir71/bangla-fonts
'''
def family(f, top=''):
    d = f'{top}{f["name"]}/'; out = {}
    for s in f['styles']:
        for folder, ext in ((OTF, 'otf'), (WOFF2, 'woff2')): out[f'{d}{ext}/{s["file"]}.{ext}'] = read_bytes(os.path.join(folder, f'{s["file"]}.{ext}'))
    out[f'{d}{f["slug"]}.css'] = sheet([f], lambda _: './woff2/').encode(); return out
def notes(d, name): return {d + 'OFL.txt': read_bytes(path('OFL.txt')).replace(b'\r\n', b'\n'), d + 'README.txt': README.format(name=name, v=version()).replace('\n', '\r\n').encode()}
def zipped(name, items):
    p = os.path.join(DIST, name)
    with zipfile.ZipFile(p, 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for n in sorted(items):         # fixed order, date and system, so the same fonts give the same zip
            i = zipfile.ZipInfo(n, (2026, 1, 1, 0, 0, 0)); i.compress_type = zipfile.ZIP_DEFLATED; i.create_system = 3; i.external_attr = 0o644 << 16; z.writestr(i, items[n])
    return p
def posters():
    """bangla-posters.zip: the posters, the fonts they use and how to edit them"""
    here = path('posters', 'files'); d = 'bangla-posters/'; out = {d + 'OFL.txt': read_bytes(path('OFL.txt')).replace(b'\r\n', b'\n'), d + 'README.txt': b'\xef\xbb\xbf' + read(path('posters', 'README.txt')).replace('\n', '\r\n').encode()}
    for kind in ('svg', 'pdf'):
        for n in os.listdir(os.path.join(here, kind)): out[f'{d}{kind}/{n}'] = read_bytes(os.path.join(here, kind, n))
    for k in {k for p in json.loads(read(os.path.join(here, 'posters.json')))['posters'] for k in p['fonts']}: out[f'{d}fonts/{k}.otf'] = read_bytes(os.path.join(OTF, k + '.otf'))
    return out
def package():
    shutil.rmtree(DIST, ignore_errors=True); os.makedirs(DIST, exist_ok=True); F = families(); made = []
    for f in F: made.append(zipped(f['name'] + '.zip', {**family(f), **notes(f['name'] + '/', f['name'])}))
    every = notes('bangla-fonts/', 'Bangla Fonts'); every['bangla-fonts/all.css'] = sheet(F, lambda f: f'./{f["name"]}/woff2/').encode()
    for f in F: every.update(family(f, 'bangla-fonts/'))
    made.append(zipped('bangla-fonts.zip', every))
    if not os.path.exists(path('posters', 'files')): raise SystemExit('Run "python tools/build.py posters" first.')
    made.append(zipped('bangla-posters.zip', posters()))
    write(os.path.join(DIST, 'SHA256SUMS.txt'), ''.join(f'{hashlib.sha256(read_bytes(p)).hexdigest()}  {os.path.basename(p)}\n' for p in made)); return made
if __name__ == '__main__':
    P = package()
    for p in P: print(f'{os.path.basename(p):18} {os.path.getsize(p) / 1000:7.0f} KB')
    print(f'{len(P)} zips and SHA256SUMS.txt in dist/')
