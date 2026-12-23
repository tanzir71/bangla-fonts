"""Shared by the other tools: paths, version and the list of typefaces."""
import json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OTF, WOFF2, CSS = (os.path.join(ROOT, *p) for p in (('fonts', 'otf'), ('fonts', 'woff2'), ('css',)))
START = os.path.join(ROOT, 'site', 'start')
PLATES = os.path.join(ROOT, 'site', 'img', 'plates')
sys.path.append(os.path.join(ROOT, 'source'))
sys.dont_write_bytecode = True
for stream in (sys.stdout, sys.stderr):
    if hasattr(stream, 'reconfigure'): stream.reconfigure(encoding='utf-8')     # Bangla text in a Windows terminal

def path(*parts): return os.path.join(ROOT, *parts)
def read(p):
    with open(p, encoding='utf-8') as f: return f.read()
def read_bytes(p):
    with open(p, 'rb') as f: return f.read()
def write(p, text):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, 'w', encoding='utf-8', newline='\n') as f: f.write(text)

def version(): return read(path('VERSION')).strip()
def data(): return json.loads(read(path('data', 'families.json')))
def families(): return data()['families']
def files(): return [s['file'] for f in families() for s in f['styles']]
def cover(f): return f"{f['name']}-{f['coverStyle']}"

# Text that the landing page shows before anyone types, and the letters in its compare grid
SAMPLE = {'beng': 'বৃষ্টির পরে শহরটা অন্যরকম', 'latn': 'After rain the city looks new'}
COMPARE = {'beng': 'কজনশভ', 'latn': 'kjnsb'}
def start_words(f): return SAMPLE[f['script']].split() + list(COMPARE[f['script']]) + [f['bangla'] if f['script'] == 'beng' else f['name'], ' ']
