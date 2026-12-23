"""Draws every font. Run: python source/draw.py [output folder]"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import engine
from families import F, LATIN
from mkfont import make
from mklatin import make_latin

def draw(out):
    os.makedirs(out, exist_ok=True)
    made = []
    for family, styles in F.items():
        for style, (settings, weight) in styles.items():
            path = os.path.join(out, f'{family}-{style}.otf')
            make(settings, family, style, path, weight); made.append(path)
    for style, (settings, weight) in LATIN.items():
        path = os.path.join(out, f'Dolna-{style}.otf')
        make_latin(settings, 'Dolna', style, path, weight); made.append(path)
    if engine.BAD:
        raise SystemExit(f'Outlines that did not merge cleanly: {engine.BAD}')
    return made

if __name__ == '__main__':
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    for path in draw(sys.argv[1] if len(sys.argv) > 1 else os.path.join(root, 'fonts', 'otf')):
        print(path)
