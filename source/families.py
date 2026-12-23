"""Settings for every family and style. Change a number here and rebuild."""
import dataclasses, math, re
from engine import P
import cursive, sans, cells, neighbours
import glyphs as _g
def _inset(k,reps):
    W,m,s=_g.G[k]; s=list(s)
    for a,b in reps:
        assert any(a in x for x in s),(k,a); s=[x.replace(a,b) for x in s]
    return (W,m,s)
# round faces: tuck inner strokes inside the curve of the right-hand arm
ROUND={'ভ':_inset('ভ',[('80,40 30','73,40 30')]),'ড':_inset('ড',[('36,40R 78,40','36,40R 71,40')]),'ড়':_inset('ড়',[('36,40R 78,40','36,40R 71,40')]),'উ':_inset('উ',[('36,40R 78,40','36,40R 71,40')]),
 'ঊ':_inset('ঊ',[('52,40R 94,40','52,40R 87,40'),('22,0R 62,0','22,0R 48,0')]),'ঙ':_inset('ঙ',[('30,38R 80,38','30,38R 73,38')]),'৬':_inset('৬',[('40,40R 78,40','40,40R 71,40')]),
 'জ':_inset('জ',[('68,40 32','62,40 32')]),'জ্ঞ':_inset('জ্ঞ',[('68,40 30','64,40 30')]),'জ্জ':_inset('জ্জ',[('120,40 84','114,40 84')])}

F={}
F['Janala']=dict(
 Light=(P(H=640,xs=6.8,wh=36,wv=38,wm=36,sb=50,Rmax=165,asym=1.2,q=.22,rc=14,rin=24,alt=dict(kt=1.0)),300),
 Regular=(P(H=640,xs=6.9,wh=66,wv=71,wm=66,sb=44,Rmax=165,asym=1.2,q=.22,rc=16,alt=dict(kt=.95)),400),
 Bold=(P(H=640,xs=7.6,wh=104,wv=122,wm=104,sb=32,Rmax=170,asym=1.2,q=.22,rc=18,rin=8,asc=1.25,dsc=1.3,mk=.86,alt=dict(kt=.84,ht=.66,hb=.62,drop=.36,xk=.94)),700))
F['Dalan']=dict(Black=(P(H=640,xs=8.0,wh=112,wv=136,wm=112,sb=26,rR=1,Rmax=104,asym=1,rc=0,chamfer=True,rin=0,dot='square',asc=1.3,dsc=1.35,mk=.8,alt=dict(G={'ঠ':(64,'M',['!28,140 28,108c 64,66R 64,0R 2,0R 2,46c 30,46c 30,96'])},kt=.76,ht=.66,hb=.62,drop=.38,xk=.94)),900))
F['Nodi']=dict(Regular=(P(H=620,xs=7.3,wh=74,wv=78,wm=74,sb=40,rR=1,Rmax=900,asym=1.12,q=.04,rc=60,rin=20,roundcap=True,alt=dict(kt=.95,G=ROUND)),400))
F['Minar']=dict(Medium=(P(H=720,xs=4.5,wh=68,wv=92,wm=68,sb=30,rR=1,Rmax=150,asym=1.9,q=.3,rc=10,rin=10,alt=dict(kt=.8)),500))
# Pen faces. Khagra: a reed held nearly flat, so level strokes are heavy, on the squared
# skeleton of Janala. Kolom: upright and cursive, joined through curves.
def _pen(**k):
    r,a=k['nib']; c,n=math.cos(math.radians(a)),math.sin(math.radians(a)); k['wh']=k['wv']*math.sqrt((n*n+r*r*c*c)/(c*c+r*r*n*n))
    k.setdefault('wm',k['wh']); return P(**k)
def _swap(k,*r):
    W,m,st=_g.G[k]; st=list(st)
    for a,b in r:
        assert any(a in x for x in st),(k,a); st=[x.replace(a,b) for x in st]
    return (W,m,st)
# a slanted cut must not show where two strokes meet
_K={'খ':_swap('খ',('36,96 ','36,t ')),'ঋ':_swap('ঋ',('32,98 ','32,90 ')),'হ':_swap('হ',('!2,23V','!10,18')),'ই':_swap('ই',('!2,23V','!10,18')),'ছ':_swap('ছ',('!7,19V','!15,14')),'২':_swap('২',('!3,21V','!11,16'))}
def _air(k):
    """heavy level strokes need more room under the headline"""
    W,m,st=_K.get(k) or _g.G[k]
    return (W,m,[re.sub(r',(7[0-9])(?=R| |$)',lambda q:f',{int(q[1])-6}',x) for x in st])
_K.update({k:_air(k) for k in 'কতহছলনঅআইজঊ'})
F['Khagra']=dict(Regular=(_pen(H=630,xs=7.3,wv=58,nib=(.42,108),sb=46,Rmax=150,asym=1.2,q=.2,rc=20,rin=0,dot='diamond',dmin=66,asc=1.2,dsc=1.25,mk=.78,alt=dict(kt=.72,ktv=.72,ht=.66,hb=.64,drop=.38,G=_K)),400))
_L=cursive.letters(); _T={k:v[2] for k,v in cursive.letters(foot=False).items()}; _B={k:v[2] for k,v in cursive.letters(entry=False).items()}
_C=dict(G=_L,TF=_T,BF=_B,S=cursive.signs(),B=cursive.below(),A=cursive.above(),arc=cursive.arc,flag=cursive.FLAG_T,LINK={'থ':(72,100),'দ':(70,46),'ধ':(70,100),'ভ':(80,40)},ALIGN={'থ':72,'ভ':80})
F['Kolom']=dict(
 Regular=(_pen(H=640,xs=7.1,wv=75,nib=(.6,40),sb=44,rin=12,alt=dict(kt=.92,ktv=.92,**_C)),400),
 Bold=(_pen(H=640,xs=7.8,wv=118,nib=(.66,40),sb=34,rin=8,asc=1.25,dsc=1.3,mk=.84,alt=dict(kt=.82,ktv=.82,ht=.66,hb=.62,drop=.36,xk=.94,**_C)),700))

# Plain faces, drawn with an even or slightly flat pen.
def _plain(kind,**k):
    L=sans.letters(kind); s={a:b[2] for a,b in L.items()}
    return dict(G=L,TF=s,BF=s,S=sans.signs(),arc=sans.arc,flag=sans.FLAG_T,LINK={'থ':(72,100),'দ':(70,46),'ধ':(70,100),'ভ':(80,40)},ALIGN={'থ':72,'ভ':80},**k)
F['Nirob']=dict(
 Light=(_pen(H=650,xs=6.5,wv=50,nib=(.92,0),sq=1.05,sb=42,Rmax=200,asym=1.3,q=.12,rc=12,alt=_plain('neo',kt=1,ktv=1)),300),
 Regular=(_pen(H=650,xs=6.5,wv=80,nib=(.9,0),sq=1.05,sb=36,Rmax=200,asym=1.3,q=.12,rc=12,alt=_plain('neo',kt=.92,ktv=.92)),400),
 Bold=(_pen(H=650,xs=7.0,wv=130,nib=(.84,0),sq=1.06,sb=26,Rmax=200,asym=1.3,q=.12,rc=14,asc=1.17,dsc=1.25,mk=.84,alt=_plain('neo',kt=.8,ktv=.8,ht=.66,hb=.62,drop=.36,xk=.94)),700))
F['Britto']=dict(
 Light=(_pen(H=640,xs=5.75,wv=44,nib=(1,0),sb=50,Rmax=900,asym=1,q=0,rc=0,asc=1.1,alt=_plain('geo',kt=1,ktv=1)),300),
 Regular=(_pen(H=640,xs=5.75,wv=70,nib=(1,0),sb=44,Rmax=900,asym=1,q=0,rc=0,asc=1.15,alt=_plain('geo',kt=.93,ktv=.93)),400),
 Bold=(_pen(H=640,xs=6.3,wv=116,nib=(.94,0),sb=32,Rmax=900,asym=1,q=0,rc=0,asc=1.25,dsc=1.3,mk=.84,alt=_plain('geo',kt=.8,ktv=.8,ht=.66,hb=.62,drop=.36,xk=.94)),700))
F['Doptor']=dict(
 Regular=(_pen(H=650,xs=6.5,wv=76,nib=(.74,24),sb=44,Rmax=200,asym=1.3,q=.08,rc=12,alt=_plain('hum',kt=.92,ktv=.92)),400),
 Bold=(_pen(H=650,xs=7.1,wv=122,nib=(.74,24),sb=32,Rmax=200,asym=1.3,q=.08,rc=14,asc=1.18,dsc=1.3,mk=.84,alt=_plain('hum',kt=.8,ktv=.8,ht=.66,hb=.62,drop=.36,xk=.94)),700))
F['Hisab']=dict(
 Regular=(_pen(H=650,xs=6.3,wv=68,nib=(.94,0),sq=1.14,sb=46,Rmax=130,asym=1,q=.3,rc=8,alt=_plain('eng',kt=.95,ktv=.95)),400),
 Bold=(_pen(H=650,xs=7.0,wv=112,nib=(.9,0),sq=1.14,sb=34,Rmax=130,asym=1,q=.3,rc=10,asc=1.2,dsc=1.3,mk=.86,alt=_plain('eng',kt=.82,ktv=.82,ht=.66,hb=.62,drop=.36,xk=.94)),700))
F['Jontro']=dict(
 Regular=(P(H=640,xs=7.1,wh=66,wv=70,wm=66,sb=46,rR=1,Rmax=78,asym=1,rc=0,chamfer=True,rin=0,dot='square',alt=dict(kt=.95,G=sans.boxes())),400),
 Bold=(P(H=640,xs=7.7,wh=100,wv=112,wm=100,sb=34,rR=1,Rmax=92,asym=1,rc=0,chamfer=True,rin=0,dot='square',asc=1.25,dsc=1.3,mk=.86,alt=dict(kt=.84,ht=.66,hb=.62,drop=.36,xk=.94,G=sans.boxes())),700))

# Pixel faces. Marks and punctuation are set cell by cell.
def _grid(u,rows,kind,fill=1,**k):
    H=u*rows; px=lambda x,y,r: (0,[f'PX {x} {y} {r}']); c='#.#.#/.###.'
    M={'u':px(-4,-1,'....#../.####../#...##./.###..#'),'uu':px(-4,-1,'....#../.####../#...#../.######'),'ri':px(-3,-1,'..##../##..../..##../....##'),
     'raph':px(-6,-1,'......#/#.....#/.######'),'reph':px(-1,rows+2,'..#/.#./#..'),'hasanta':px(0,-2,'#../.#./..#'),
     'bop':px(-4,-1,'....#/..###/##..#/..#.#/...##'),'mop':px(-4,-1,'..#.#/.####/#...#/.#..#'),
     'candra':px(-2,rows+2,c),'candra.fl':px(-2,rows+4,c),'candra.up':px(-2,rows+k.pop('up',6),c),'candra.side':px(k.pop('side',5),rows+4,c)}
    t=rows-1
    Q={'.':(4,'PX 1 1 ##/##'),':':(4,f'PX 1 {rows//2+2} ##/##/'+'../'*(rows//2-1)+'##/##'),',':(4,'PX 1 1 ##/##/.#/#.'),';':(4,f'PX 1 {rows//2+2} ##/##/'+'../'*(rows//2-1)+'##/##/.#/#.'),
     '!':(4,f'PX 1 {t} '+'##/'*(rows-4)+'../../##/##'),'?':(8,f'PX 1 {t} .####./#....#/'+'.....#/'*(rows-9)+'....#./..##../..#.../'+'....../'*(1 if rows<11 else 2)+'..##../..##..'),
     '-':(7,f'PX 1 {rows//2} #####'),'–':(10,f'PX 1 {rows//2} ########'),'…':(10,'PX 1 1 ##.##.##/##.##.##'),
     '(':(5,f'PX 1 {rows} ..#/.#./'+'#../'*(rows-3)+'.#./..#'),')':(5,f'PX 1 {rows} #../.#./'+'..#/'*(rows-3)+'.#./#..'),
     '’':(4,f'PX 1 {t} ##/##/.#/#.'),'‘':(4,f'PX 1 {t} .#/#./##/##'),'”':(7,f'PX 1 {t} ##.##/##.##/.#..#/#..#.'),'“':(7,f'PX 1 {t} .#..#/#..#./##.##/##.##'),
     "'":(3,f'PX 1 {t} #/#/#'),'"':(5,f'PX 1 {t} #.#/#.#/#.#')}
    k['alt'].update(kt=1,ktv=1,PXM=M,PXP=Q)
    return P(H=H,wh=u,wv=u,wm=u,sb=u,rc=0,rin=0,dot='square',grid=(u,kind,fill),**k)
def _set(p,rows):
    """hand-set letters for a face with this many rows"""
    G,S,left=cells.letters(p,rows); assert not left,left
    p.alt.update(G=G,SX=S); return p
F['Chouko']=dict(Regular=(_set(_grid(52,12,'square',xs=6.85,alt=dict(gap=2,lowr=-27,dotw=2)),12),400))
F['Bindu']=dict(Regular=(_set(_grid(60,10,'dot',.94,xs=7.9,up=5,alt=dict(gap=1,lowr=-33,dotw=1)),10),400))

# Old hands. Puthi: a palm-leaf manuscript pen with pointed arches and widening ends.
def _old(L,**k):
    s={a:b[2] for a,b in L.items()}
    return dict(G=L,TF=s,BF=s,S=sans.signs(),arc=sans.arc,flag=sans.FLAG_T,LINK={'থ':(72,100),'দ':(70,46),'ধ':(70,100),'ভ':(80,40)},ALIGN={'থ':72,'ভ':80},**k)
F['Puthi']=dict(Regular=(_pen(H=640,xs=6.9,wv=70,nib=(.5,24),flare=(.75,2.2),stem=(.3,1.2,.62,1.9),sb=48,Rmax=150,asym=1.3,q=.1,rc=10,asc=1.1,dsc=1.15,alt=_old(sans.manuscript(),kt=.84,ktv=.84,ht=.62,hb=.6)),400))
# Shila: cut in stone. Each letter keeps its own nail head, strokes narrow to a point.
F['Shila']=dict(Regular=(_pen(H=620,xs=6.7,wv=80,nib=(.62,26),sq=.94,flare=(-.6,3.4),stem=(1.25,1.9,-.42,5.5),heads=(.6,1.5),dot='wedge',dmin=66,sb=74,Rmax=150,asym=1.3,q=0,rc=0,asc=1.15,dsc=1.15,alt=_old(sans.inscription(),kt=.84,ktv=.84,ht=.62,hb=.6)),400))

# Neighbours: Janala's bones with one idea from another script each. See neighbours.py.
def _near(f,**k):
    g,s,up,lo=f(); return dict(G=g,SX=s,TF=up,BF=lo,usual=True,**k)
_J=dict(H=640,asym=1.2,q=.22)
F['Chhata']=dict(
 Regular=(P(**_J,xs=6.9,wh=70,wv=76,wm=70,sb=38,rR=1,Rmax=190,rc=16,alt=_near(neighbours.chhata,kt=.9)),400),
 Bold=(P(**_J,xs=7.8,wh=100,wv=120,wm=100,sb=28,rR=1,Rmax=195,rc=18,rin=8,asc=1.25,dsc=1.3,mk=.86,alt=_near(neighbours.chhata,kt=.8,ht=.66,hb=.62,drop=.36,xk=.94)),700))
F['Uthan']=dict(
 Regular=(P(H=640,xs=7.3,wh=70,wv=78,wm=70,sb=42,Rmax=78,asym=1,q=.34,rc=20,rin=0,alt=_near(neighbours.uthan,kt=.92)),400),
 Bold=(P(H=640,xs=8.0,wh=104,wv=122,wm=104,sb=32,Rmax=92,asym=1,q=.34,rc=22,rin=0,asc=1.25,dsc=1.3,mk=.86,alt=_near(neighbours.uthan,kt=.82,ht=.66,hb=.62,drop=.36,xk=.94)),700))
F['Nolok']=dict(Regular=(P(**_J,xs=7.0,wh=62,wv=68,wm=62,sb=44,Rmax=165,rc=16,alt=_near(neighbours.nolok,kt=.95)),400))
F['Bera']=dict(
 Regular=(P(H=700,xs=4.95,wh=62,wv=80,wm=62,sb=34,rR=1,Rmax=900,asym=1.35,q=.05,rc=14,asc=.86,alt=_near(neighbours.bera,kt=.85)),400),
 Bold=(P(H=700,xs=5.75,wh=90,wv=122,wm=90,sb=26,rR=1,Rmax=900,asym=1.35,q=.05,rc=16,rin=8,mk=.84,asc=.85,dsc=1.15,alt=_near(neighbours.bera,kt=.78,ht=.64,hb=.6,drop=.32,xk=.94)),700))
F['Dheu']=dict(Regular=(_pen(H=530,xs=10.0,wv=68,nib=(.5,38),sb=52,rin=12,asc=1.35,dsc=1.45,alt=dict(kt=.9,ktv=.9,**_C)),400))

def between(a,b,t):
    """a style part of the way from a to b. Every number moves by the same share"""
    usual=dict(kt=.88,ktv=None,hb=.58,ht=.60,drop=.28,xk=.92); mix=lambda u,v:round(u+(v-u)*t,4); k={}
    for f in dataclasses.fields(P):
        u,v=getattr(a,f.name),getattr(b,f.name)
        if type(u) in (int,float) and type(v) in (int,float): k[f.name]=mix(u,v)
        elif isinstance(u,tuple) and isinstance(v,tuple) and len(u)==len(v): k[f.name]=tuple(mix(x,y) if type(x) in (int,float) else x for x,y in zip(u,v))
        else: k[f.name]=u
    d=dict(a.alt); g=lambda q,n: q.alt.get(n,min(1,q.alt.get('kt',.88)+.1) if n=='ktv' else usual[n])
    for n in usual: d[n]=mix(g(a,n),g(b,n))
    if 'G' in d: d['G']=dict(d['G'])
    k['alt']=d; return P(**k)
def _zero(p):
    """a true circle for the zero of Britto"""
    r=1.02*(p.H-p.wh)/p.xs; p.alt['G']['০']=(r,None,[f'%0,50N {r/2:g},101E {r:g},50S {r/2:g},-1W z'])

_ref={}
def classes():
    """widths of Janala's letters and stacks, in grid units"""
    if not _ref:
        from mkfont import glyphset
        _ref.update({k:a['W'] for k,a in glyphset(F['Janala']['Regular'][0])[1].items() if a})
    return _ref

LATIN=dict(
 Regular=(P(H=600,xs=6.6,wh=64,wv=72,wm=64,sb=44,Rmax=150,asym=1.2,q=.22,rc=14),400),
 Bold=(P(H=600,xs=7.2,wh=100,wv=122,wm=100,sb=34,Rmax=160,asym=1.2,q=.22,rc=16,rin=8,mk=.9),700))

# SemiBold is drawn between Regular and Bold, wherever a family has both.
def _semi(d): return {k:v for n in ('Light','Regular','SemiBold','Bold') if (v:=((between(d['Regular'][0],d['Bold'][0],.56),600) if n=='SemiBold' else d.get(n))) for k in (n,)}
for _n,_d in F.items():
    if 'Bold' in _d: F[_n]=_semi(_d)
LATIN=_semi(LATIN)
for _p,_w in F['Britto'].values(): _zero(_p)
