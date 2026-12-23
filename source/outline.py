"""Draws one glyph as an SVG with its outline points, for the Drawing section of the site.
Run: python source/outline.py fonts/otf/Kolom-Regular.otf ক out.svg"""
import sys
import uharfbuzz as hb
from fontTools.pens.recordingPen import RecordingPen
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

def fmt(v):
    s = f'{v:.2f}'.rstrip('0').rstrip('.')
    return '0' if s in ('', '-0') else s

def drawing(font_path, char, size=760, ink='#141617', blue='#2F6FED', ground='#FFFFFF', width=720):
    font = TTFont(font_path); glyphs = font.getGlyphSet(); order = font.getGlyphOrder()
    with open(font_path, 'rb') as f: shaper = hb.Font(hb.Face(f.read()))
    buf = hb.Buffer(); buf.add_str(char); buf.guess_segment_properties(); hb.shape(shaper, buf)
    k = size / 1000; height = font['OS/2'].sCapHeight * k; top = 24; base = top + height
    advance = sum(p.x_advance for p in buf.glyph_positions); x = (width - advance * k) / 2
    outline = SVGPathPen(glyphs, ntos=fmt); points = RecordingPen(); bottom = base
    for info, pos in zip(buf.glyph_infos, buf.glyph_positions):
        at = (k, 0, 0, -k, x + pos.x_offset * k, base - pos.y_offset * k)
        for pen in (outline, points): glyphs[order[info.codepoint]].draw(TransformPen(pen, at))
        x += pos.x_advance * k
    on, handles, here = [], [], None
    for op, args in points.value:
        if op in ('moveTo', 'lineTo'): here = args[0]; on.append(here)
        elif op == 'curveTo': handles += [(here, args[0]), (args[2], args[1])]; here = args[2]; on.append(here)
    if on: bottom = max(bottom, max(y for _, y in on))
    on = list(dict.fromkeys((round(a, 1), round(b, 1)) for a, b in on))
    lines = ''.join(f'M{fmt(a[0])} {fmt(a[1])}L{fmt(b[0])} {fmt(b[1])}' for a, b in handles)
    dots = ''.join(f'<circle cx="{fmt(b[0])}" cy="{fmt(b[1])}" r="2.5"/>' for _, b in handles)
    boxes = ''.join(f'M{fmt(a - 3.5)} {fmt(b - 3.5)}h7v7h-7Z' for a, b in on)
    h = fmt(bottom + 24)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {h}" fill="none">'
            f'<path d="M0 {fmt(top)}H{width}M0 {fmt(base)}H{width}" stroke="{blue}"/>'
            f'<path d="{outline.getCommands()}" fill="{ink}" fill-opacity=".08" stroke="{ink}" stroke-width="1.25"/>'
            f'<path d="{lines}" stroke="{blue}"/><g fill="{blue}">{dots}</g>'
            f'<path d="{boxes}" fill="{ground}" stroke="{blue}" stroke-width="1.25"/></svg>')

if __name__ == '__main__':
    path, char, out = sys.argv[1:4]
    with open(out, 'w', encoding='utf-8') as f: f.write(drawing(path, char))
