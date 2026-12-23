"""Pixel and dot faces. The centre line of every stroke is walked on a grid of cells, one
cell wide, and the finished letter is drawn as squares or as round dots.

p.grid = (cell size, 'square' or 'dot')
Hand-set shapes: "PX x y rows" where rows are separated by "/", "#" is a filled cell,
x is the first column counted from the letter's origin and y the row of the first line
(0 is the baseline row)."""
import math
import pathops

def sq(p,cells,ox=0.0):
    """cells as slightly overlapping squares, centred on ox + column * cell"""
    u=p.grid[0]; q=pathops.Path(); pen=q.getPen(); e=.5
    for c,r in sorted(cells):
        x0,y0=ox+c*u-u/2-e,r*u-e; x1,y1=x0+u+2*e,y0+u+2*e
        pen.moveTo((x0,y0)); pen.lineTo((x1,y0)); pen.lineTo((x1,y1)); pen.lineTo((x0,y1)); pen.closePath()
    q.fillType=pathops.FillType.WINDING; q.simplify(fix_winding=True); return q

def bits(p,s,ox):
    _,x,y,rows=s.split(); x=int(x); y=int(y)
    return sq(p,{(x+i,y-j) for j,row in enumerate(rows.split('/')) for i,ch in enumerate(row) if ch=='#'},ox)

def _line(a,b):
    """cells between two cells, steps spread evenly from the middle"""
    (x0,y0),(x1,y1)=a,b; n=max(abs(x1-x0),abs(y1-y0))
    if not n: return [a]
    f=lambda v,s: math.floor(v+.5-1e-9*s)
    return [(f(x0+(x1-x0)*i/n,x1-x0),f(y0+(y1-y0)*i/n,y1-y0)) for i in range(n+1)]

def _thin(c,keep):
    """drop the extra cell where a curve turns, so that curves step corner to corner"""
    out=[]
    for i,q in enumerate(c):
        if out and i<len(c)-1 and q not in keep:
            a,b=out[-1],c[i+1]
            if abs(a[0]-b[0])==1 and abs(a[1]-b[1])==1 and (a[0]==q[0] or a[1]==q[1]) and (b[0]==q[0] or b[1]==q[1]): continue
        out.append(q)
    return out

def path(p,pts,ox,closed=False):
    """squared notation: points with corner flags. R corners lose their corner cells"""
    u=p.grid[0]; cell=lambda x,y:(round((x-ox)/u),math.floor(y/u-1e-6) if y>=p.H-1 else math.floor(y/u+1e-6))
    P=[(cell(x,y),f) for x,y,f in pts]; P=[P[0]]+[b for a,b in zip(P,P[1:]) if b[0]!=a[0]]
    n=len(P); out=set()
    for i in range(n if closed else n-1): out|=set(_line(P[i][0],P[(i+1)%n][0]))
    for i in range(n if closed else 0) or range(1,n-1):
        c,f=P[i]
        if 'R' not in f and 'k' not in f: continue
        a,b=P[i-1][0],P[(i+1)%n][0]
        if (a[0]==c[0])==(b[0]==c[0]) or not((a[0]==c[0] or a[1]==c[1]) and (b[0]==c[0] or b[1]==c[1])): continue
        la,lb=max(abs(a[0]-c[0]),abs(a[1]-c[1])),max(abs(b[0]-c[0]),abs(b[1]-c[1]))
        s=lambda v:(v>0)-(v<0); da=(s(a[0]-c[0]),s(a[1]-c[1])); db=(s(b[0]-c[0]),s(b[1]-c[1]))
        k=min(p.alt.get('round',1),la-1,lb-1)
        if k<1: continue
        for j in range(k): out.discard((c[0]+da[0]*j,c[1]+da[1]*j)); out.discard((c[0]+db[0]*j,c[1]+db[1]*j))
        out|=set(_line((c[0]+da[0]*k,c[1]+da[1]*k),(c[0]+db[0]*k,c[1]+db[1]*k)))
    return sq(p,out,ox)

def cells(p,q,x0=0.0):
    """which cells of the grid a drawn shape covers. Columns sit on x0 + n * cell"""
    from engine import _raster
    from shapely.geometry import Point
    from shapely.prepared import prep
    u=p.grid[0]; g=_raster([q])
    if g.is_empty: return set()
    a,b,c,d=g.bounds; g=prep(g)
    return {(i,j) for i in range(math.floor((a-x0)/u)-1,math.ceil((c-x0)/u)+1) for j in range(math.floor(b/u)-1,math.ceil(d/u)+1) if g.contains(Point(x0+(i+.5)*u,(j+.5)*u))}

def ink(p,cs,adv=None):
    """final outline of a set of cells whose left edges are at column * cell"""
    u,kind=p.grid[:2]
    out=pathops.Path(); pen=out.getPen()
    if not cs: return out
    if kind=='dot':
        r=u/2*p.grid[2]; k=.5523*r
        for i,j in sorted(cs):
            x,y=(i+.5)*u,(j+.5)*u
            pen.moveTo((x+r,y)); pen.curveTo((x+r,y+k),(x+k,y+r),(x,y+r)); pen.curveTo((x-k,y+r),(x-r,y+k),(x-r,y)); pen.curveTo((x-r,y-k),(x-k,y-r),(x,y-r)); pen.curveTo((x+k,y-r),(x+r,y-k),(x+r,y)); pen.closePath()
        return out
    # trace the edges, keeping the ink on the left
    edge={}
    for i,j in cs:
        for d,a,b in (((0,-1),(i,j),(i+1,j)),((1,0),(i+1,j),(i+1,j+1)),((0,1),(i+1,j+1),(i,j+1)),((-1,0),(i,j+1),(i,j))):
            if (i+d[0],j+d[1]) not in cs: edge.setdefault(a,[]).append(b)
    while edge:
        s=min(edge); c=[s]; pv=None
        while True:
            a=c[-1]; o=edge[a]
            if len(o)>1 and pv:       # two cells meet at a corner: turn left, so they stay apart
                dx,dy=a[0]-pv[0],a[1]-pv[1]; o.sort(key=lambda b:-(dx*(b[1]-a[1])-dy*(b[0]-a[0])))
            b=o.pop(0)
            if not o: del edge[a]
            pv=a
            if b==s: break
            c.append(b)
        m=len(c); c=[c[i] for i in range(m) if (c[i][0]-c[i-1][0])*(c[(i+1)%m][1]-c[i][1])!=(c[i][1]-c[i-1][1])*(c[(i+1)%m][0]-c[i][0])]
        # a hair of overlap where the headline meets the next letter
        X=lambda v,y: v*u-(8 if v==0 and y in(p.H,p.H-u) and (0,round(p.H/u)-1) in cs else 0)+(8 if adv and v*u==adv and y in(p.H,p.H-u) else 0)
        pen.moveTo((X(*(c[0][0],c[0][1]*u)),c[0][1]*u))
        for x,y in c[1:]: pen.lineTo((X(x,y*u),y*u))
        pen.closePath()
    return out
