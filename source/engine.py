"""Drawing engine: turns letter skeletons into clean outlines.

A skeleton is a list of strokes. A stroke is a string of "x,y" points on a grid where
y=0 is the centre of the baseline stroke and y=100 is the centre of the matra.
A letter after a point says how the corner turns:
  R  bowl, takes the largest radius the settings allow
  c  tight corner
  0  sharp corner
Flags on the first or last point: V or H cut the end vertically or horizontally.
y can also be "b" (bottom edge) or "t" (top edge).
Prefixes: "!" may leave the letter height, "~" the same but in the lighter mark weight,
"^" may rise above the matra. A trailing "z" closes the stroke, "@.8" scales its weight.
"DOT x y r" places a dot; y can be "auto" to sit just under the letter.
"%" marks a stroke drawn with the broad pen; its notation is in pen.py.
"""
import math, re, pathops
import pen as broad
import pixel
from dataclasses import dataclass, field, replace
from fontTools.pens.svgPathPen import SVGPathPen

@dataclass
class P:
    """Settings for one style. Units are font units, 1000 per em.
    H letter height, xs horizontal scale per grid unit, wh/wv/wm horizontal, vertical and
    matra stroke, sb side bearing, rR/Rmax/asym/q bowl size, cap, ellipse limit, squareness,
    rc/rin corner and inner corner radius, cut slant of stroke ends in degrees,
    asc/dsc stretch above and below the letter, mk weight of overhead marks,
    shear lean of stems (negative leans right, positive left), alt overrides for this family,
    nib (thinness, angle) of a broad pen, for strokes written in the notation of pen.py,
    sq fullness of its curves, above 1 is squarer,
    grid (cell, kind) draws in pixels or dots, see pixel.py,
    flare (amount, length) widens the pen towards the free ends of its strokes, negative narrows it,
    stem (amount, length at the top, amount, length at the foot) does the same for upright stems,
    heads (overhang, slant) gives every letter a headline of its own instead of a joined one."""
    name:str='x'
    H:float=640; xs:float=6.3
    wh:float=66; wv:float=72; wm:float=66
    sb:float=44
    rR:float=.92; Rmax:float=1e9; asym:float=1.5; q:float=.18
    rc:float=16; chamfer:bool=False
    rin:float=10
    cut:float=0        # terminal shear in degrees
    alt:dict=field(default_factory=dict)
    dot:str='round'
    asc:float=1.0; dsc:float=1.0; dmin:float=34; mk:float=1.0; roundcap:bool=False; shear:float=0.0; nib:tuple=None; sq:float=1.0; grid:tuple=None; flare:tuple=None; stem:tuple=None; heads:tuple=None

def w_at(p,dx,dy,k=1):
    return k*math.hypot(p.wh*dx,p.wv*dy)

TOK=re.compile(r'(-?[\d.]+),(-?[\d.]+|b|t)([A-Za-z0]*)$')

def Y(p,y):
    h=p.H-p.wm/2-p.wh/2
    if y>100: return p.wh/2+h+(y-100)/100*h*p.asc
    if y<0: return p.wh/2+y/100*h*p.dsc
    return y/100*h+p.wh/2

def parse(p,s,ox,sx=1.0):
    pts=[]
    for t in s.split():
        m=TOK.match(t); assert m,(s,t)
        x=float(m[1])*p.xs*sx+ox; f=m[3]
        if m[2]=='b': y=0.0
        elif m[2]=='t': y=p.H
        else: y=Y(p,float(m[2]))
        pts.append((x-p.shear*y,y,f+('H' if p.shear and m[2] in 'bt' else '')))
    return pts

def sub(a,b): return (a[0]-b[0],a[1]-b[1])
def unit(v):
    l=math.hypot(*v); return (v[0]/l,v[1]/l),l
def isect(p1,u,p2,v):
    d=u[0]*v[1]-u[1]*v[0]
    if abs(d)<0.06: return None
    t=((p2[0]-p1[0])*v[1]-(p2[1]-p1[1])*v[0])/d
    return (p1[0]+u[0]*t,p1[1]+u[1]*t)

def corner_curve(p,A,u,v,ti,to,phi,round_,isbowl):
    """emit commands for corner at A with incoming dir u, outgoing v"""
    s=(A[0]-u[0]*ti,A[1]-u[1]*ti); e=(A[0]+v[0]*to,A[1]+v[1]*to)
    if ti<1 and to<1: return [('L',A)]
    if p.chamfer and isbowl: return [('L',s),('L',e)]
    kc=4/3*math.tan(phi/4)/max(math.tan(phi/2),1e-6)
    q=p.q if isbowl else 0
    k=kc+(1-kc)*q
    return [('L',s),('C',(s[0]+u[0]*ti*k,s[1]+u[1]*ti*k),(e[0]-v[0]*to*k,e[1]-v[1]*to*k),e)]

def g(p,v):
    """round to whole cells in a pixel face"""
    return round(v/p.grid[0])*p.grid[0] if p.grid else v

def stroke_path(p,pts,closed=False,k=1.0,kh=1.0,ox=0.0):
    if p.grid: return pixel.path(p,pts,ox,closed)
    if p.stem and not closed and len(pts)==2 and abs(pts[0][0]-pts[1][0])<1 and abs(min(pts[0][1],pts[1][1]))<1: return stem(p,pts[0][0],max(pts[0][1],pts[1][1]),k)
    if p.nib: return broad.skeleton(p,pts,closed,k*kh)
    if kh!=1: p=replace(p,wh=p.wh*kh)
    if p.roundcap and not closed: return _round_stroke(p,pts,k)
    return _stroke_path(p,pts,closed,k)

def _stroke_path(p,pts,closed=False,k=1.0):
    n=len(pts); segs=[]
    rng=range(n if closed else n-1)
    for i in rng:
        a,b=pts[i],pts[(i+1)%n]; u,l=unit(sub(b,a)); segs.append((u,l,w_at(p,*u,k)/2))
    # tangent budgets
    ns=len(segs)
    def kind(i):
        if not closed and i in(0,n-1): return 'E'
        f=pts[i][2]
        return 'R' if 'R' in f else ('0' if '0' in f else ('s' if 's' in f else 'c'))
    tin=[0]*n; tout=[0]*n
    for si,(u,l,d) in enumerate(segs):
        i,j=si,(si+1)%n; ki,kj=kind(i),kind(j)
        def small(kd,idx):
            if kd=='c': return min(p.rc,l*.34)
            if kd=='s': return min(p.rc*2.2,l*.4)
            return 0
        if ki=='R' and kj=='R': a=b=l/2
        elif ki=='R': b=small(kj,j); a=(l-b)*(.9 if kj=='E' else .96)
        elif kj=='R': a=small(ki,i); b=(l-a)*(.9 if ki=='E' else .96)
        else: a=small(ki,i); b=small(kj,j)
        if ki=='R': a=min(a*p.rR,p.Rmax)
        if kj=='R': b=min(b*p.rR,p.Rmax)
        tout[i]=a; tin[j]=b
    for i in range(n):
        if kind(i)=='R':
            m=min(tin[i],tout[i]); tin[i]=min(tin[i],m*p.asym); tout[i]=min(tout[i],m*p.asym)
        elif kind(i) in 'cs':
            m=min(tin[i],tout[i]); tin[i]=tout[i]=m
    def side(sg):
        out=[]
        idx=range(n) if closed else range(1,n-1)
        for i in idx:
            u,_,d1=segs[(i-1)%ns]; v,_,d2=segs[i%ns]; P0=pts[i][:2]
            n1=(-u[1]*sg,u[0]*sg); n2=(-v[1]*sg,v[0]*sg)
            q1=(P0[0]+n1[0]*d1,P0[1]+n1[1]*d1); q2=(P0[0]+n2[0]*d2,P0[1]+n2[1]*d2)
            cr=u[0]*v[1]-u[1]*v[0]; dt=max(-1,min(1,u[0]*v[0]+u[1]*v[1])); phi=math.acos(dt)
            A=isect(q1,u,q2,v)
            if A is None: A=((q1[0]+q2[0])/2,(q1[1]+q2[1])/2)
            off=(A[0]-P0[0],A[1]-P0[1])
            ti=tin[i]+off[0]*u[0]+off[1]*u[1]; to=tout[i]-(off[0]*v[0]+off[1]*v[1])
            outer = cr*sg<0
            bowl=kind(i)=='R'
            if kind(i)=='0':
                if p.roundcap and outer: ti=to=(d1+d2)/2*math.tan(phi/2)
                else: ti=to=0
            elif outer:
                if not bowl:
                    ti=to=tin[i]
            else:
                if bowl: ti=max(ti,p.rin); to=max(to,p.rin)
                else: ti=to=min(max(0,tin[i]*.5),p.rin)
            out.append((A,u,v,ti,to,phi,bowl))
        return out
    def ends(i,sg):
        # end point on side sg for endpoint i (0 or n-1)
        if i==0: u,_,d=segs[0]; f=pts[0][2]; P0=pts[0][:2]; outward=(-u[0],-u[1])
        else: u,_,d=segs[-1]; f=pts[-1][2]; P0=pts[-1][:2]; outward=u
        nrm=(-u[1]*sg,u[0]*sg); base=(P0[0]+nrm[0]*d,P0[1]+nrm[1]*d)
        if 'e' in f: base=(base[0]+outward[0]*d,base[1]+outward[1]*d); P0=(P0[0]+outward[0]*d,P0[1]+outward[1]*d)
        if 'H' in f: cd=(1,0)
        elif 'V' in f: cd=(0,1)
        elif p.cut and 'x' not in f and pts[i][1]>1 and abs(pts[i][1]-p.H)>1:
            a=math.radians(p.cut); 
            pr=(-u[1],u[0]); cd=(pr[0]*math.cos(a)-pr[1]*math.sin(a),pr[0]*math.sin(a)+pr[1]*math.cos(a))
        else: return base
        A=isect(base,u,P0,cd); return A or base
    def emit(lst):
        c=[]
        for (A,u,v,ti,to,phi,b) in lst: c+=corner_curve(p,A,u,v,ti,to,phi,None,b)
        return c
    def rev(lst): return [(A,(-v[0],-v[1]),(-u[0],-u[1]),to,ti,phi,b) for (A,u,v,ti,to,phi,b) in reversed(lst)]
    path=pathops.Path(); pen=path.getPen()
    def draw(cmds):
        first=cmds[0][-1] if cmds[0][0]=='L' else None
        pen.moveTo(first)
        for c in cmds[1:]:
            if c[0]=='L': pen.lineTo(c[1])
            else: pen.curveTo(c[1],c[2],c[3])
        pen.closePath()
    L,R=side(1),side(-1)
    if closed:
        draw(emit(L)); draw(emit(rev(R)))
        # make it a ring: use even-odd by simplifying
        path.fillType=pathops.FillType.EVEN_ODD
        path.simplify(fix_winding=True)
    else:
        draw([('L',ends(0,1))]+emit(L)+[('L',ends(n-1,1)),('L',ends(n-1,-1))]+emit(rev(R))+[('L',ends(0,-1))])
        path.fillType=pathops.FillType.WINDING
        path.simplify(fix_winding=True)
    return path

def _round_stroke(p,pts,k):
    pts=[list(x) for x in pts]; caps=[]
    for i,j in ((0,1),(-1,-2)):
        a,b=pts[i],pts[j]; u,l=unit(sub(a,b)); d=w_at(p,*u,k)/2
        if 'V' in a[2] or 'H' in a[2] or a[1] in (0.0,p.H):
            a[0]-=u[0]*d; a[1]-=u[1]*d
        a[2]=a[2].replace('V','').replace('H','')
        caps.append((a[0],a[1],d))
    q=_stroke_path(p,[tuple(x) for x in pts],False,k)
    parts=[q]+[ellipse(x,y,d,d) for x,y,d in caps]
    return union(parts)

def stem(p,x,y1,k=1.0):
    """an upright stem from the baseline to y1 that swells or narrows at its ends"""
    a,la,b,lb=p.stem; w=p.wv*k/2; full=y1>p.H*.8; top=p.H if full else y1; yt=top-p.wm*.5 if full else top
    la*=p.wv; lb=min(lb*p.wv,top*.6); at=a if full else 0; q=pathops.Path(); pen=q.getPen()
    n=lambda s: [(x+s*w*(1+b),0),(x+s*w*(1+b*.25),lb*.28),(x+s*w,lb*.55),(x+s*w,lb),(x+s*w,yt-la),(x+s*w,yt-la*.55),(x+s*w*(1+at*.25),yt-la*.28),(x+s*w*(1+at),yt)]
    R,L=n(1),n(-1)[::-1]
    pen.moveTo(R[0]); pen.curveTo(*R[1:4]); pen.lineTo(R[4]); pen.curveTo(*R[5:8])
    if full: pen.lineTo((R[7][0],top)); pen.lineTo((L[0][0],top))
    pen.lineTo(L[0]); pen.curveTo(*L[1:4]); pen.lineTo(L[4]); pen.curveTo(*L[5:8]); pen.closePath(); return q

def headline(p,x0,adv):
    """the headline over one letter. x0 is its left end, below zero when it runs into the letter before"""
    if not p.heads: return rect(x0,p.H-p.wm,adv+EXT,p.H)
    o,s=p.heads; o*=p.wv; a=(p.sb if x0<0 else x0-p.wv/2)-o; b=adv-p.sb+o
    if a+o<p.sb/2: a=p.sb-o
    s*=p.wm; q=pathops.Path(); pen=q.getPen(); y=p.H-p.wm
    pen.moveTo((a+s,y)); pen.lineTo((b-s,y)); pen.lineTo((b,p.H)); pen.lineTo((a,p.H)); pen.closePath(); return q

def loose(p,spec,ox,head=None):
    """which ends of the pen strokes in a letter are free, that is, touch neither another stroke
    nor the headline, which runs from x = head"""
    lines=[]
    for s in spec:
        s=s.strip()
        if s.startswith(('DOT','PX')): lines.append(None); continue
        t=s.lstrip('~!^').split('@')[0]; closed=t.endswith('z'); t=t.rstrip('z ')
        if t.startswith('%'):
            c=[(1-u)**3*g[0]+3*(1-u)**2*u*g[1]+3*(1-u)*u*u*g[2]+u**3*g[3] for g in broad.spline(broad.nodes(p,t[1:],ox,Y),closed,p.sq) for u in (i/12 for i in range(13))]
        else:
            P0=[complex(x,y) for x,y,_ in parse(p,t,ox)]; c=[a+(b-a)*i/30 for a,b in zip(P0,P0[1:]) for i in range(31)]
        lines.append(c)
    out=[]
    for i,c in enumerate(lines):
        if c is None: out.append((True,True)); continue
        f=lambda z: not (head is not None and z.imag>p.H-p.wm-.3*p.wv and z.real>head-5) and all(min(abs(z-v) for v in d)>.62*p.wv for j,d in enumerate(lines) if j!=i and d)
        out.append((f(c[0]),f(c[-1])))
    return out

def rect(x0,y0,x1,y1):
    q=pathops.Path(); pen=q.getPen(); pen.moveTo((x0,y0)); pen.lineTo((x1,y0)); pen.lineTo((x1,y1)); pen.lineTo((x0,y1)); pen.closePath(); return q

def ellipse(cx,cy,rx,ry,q=0.0,diamond=False):
    o=pathops.Path(); pen=o.getPen()
    if diamond=='wedge':
        pen.moveTo((cx-rx*1.15,cy+ry)); pen.lineTo((cx+rx*1.15,cy+ry)); pen.lineTo((cx,cy-ry*1.1)); pen.closePath(); return o
    if diamond=='square':
        return rect(cx-rx,cy-ry,cx+rx,cy+ry)
    if diamond:
        pen.moveTo((cx,cy+ry)); pen.lineTo((cx+rx,cy)); pen.lineTo((cx,cy-ry)); pen.lineTo((cx-rx,cy)); pen.closePath(); return o
    k=.5523+(1-.5523)*q
    pen.moveTo((cx+rx,cy)); pen.curveTo((cx+rx,cy+ry*k),(cx+rx*k,cy+ry),(cx,cy+ry)); pen.curveTo((cx-rx*k,cy+ry),(cx-rx,cy+ry*k),(cx-rx,cy)); pen.curveTo((cx-rx,cy-ry*k),(cx-rx*k,cy-ry),(cx,cy-ry)); pen.curveTo((cx+rx*k,cy-ry),(cx+rx,cy-ry*k),(cx+rx,cy)); pen.closePath(); return o

def _area(path):
    from fontTools.pens.areaPen import AreaPen
    a=AreaPen(None); path.draw(a); return abs(a.value)
def _raster(paths,n=0):
    """robust reference area from shapely"""
    from shapely.geometry import Polygon
    from shapely.ops import unary_union
    polys=[]
    for q in paths:
        cs=[]; cur=None
        for v,pt in q.segments:
            if v=='moveTo': cur=[pt[0]]
            elif v=='lineTo': cur.append(pt[0])
            elif v=='curveTo':
                a=cur[-1]; b,c,d=pt
                for i in range(1,17):
                    t=i/16; m=1-t
                    cur.append((m**3*a[0]+3*m*m*t*b[0]+3*m*t*t*c[0]+t**3*d[0],m**3*a[1]+3*m*m*t*b[1]+3*m*t*t*c[1]+t**3*d[1]))
            elif v=='qCurveTo':
                for q1,e1 in zip(pt[:-1],[((pt[i][0]+pt[i+1][0])/2,(pt[i][1]+pt[i+1][1])/2) for i in range(len(pt)-2)]+[pt[-1]]):
                    a=cur[-1]
                    for i in range(1,13):
                        t=i/12; m=1-t; cur.append((m*m*a[0]+2*m*t*q1[0]+t*t*e1[0],m*m*a[1]+2*m*t*q1[1]+t*t*e1[1]))
            elif v in('closePath','endPath'): cs.append(cur)
        if not cs: continue
        ps=[Polygon(c).buffer(0) for c in cs if len(c)>2]
        ps.sort(key=lambda r:-r.area)
        g=ps[0]
        for r in ps[1:]:
            g = g.difference(r) if g.buffer(1e-6).contains(r) else g.union(r)
        polys.append(g)
    return unary_union(polys)
def orient(path):
    from shapely.geometry import Polygon, Point
    cs=[]
    for c in path.contours:
        q=pathops.Path(); c.draw(q.getPen()); 
        pts=[pt for v,pp in q.segments for pt in pp[-1:]]
        g=_raster([q]); cs.append((q,g))
    out=pathops.Path(); pen=out.getPen()
    for i,(q,g) in enumerate(cs):
        if g.is_empty or g.area<4: continue
        rp=g.representative_point()
        # depth: number of larger contours containing this one
        d=sum(1 for j,(r,h) in enumerate(cs) if j!=i and h.area>g.area and h.buffer(.5).contains(g))
        cw=q.clockwise; want_cw=(d%2==1)
        if cw!=want_cw: q.reverse()
        q.draw(pen)
    return out
BAD=[]
def union(paths,name=''):
    ref=_raster(paths).area
    def attempt(ps,seq=False):
        if seq:
            r=ps[0]
            for q in ps[1:]: r=pathops.op(r,q,pathops.PathOp.UNION,fix_winding=True)
            return r
        b=pathops.OpBuilder(fix_winding=True,keep_starting_points=False)
        for q in ps: b.add(q,pathops.PathOp.UNION)
        return b.resolve()
    best=None
    for j in range(24):
        ps=paths
        if j:
            ps=[]
            for i,q in enumerate(paths):
                dx=((i*7+j*3)%11-5)*.11; dy=((i*5+j*7)%13-6)*.05
                ps.append(q.transform(1,0,0,1,dx,dy) if hasattr(q,'transform') else q)
            if j%2: ps=ps[::-1]
        try: r=orient(attempt(ps,j%3==1))
        except Exception: continue
        e=abs(_area(r)-ref)/max(ref,1)
        if best is None or e<best[0]: best=(e,r)
        if e<.004: break
    if best[0]>.004: BAD.append((name,best[0]))
    return best[1]

def clip(path,y0,y1):
    return pathops.op(path,rect(-4000,y0,8000,y1),pathops.PathOp.INTERSECTION,fix_winding=True)

EXT=10
def build(p,spec,W,matra='M',lsb=None,rsb=None,zero=False,origin=None,over=None):
    """spec: list of strings. returns (path, advance)"""
    lsb=p.sb if lsb is None else lsb; rsb=p.sb if rsb is None else rsb
    ox=lsb+p.wv/2 if origin is None else origin
    adv=g(p,W*p.xs+p.wv+lsb+rsb) if not zero else 0
    parts=[]; free=loose(p,spec,ox,None if not matra and over is not False else -EXT if matra in('M',None) else float(matra[1:])*p.xs+ox) if p.flare else [None]*len(spec)
    for s,fr in zip(spec,free):
        s=s.strip(); k=1.0; noclip=False; ctop=True
        if s.startswith('PX '): parts.append(pixel.bits(p,s,ox)); continue
        if s.startswith('DOT ') and p.grid:
            _,x,y,r=s.split(); c=round(float(x)*p.xs/p.grid[0]); y=-2 if y=='auto' else math.floor(Y(p,float(y))/p.grid[0])
            w=p.alt.get('dotw',2); parts.append(pixel.sq(p,{(c+i,y-j) for i in range(w) for j in range(w)},ox)); continue
        if s.startswith('DOT '):
            _,x,y,r=s.split(); r=max(float(r)*p.wv,p.dmin*float(r)/.72)
            shp={'round':False,'diamond':True,'square':'square','wedge':'wedge'}[p.dot]
            if p.dot in('diamond','wedge'): r*=1.22
            if p.dot=='square': r*=.9
            cy=-(r+24+.12*p.wh) if y=='auto' else Y(p,float(y))
            parts.append(ellipse(float(x)*p.xs+ox-p.shear*cy,cy,r,r,0,shp)); continue
        kh=1.0
        if s.startswith('~'): noclip=True; kh=p.mk; s=s[1:]
        if s.startswith('!'): noclip=True; s=s[1:]
        if s.startswith('^'): ctop=False; s=s[1:]
        if '@' in s: s,kk=s.split('@'); k=float(kk)
        closed=s.endswith('z'); s=s.rstrip('z ')
        if s.startswith('%'):
            q=broad.stroke(p,s[1:],ox,Y,closed,k*kh,fr)
            q=clip(q,-5000 if noclip else -14,5000 if noclip else p.H if ',t' in s or (matra=='M' if over is None else not over) else p.H+9)
        else:
            q=stroke_path(p,parse(p,s,ox),closed,k,kh,ox)
            if not noclip: q=clip(q,0,p.H if ctop else 5000)
        parts.append(q)
    if matra:
        x0=-EXT if matra=='M' else float(matra[1:])*p.xs+ox-p.shear*(p.H-p.wm/2)
        parts.append(headline(p,x0,adv))
    path=union(parts) if parts else pathops.Path()
    return path,adv

def svgd(path,sx=1,sy=1,dx=0,dy=0,nd=1):
    from fontTools.pens.transformPen import TransformPen
    pen=SVGPathPen(None,ntos=lambda v:('%.*f'%(nd,v)).rstrip('0').rstrip('.') if '.' in '%.*f'%(nd,v) else str(v))
    path.draw(TransformPen(pen,(sx,0,0,sy,dx,dy))); return pen.getCommands()
