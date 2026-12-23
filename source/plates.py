"""The plates on the site, one for each showcased typeface, made only from the font itself.
Every plate sets the name of the face, a sentence and the alphabet. The lead faces each draw the
idea behind the name. The others open one letter to its outline and main points.
Run: python source/plates.py [output folder]. Writes one SVG per family, and small versions of the two wide ones for phones."""
import base64, json, math, os, sys
import pathops
import uharfbuzz as hb
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.recordingPen import RecordingPen

ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); _F={}
def font(k):
    if k not in _F:
        f=os.path.join(ROOT,'fonts','otf',k+'.otf'); t=TTFont(f)
        with open(f,'rb') as h: _F[k]=(t.getGlyphSet(),t.getGlyphOrder(),hb.Font(hb.Face(h.read())))
    return _F[k]
def num(v): s=f'{v:.1f}'; return s[:-2] if s.endswith('.0') else s
def shape(k,t):
    gs,od,fo=font(k); b=hb.Buffer(); b.add_str(t); b.guess_segment_properties(); hb.shape(fo,b); x=0; o=[]
    for i,q in zip(b.glyph_infos,b.glyph_positions): o.append((od[i.codepoint],x+q.x_offset,q.y_offset)); x+=q.x_advance
    return o,x
def width(k,t): return shape(k,t)[1]/1000
def box(k,t):
    """drawn bounds at size 1, y up"""
    gs=font(k)[0]; p=BoundsPen(gs)
    for g,x,y in shape(k,t)[0]: gs[g].draw(TransformPen(p,(1,0,0,1,x,y)))
    return [v/1000 for v in p.bounds]

class Plate:
    def __init__(s,name,w,h,ground,ink): s.name,s.w,s.h,s.ground,s.ink=name,w,h,ground,ink; s.v=[]
    def path(s,d,fill=None,extra=''): s.v.append(f'<path d="{d}" fill="{fill or s.ink}"{extra}/>')
    def set(s,k,t,x,y,size,fill=None,anchor=0):
        """text with its baseline at y. anchor 0 left, .5 centre, 1 right"""
        gs=font(k)[0]; it,w=shape(k,t); c=size/1000; x-=w*c*anchor; pen=SVGPathPen(gs,ntos=num)
        for g,gx,gy in it: gs[g].draw(TransformPen(pen,(c,0,0,-c,x+gx*c,y-gy*c)))
        d=pen.getCommands()
        if d: s.path(d,fill)
        return w*c
    def fill(s,k,t,x0,y0,x1,y1,fill=None):
        """scale and place the drawn shape so that it fills a box, keeping its proportions, centred"""
        a,b,c,d=box(k,t); z=min((x1-x0)/(c-a),(y1-y0)/(d-b)); s.set(k,t,(x0+x1)/2-(a+c)/2*z,(y0+y1)/2+(b+d)/2*z,z,fill); return z
    def line(s,d,w=1,op=1,ink=None): s.v.append(f'<path d="{d}" fill="none" stroke="{ink or s.ink}" stroke-width="{w}"'+(f' stroke-opacity="{op}"' if op<1 else '')+'/>')
    def svg(s): return f'<svg xmlns="http://www.w3.org/2000/svg" width="{s.w}" height="{s.h}" viewBox="0 0 {s.w} {s.h}"><path d="M0 0H{s.w}V{s.h}H0Z" fill="{s.ground}"/>'+''.join(s.v)+'</svg>\n'

W,H,M=636,420,40
ABC='কখগঘঙচছজঝঞটঠডঢণতথদধনপফবভমযরলশষসহ'; NUMS='০১২৩৪৫৬৭৮৯'
OPEN=dict(nirob='ন',doptor='দ',hisab='স',britto='ব',minar='ন',dalan='ল',nodi='দ',khagra='গ',kolom='ক')
with open(os.path.join(ROOT,'data','families.json'),encoding='utf-8') as _h: DATA=json.load(_h)['families']

def outline(k,items,x,y,c):
    """drawn shape of some glyphs, in plate units, y down"""
    gs=font(k)[0]; q=pathops.Path()
    for g,gx,gy in items: gs[g].draw(TransformPen(q.getPen(glyphSet=gs),(c,0,0,-c,x+gx*c,y-gy*c)))
    q.simplify(fix_winding=True); return q
def dof(q): p=SVGPathPen(None,ntos=num); q.draw(p); return p.getCommands()
def grow(q,r):
    s=pathops.Path(q); s.stroke(2*r,pathops.LineCap.ROUND_CAP,pathops.LineJoin.ROUND_JOIN,4); s.convertConicsToQuads(.1); return s
def polys(q):
    """contours as points"""
    out=[]; cur=None
    for v,a in q.segments:
        if v=='moveTo': cur=[a[0]]
        elif v=='lineTo': cur.append(a[0])
        elif v in('curveTo','qCurveTo'):
            a=[cur[-1]]+list(a)
            if v=='qCurveTo':
                on=[a[0]]
                for n in range(1,len(a)-1):
                    e=a[n+1] if n==len(a)-2 else ((a[n][0]+a[n+1][0])/2,(a[n][1]+a[n+1][1])/2); z=on[-1]
                    for t in (i/6 for i in range(1,7)): on.append(tuple((1-t)**2*z[m]+2*(1-t)*t*a[n][m]+t*t*e[m] for m in(0,1)))
                cur+=on[1:]
            else:
                for t in (i/10 for i in range(1,11)): cur.append(tuple((1-t)**3*a[0][m]+3*(1-t)**2*t*a[1][m]+3*(1-t)*t*t*a[2][m]+t**3*a[3][m] for m in(0,1)))
        elif cur: out.append(cur); cur=None
    return out

def wire(p,k,g,x,y,c,w=1.3,points=True):
    """one glyph as a clean outline, with a small square on its main points"""
    q=outline(k,[(g,0,0)],x,y,c); p.line(dof(q),w)
    if not points: return
    on=[]
    for v in polys(q):
        n=len(v); turn=lambda a: abs((math.atan2(v[(a+1)%n][1]-v[a][1],v[(a+1)%n][0]-v[a][0])-math.atan2(v[a][1]-v[a-1][1],v[a][0]-v[a-1][0])+math.pi)%(2*math.pi)-math.pi)
        on+=[(turn(a),v[a]) for a in range(n) if turn(a)>.6]
    keep=[]
    for t,z in sorted(on,key=lambda o:(-round(o[0],1),o[1])):
        if all(math.dist(z,o)>15 for o in keep): keep.append(z)
    p.v.append('<path d="'+''.join(f'M{num(a-2.5)} {num(b-2.5)}h5v5h-5Z' for a,b in keep)+f'" fill="{p.ground}" stroke="{p.ink}" stroke-width="1.2"/>')

class Set:
    """the name of a face, placed on a plate"""
    def __init__(s,f,p,wide=400,tall=118,mid=150,x=M):
        from families import F,LATIN
        s.k=f['name']+'-'+f['coverStyle']; s.P=(F.get(f['name']) or LATIN)[f['coverStyle']][0]; s.p=p
        s.w=f['bangla'] if f['script']=='beng' else f['name']; a,b,c,d=box(s.k,s.w); z=min(wide/(c-a),tall/(s.P.H/1000))
        s.z,s.c=z,z/1000; s.y=mid+s.P.H*s.c/2; s.x=x-a*z; s.top=s.y-s.P.H*s.c; s.items=shape(s.k,s.w)[0]; s.end=x+(c-a)*z
        s.f=f; s.cmap=TTFont(os.path.join(ROOT,'fonts','otf',s.k+'.otf')).getBestCmap()
    def find(s,ch): return [i for i,g in enumerate(s.items) if g[0]==s.cmap[ord(ch)]][-1]
    def out(s,skip=(),only=None): return outline(s.k,[g for i,g in enumerate(s.items) if i not in skip and (only is None or i in only)],s.x,s.y,s.c)
    def draw(s,skip=(),fill=None): s.p.path(dof(s.out(skip)),fill)
    def rules(s,op=.32): s.p.line(f'M0 {num(s.top)}H{s.p.w}M0 {num(s.y)}H{s.p.w}',.7,op)
def text_style(f): st=[s['name'] for s in f['styles']]; return f['name']+'-'+('Regular' if 'Regular' in st else st[0])
def lines(p,f,size=28,abc=17,m=M,nums=True):
    """a sentence and the alphabet, at the foot of a plate"""
    k=text_style(f); ln=f['line']; r=p.w-2*m; z=min(size,r/width(k,ln)); y=p.h-m-4
    if f['script']=='beng':
        w=width(k,ABC)+(width(k,NUMS)+1.6 if nums else 0); q=min(abc,r/w); p.set(k,ABC,m-box(k,ABC)[0]*q,y,q)
        if nums: p.set(k,NUMS,p.w-m,y,q,anchor=1)
    else: q=abc; p.set(k,'abcdefghijklmnopqrstuvwxyz',m,y,q); p.set(k,NUMS_EN,p.w-m,y,q,anchor=1)
    p.set(k,ln,m-box(k,ln)[0]*z,y-abc-32*size/28,z)
NUMS_EN='0123456789'
def new(f,w=W,h=H): return Plate(f['slug'],w,h,f['ground'],f['ink'])

def opened(f):
    p=new(f,416,300); s=Set(f,p,290,84,104,28); s.rules(); i=s.find(OPEN[f['slug']]); s.draw({i}); g,gx,gy=s.items[i]
    x,y=s.x+gx*s.c,s.y-gy*s.c
    wire(p,s.k,g,x,y,s.c)
    lines(p,f,22,15,28,False); return p

def janala(f):
    # a lit window at night, the letters stand in it as the bars
    p=new(f); s=Set(f,p,440,130); a=26; p.v.append(f'<path d="M{M} {num(s.top-a)}H{num(s.end+2*a)}V{num(s.y+a)}H{M}Z" fill="#D8C69C"/>')
    s.x+=a; s.draw(fill=p.ground); lines(p,f); return p

def jontro(f):
    # a joined letter is put together from parts
    p=new(f); s=Set(f,p,400,112,136); s.draw(); k=s.k; z=86; y=s.y; x=p.w-M
    for t in reversed(['ন','+','ত','+','র']):
        w=width(k,t)*(z if t!='+' else 40); x-=w
        if t=='+': p.set(k,t,x,y-14,40)
        else: wire(p,k,s.cmap[ord(t)],x,y,z/1000,1.3,False)
        x-=3
    lines(p,f); return p

def puthi(f):
    # a sheet of old parchment, written on with the font
    p=new(f); s=Set(f,p,400,100,128); i=s.find('থ'); s.draw({i}); g,gx,gy=s.items[i]; wire(p,s.k,g,s.x+gx*s.c,s.y-gy*s.c,s.c,1.5,False)
    with open(os.path.join(ROOT,'source','parchment.jpg'),'rb') as h: b=base64.b64encode(h.read()).decode()
    p.v.append(f'<image x="20" y="226" width="596" height="176" href="data:image/jpeg;base64,{b}"/>'); ink='#2B2015'; k=s.k; m=68; r=W-2*m
    p.set(k,f['line'],m-box(k,f['line'])[0]*28,308,28,ink); q=min(17,r/(width(k,ABC)+width(k,NUMS)+1.6)); p.set(k,ABC,m-box(k,ABC)[0]*q,352,q,ink); p.set(k,NUMS,W-m,352,q,ink,1); return p

def chouko(f):
    # the squares each letter is set with
    from fontTools.pens.pointInsidePen import PointInsidePen
    p=new(f); s=Set(f,p,440,125,146); u=52*s.c; i=s.find('ক'); s.draw({i}); g,gx,gy=s.items[i]; gs=font(s.k)[0]; ox=s.x+gx*s.c
    nx=math.ceil(ox/u); ny=math.ceil(s.y/u)
    p.line(''.join(f'M{num(ox+(n-nx)*u)} 0V{H}' for n in range(math.ceil(W/u)+2) if 0<ox+(n-nx)*u<W)+''.join(f'M0 {num(s.y+(n-ny)*u)}H{W}' for n in range(math.ceil(H/u)+2) if 0<s.y+(n-ny)*u<H),.6,.16)
    d=''
    for a in range(-2,20):
        for b in range(-4,16):
            q=PointInsidePen(gs,((a+.5)*52,(b+.5)*52)); gs[g].draw(q)
            if q.getResult(): d+=f'M{num(ox+a*u)} {num(s.y-b*u)}h{num(u)}v-{num(u)}h-{num(u)}Z'
    p.v.append(f'<path d="{d}" fill="{p.ink}" fill-opacity=".14" stroke="{p.ink}" stroke-width="1.1"/>'); lines(p,f); return p

def chhata(f):
    # a light rain, and the letters dry under their roofs
    p=new(f); s=Set(f,p,400,128,158); s.draw()
    p.line(''.join(f'M{x} {y}v15' for x,y in ((104,40),(176,62),(248,28),(320,56),(392,34),(464,68),(536,42),(500,132),(572,104),(464,186),(536,176))),1.3,.45)
    lines(p,f); return p

def uthan(f):
    # low winter sun across the yard
    p=new(f); s=Set(f,p,400,120,138); q=s.out(); v=(74,37); u=pathops.Path(q); pen=u.getPen()
    for c in polys(q):
        for a,b in zip(c,c[1:]+c[:1]):
            z=[a,b,(b[0]+v[0],b[1]+v[1]),(a[0]+v[0],a[1]+v[1])]
            if abs((b[0]-a[0])*v[1]-(b[1]-a[1])*v[0])<1e-6: continue
            if (b[0]-a[0])*v[1]-(b[1]-a[1])*v[0]<0: z=z[::-1]
            r=pathops.Path(); t=r.getPen(); t.moveTo(z[0]); [t.lineTo(o) for o in z[1:]]; t.closePath(); u=pathops.op(u,r,pathops.PathOp.UNION)
    p.path(dof(u),'#B6BFC7'); s.draw(); lines(p,f); return p

def nolok(f):
    # the rings, in gold
    p=new(f); s=Set(f,p,440,124,146); q=s.out(); s.draw(); w=s.P.wv*s.c; big=0
    for c in polys(q):
        xs=[a[0] for a in c]; ys=[a[1] for a in c]; bw,bh=max(xs)-min(xs),max(ys)-min(ys); area=sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(c,c[1:]+c[:1]))/2
        if max(bw,bh)<w*3 and .6<bw/bh<1.6:
            r=pathops.Path(); t=r.getPen(); t.moveTo(c[0]); [t.lineTo(o) for o in c[1:]]; t.closePath()
            p.path(dof(pathops.op(pathops.op(r,grow(r,w*1.02),pathops.PathOp.UNION),q,pathops.PathOp.INTERSECTION)),'#C8871A')
    lines(p,f); return p

def bera(f):
    # the word goes on as a fence
    p=new(f); s=Set(f,p,400,130,146); s.draw(); w=s.P.wv*s.c; t=s.P.wm*s.c; it=shape(s.k,s.w); x=s.x+it[1]*s.c; step=w*2.55
    d=f'M{num(x)} {num(s.top)}H{W}v{num(t)}H{num(x)}Z'; x+=step-w
    while x<W: d+=f'M{num(x)} {num(s.top+t)}h{num(min(w,W-x))}V{num(s.y)}h-{num(min(w,W-x))}Z'; x+=step
    p.path(d,None,' fill-opacity=".3"'); lines(p,f); return p

def dheu(f,w=1296):
    # wave after wave
    m=56 if w>W else M; p=new(f,w,400 if w>W else H); s=Set(f,p,330,104,146,m); i=s.find('ঢ'); s.draw({i}); g,gx,gy=s.items[i]; wire(p,s.k,g,s.x+gx*s.c,s.y-gy*s.c,s.c,1.5,False)
    a=shape(s.k,s.w)[1]*s.c; x=0
    for op in (.5,.26,.12)[:3 if w>W else 1]: x+=a; p.v.append(f'<path d="{dof(s.out())}" fill="{p.ink}" fill-opacity="{op}" transform="translate({num(x)} 0)"/>')
    lines(p,f,*((34,21,56) if w>W else ())); return p

def dolna(f,w=1296):
    # each English letter hangs beside the Bangla letter it learned from
    m=56 if w>W else M; p=new(f,w,400 if w>W else H); s=Set(f,p,340 if w>W else 270,122,146,m); s.draw(); j='Janala-SemiBold'; z=s.z; x=p.w-m; top=s.top
    p.line(f'M0 {num(top)}H{p.w}',.8,.5); cm=TTFont(os.path.join(ROOT,'fonts','otf',j+'.otf')).getBestCmap(); zz=(s.y-s.top)/.64
    for bn,en in reversed([('ব','b'),('গ','g'),('ট','t')][:3 if w>W else 1]):
        we=width(s.k,en)*z; x-=we; p.set(s.k,en,x,s.y,z); wb=width(j,bn)*zz; x-=wb+8; wire(p,j,cm[ord(bn)],x,s.y,zz/1000,1.3,False); x-=48
    lines(p,f,*((34,24,56) if w>W else ())); return p

def bindu(flat=False):
    # a departure board, unlit lamps included
    p=Plate('bindu',1440,420,'#0C100F','#D8EFE4'); z=200; u=60*z/1000; x0=72; base=258
    n0=-math.ceil(x0/u); r=u*.47; off=[]
    if not flat: p.v.append(f'<pattern id="l" width="{num(u)}" height="{num(u)}" patternUnits="userSpaceOnUse" x="{num(x0)}" y="{num(base)}"><circle cx="{num(u/2)}" cy="{num(u/2)}" r="{num(r)}" fill="#19201E"/></pattern><path d="M0 0H1440V420H0Z" fill="url(#l)"/>')
    for j in range(-math.ceil((420-base)/u),math.ceil(base/u)+1) if flat else ():
        for i in range(n0,math.ceil((1440-x0)/u)+1): off.append(f'M{num(x0+(i+.5)*u-r)} {num(base-(j+.5)*u)}a{num(r)} {num(r)} 0 1 0 {num(2*r)} 0a{num(r)} {num(r)} 0 1 0 -{num(2*r)} 0Z')
    if off: p.path(''.join(off),'#19201E')
    p.set('Bindu-Regular','কমলাপুর',x0,base,z); w=width('Bindu-Regular','৫:৪৫')*z; x=x0+math.floor((1440-2*x0-w)/u)*u; p.set('Bindu-Regular','৫:৪৫',x,base,z); return p
def build(): return [globals().get(f['slug'],opened)(*(() if f['slug']=='bindu' else (f,))) for f in DATA if f['showcase']]+[_small(f) for f in DATA if f['slug'] in('dheu','dolna')]
def _small(f): p=globals()[f['slug']](f,W); p.name+='-small'; return p
if __name__=='__main__':
    out=sys.argv[1] if len(sys.argv)>1 else os.path.join(ROOT,'site','img','plates'); os.makedirs(out,exist_ok=True)
    for p in build():
        with open(os.path.join(out,p.name+'.svg'),'w',encoding='utf-8',newline='\n') as h: h.write(p.svg())
