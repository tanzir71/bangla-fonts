"""A poster sheet that is written once and saved three ways: SVG with live text, SVG with outlines, PDF for print.
All sizes are points on A3, 842 x 1191. The same file prints on A4 at 71 percent and on A2 at 141 percent.
With POSTER=18x23 the sheet is wider, 932 x 1191, the shape of the 18 x 23 inch paper that Dhaka presses use."""
import html, math, os, re, sys, zlib
from fontTools.pens.basePen import BasePen
from fontTools.svgLib.path import parse_path
ROOT = os.environ.get('BANGLA_FONTS') or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(os.path.join(ROOT, 'source')); sys.dont_write_bytecode = True
import plates as K
from plates import font, shape, box, width, num, outline, polys, pathops, TTFont, SVGPathPen, TransformPen

PRESS = os.environ.get('POSTER') == '18x23'; ENGLISH = os.environ.get('DIGITS') == 'english'
W, H, M, G = 932 if PRESS else 842, 1191, 36, 14           # sheet, margin (12.7 mm, inside every printer's reach), gutter
COL = (W - 2 * M - 5 * G) / 6            # six columns
BLACK, WHITE = '#000000', '#FFFFFF'
WEIGHT = dict(Light=300, Regular=400, Medium=500, SemiBold=600, Bold=700, Black=900)
def col(n): return M + n * (COL + G)     # left edge of column n, from 0
def span(n): return n * COL + (n - 1) * G
def capital(k): return TTFont(os.path.join(ROOT, 'fonts', 'otf', k + '.otf'))['OS/2'].sCapHeight / 1000

class Sheet:
    def __init__(s, slug, title, w=W, h=H): s.slug, s.title, s.w, s.h, s.items = slug, title, w, h, []; s.group = None
    def add(s, **k): s.items.append(dict(group=s.group, **k))
    def text(s, k, t, x, y, size, anchor=0, fill=BLACK, name=None, turn=0):
        """one line of text. y is the baseline. anchor 0 left, .5 centre, 1 right"""
        s.add(kind='text', font=k, text=t, x=x, y=y, size=size, anchor=anchor, fill=fill, name=name or t, turn=turn); return width(k, t) * size
    def left(s, k, t, x, y, size, **o):
        """like text, but the ink itself starts at x"""
        s.text(k, t, x - box(k, t)[0] * size, y, size, **o); return size
    def fit(s, k, t, x, y, w, **o):
        """text as wide as w"""
        a, b, c, d = box(k, t); z = w / (c - a); s.text(k, t, x - a * z, y, z, **o); return z
    def lines(s, k, t, x, y, size, lead, **o):
        for i, l in enumerate(t.split('\n')): s.text(k, l, x, y + i * lead, size, **o)
        return y + (len(t.split('\n')) - 1) * lead
    def path(s, d, fill=BLACK, stroke=None, sw=0, name='Shape', dash=None, cap='butt', join='miter'): s.add(kind='path', d=d, fill=fill, stroke=stroke, sw=sw, name=name, dash=dash, cap=cap, join=join)
    def rect(s, x, y, w, h, fill=BLACK, name='Block'): s.path(f'M{num(x)} {num(y)}H{num(x+w)}V{num(y+h)}H{num(x)}Z', fill, name=name)
    def frame(s, x, y, w, h, sw, name='Frame', dash=None): s.path(f'M{num(x+sw/2)} {num(y+sw/2)}H{num(x+w-sw/2)}V{num(y+h-sw/2)}H{num(x+sw/2)}Z', None, BLACK, sw, name, dash)
    def line(s, x1, y1, x2, y2, sw, name='Line', dash=None, cap='butt', stroke=BLACK): s.path(f'M{num(x1)} {num(y1)}L{num(x2)} {num(y2)}', None, stroke, sw, name, dash, cap)
    def circle(s, x, y, r, fill=BLACK, sw=0, name='Dot'):
        d = f'M{num(x-r)} {num(y)}A{num(r)} {num(r)} 0 1 1 {num(x+r)} {num(y)}A{num(r)} {num(r)} 0 1 1 {num(x-r)} {num(y)}Z'
        s.path(d, fill if not sw else None, BLACK if sw else None, sw, name)
    def scaled(s, z):
        """the same sheet, z times as big"""
        o = Sheet(s.slug, s.title, round(s.w * z), round(s.h * z)); r = lambda v: f'{v:.2f}'.rstrip('0').rstrip('.')
        for i in s.items:
            i = dict(i)
            if i['kind'] == 'text': i.update(x=i['x'] * z, y=i['y'] * z, size=i['size'] * z)
            else:
                p = SVGPathPen(None, ntos=r); parse_path(i['d'], TransformPen(p, (z, 0, 0, z, 0, 0))); i.update(d=p.getCommands(), sw=i['sw'] * z, dash=' '.join(r(float(v) * z) for v in i['dash'].split()) if i['dash'] else None)
            o.items.append(i)
        return o
    # ---- the three outputs
    def _glyphs(s, i, places=2):
        """drawn letters of a text item, as a path"""
        k, z = i['font'], i['size'] / 1000; it, w = shape(k, i['text']); x = i['x'] - w * z * i['anchor']; gs = font(k)[0]; p = SVGPathPen(gs, ntos=lambda v: f'{v:.{places}f}'.rstrip('0').rstrip('.'))
        for g, gx, gy in it: gs[g].draw(TransformPen(p, (z, 0, 0, -z, x + gx * z, i['y'] - gy * z)))
        return p.getCommands()
    def svg(s, live=True, places=2):
        """live: text you can edit. Otherwise outlines, for previews and for anyone without the fonts"""
        o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{s.w}" height="{s.h}" viewBox="0 0 {s.w} {s.h}">', f'<title>{html.escape(s.title)}</title>', f'<path id="Paper" d="M0 0H{s.w}V{s.h}H0Z" fill="{WHITE}"/>']; now = None; used = {}
        def ident(n):
            n = html.escape(re.sub(r'\s+', ' ', n)[:60], quote=True); used[n] = used.get(n, 0) + 1; return n if used[n] == 1 else f'{n} {used[n]}'
        for i in s.items:
            if i['group'] != now:
                if now: o.append('</g>')
                now = i['group']
                if now: o.append(f'<g id="{ident(now)}">')
            if i['kind'] == 'text':
                turn = f' transform="rotate({i["turn"]} {num(i["x"])} {num(i["y"])})"' if i['turn'] else ''
                if live:
                    fam, st = i['font'].split('-'); a = {0: '', .5: ' text-anchor="middle"', 1: ' text-anchor="end"'}[i['anchor']]
                    o.append(f'<text id="{ident(i["name"])}" x="{num(i["x"])}" y="{num(i["y"])}" font-family="{i["font"]}, {fam}" font-weight="{WEIGHT[st]}" font-size="{i["size"]:.2f}" fill="{i["fill"]}"{a}{turn}>{html.escape(i["text"])}</text>')
                else: o.append(f'<path id="{ident(i["name"])}" d="{s._glyphs(i, places)}" fill="{i["fill"]}"{turn}/>')
            else:
                k = f' stroke="{i["stroke"]}" stroke-width="{num(i["sw"])}"' if i['stroke'] else ''
                if i['dash']: k += f' stroke-dasharray="{i["dash"]}"'
                if i['cap'] != 'butt': k += f' stroke-linecap="{i["cap"]}"'
                if i['join'] != 'miter': k += f' stroke-linejoin="{i["join"]}"'
                o.append(f'<path id="{ident(i["name"])}" d="{i["d"]}" fill="{i["fill"] or "none"}"{k}/>')
        if now: o.append('</g>')
        return '\n'.join(o) + '\n</svg>\n'
    def pdf(s, width, height):
        """one page, letters as outlines, one ink (DeviceGray). width and height in points"""
        n = lambda v: f'{v:.3f}'.rstrip('0').rstrip('.') or '0'; zx, zy = width / s.w, height / s.h; o = [f'{n(zx)} 0 0 {n(-zy)} 0 {n(height)} cm']
        class Pen(BasePen):
            def _moveTo(p, a): o.append(f'{n(a[0])} {n(a[1])} m')
            def _lineTo(p, a): o.append(f'{n(a[0])} {n(a[1])} l')
            def _curveToOne(p, a, b, c): o.append(' '.join(n(v) for q in (a, b, c) for v in q) + ' c')
            def _closePath(p): o.append('h')
            def _endPath(p): pass
        for i in s.items:
            o.append('q')
            if i['kind'] == 'text':
                if i['turn']: c, q = math.cos(math.radians(i['turn'])), math.sin(math.radians(i['turn'])); x, y = i['x'], i['y']; o.append(f'{n(c)} {n(q)} {n(-q)} {n(c)} {n(x-c*x+q*y)} {n(y-q*x-c*y)} cm')
                o.append('1 g' if i['fill'] == WHITE else '0 g'); parse_path(s._glyphs(i), Pen(None)); o.append('f')
            else:
                if i['fill']: o.append('1 g' if i['fill'] == WHITE else '0 g')
                if i['stroke']: o.append(f'{1 if i["stroke"] == WHITE else 0} G {n(i["sw"])} w {dict(butt=0, round=1, square=2)[i["cap"]]} J {dict(miter=0, round=1, bevel=2)[i["join"]]} j 4 M' + (f' [{i["dash"]}] 0 d' if i['dash'] else ''))
                parse_path(i['d'], Pen(None)); o.append({(1, 0): 'f', (0, 1): 'S', (1, 1): 'B'}[(int(bool(i['fill'])), int(bool(i['stroke'])))])
            o.append('Q')
        body = zlib.compress('\n'.join(o).encode(), 9); t = '\ufeff'.encode('utf-16-be') + s.title.encode('utf-16-be')
        objs = [b'<< /Type /Catalog /Pages 2 0 R >>', b'<< /Type /Pages /Kids [3 0 R] /Count 1 >>', f'<< /Type /Page /Parent 2 0 R /MediaBox [0 0 {n(width)} {n(height)}] /TrimBox [0 0 {n(width)} {n(height)}] /Resources << /ProcSet [/PDF] >> /Contents 4 0 R >>'.encode(), f'<< /Length {len(body)} /Filter /FlateDecode >>\nstream\n'.encode() + body + b'\nendstream', b'<< /Title <' + t.hex().upper().encode() + b'> >>']
        out = b'%PDF-1.4\n%\xe2\xe3\xcf\xd3\n'; at = []
        for k, b in enumerate(objs): at.append(len(out)); out += f'{k+1} 0 obj\n'.encode() + b + b'\nendobj\n'
        x = len(out); return out + f'xref\n0 {len(objs)+1}\n0000000000 65535 f \n'.encode() + b''.join(f'{a:010d} 00000 n \n'.encode() for a in at) + f'trailer\n<< /Size {len(objs)+1} /Root 1 0 R /Info 5 0 R >>\nstartxref\n{x}\n%%EOF\n'.encode()
