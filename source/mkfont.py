"""Builds a Bangla font: glyph set, stacked conjuncts, shaping rules, metadata."""
import math, os, re
from dataclasses import replace
from engine import *
import engine
from glyphs import *
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.t2CharStringPen import T2CharStringPen
from fontTools.pens.recordingPen import RecordingPen
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from shapely.geometry import LineString
import pen as broad
import pixel, cells
HAS='\u09cd'
PUNCT='.,:;!?-–()‘’“”…'+"'"+'"'+''.join(SYM)
def tr(path,dx=0,dy=0,sx=1,sy=1): return path.transform(sx,0,0,sy,dx,dy)
def notdef(p):
    q=pathops.op(rect(60,0,440,p.H),rect(110,50,390,p.H-50),pathops.PathOp.DIFFERENCE,fix_winding=True); return engine.orient(q)
def finish(fb,p,bold):
    """metadata shared by every font: OFL text, vertical metrics, Windows-only names"""
    f=fb.font; os2=f['OS/2']; hi=lo=0
    gs=f.getGlyphSet()
    from fontTools.pens.boundsPen import BoundsPen
    for n in f.getGlyphOrder():
        b=BoundsPen(gs); gs[n].draw(b)
        if b.bounds: lo=min(lo,b.bounds[1]); hi=max(hi,b.bounds[3])
    os2.usWinAscent=max(1080,math.ceil(hi)); os2.usWinDescent=max(420,math.ceil(-lo))
    os2.fsSelection|=1<<7; os2.version=4; os2.ulCodePageRange1=1; os2.ulCodePageRange2=0; os2.fsType=0; os2.achVendID='TNZR'
    # fixed dates keep rebuilds byte-identical
    f.recalcTimestamp=False; f['head'].created=f['head'].modified=3881520000; f['head'].fontRevision=float(REVISION)
    nt=f['name']; nt.removeNames(platformID=1)
    for i,t in ((0,COPYRIGHT),(8,'Tanzir Rahman'),(11,'https://tanziro.com'),(12,'https://tanziro.com'),(13,LICENSE),(14,'https://openfontlicense.org')): nt.setName(t,i,3,1,0x409)
def slab(x,w,y0,y1,sh):
    if not sh: return rect(x-w/2,y0,x+w/2,y1)
    q=pathops.Path(); pen=q.getPen(); a,b=x-sh*y0,x-sh*y1
    pen.moveTo((a-w/2,y0)); pen.lineTo((a+w/2,y0)); pen.lineTo((b+w/2,y1)); pen.lineTo((b-w/2,y1)); pen.closePath(); return q
def nm(ch): return '_'.join('u%04X'%ord(c) for c in ch)

def glyphset(p,spec=None,only=None):
    G2=dict(G); G2.update(p.alt.get('G',{})); S2=dict(S); S2.update(p.alt.get('S',{})); S2.update(p.alt.get('SX',{})); B2=dict(B); B2.update(p.alt.get('B',{})); A2=dict(A); A2.update(p.alt.get('A',{}))
    out={}; anch={}
    ox=p.sb+p.wv/2
    def yy(y): return Y(p,y)
    for ch,(W,m,st) in G2.items():
        q,adv=build(p,st,W,m); out[ch]=(q,adv)
        b=BLW.get(ch,W); b=b if isinstance(b,tuple) else (b,0)
        for x in re.findall(r'(-?[\d.]+),b(?= |$)',' '.join(st)):       # marks hang exactly from the stem
            if b[1]==0 and abs(float(x)-b[0])<=4: b=(float(x),0)
        anch[ch]=dict(blw=(b[0]*p.xs+ox,yy(b[1])-yy(0)),abv=(min(W,b[0] if ch in('ক','ফ','ঝ') else W)*p.xs+ox,p.H),can=(adv/2+p.shear*p.H,p.H),W=W)
    # stacks
    kt=p.alt.get('kt',.88); ktv=p.alt.get('ktv',min(1,kt+.1)); hb=p.alt.get('hb',.58); ht=p.alt.get('ht',.60); drop=p.alt.get('drop',.28); xk=p.alt.get('xk',.92)
    def subp(h): return replace(p,H=p.H*h,xs=p.xs*xk,wh=p.wh*kt,wv=p.wv*ktv,wm=p.wh*kt,Rmax=p.Rmax*.66,rc=p.rc*.8,rin=p.rin*.7)
    pt,pb=subp(ht),subp(hb)
    if p.stem: pt.stem=(p.stem[0],p.stem[1],0,p.stem[3]); pb.stem=(0,p.stem[1],p.stem[2],p.stem[3])     # smooth where the two letters meet
    cachet={};cacheb={}
    for cj in CONJ:
        if only is not None and cj not in only: continue
        a,b=cj[0],cj[2]
        if p.grid:
            cs,W,m,mk,lo=cells.stack(p,a,b); u=p.grid[0]; adv=W*u+2*p.sb
            parts=[pixel.sq(p,cs,ox)]
            if m is not None: parts.append(rect(-EXT if m==0 else ox+m*u,p.H-u,adv+EXT,p.H))
            out[cj]=(union(parts,cj),adv); anch[cj]=dict(blw=(mk*u+ox,lo*u),abv=((W-1)*u+ox,p.H),can=(adv/2,p.H),W=W*u/p.xs); continue
        if a not in cachet:
            W,m,st=G2[a]; st=(p.alt.get('TF',{}).get(a) or TF.get(a,st)); q,_=build(pt,st,W,None,origin=0,over=m!='M')
            cachet[a]=(tr(q,0,p.H-pt.H),W)
        if b not in cacheb:
            W,m,st=G2[b]; st=[s for s in (p.alt['BF'][b] if 'BF' in p.alt else st) if not s.startswith('~')] if b=='ট' else (p.alt['BF'][b] if 'BF' in p.alt else st if b in p.alt.get('G',{}) else BF.get(b,st))
            if b=='ঠ': st=['%30,98S 30,68S 15,47W 2,23S 34,0E 66,40N 42,95:140'] if 'S' in p.alt else ['30,96 30,50R 2,46R 2,0R 64,0R 64,70R 40,96']
            q,_=build(pb,st,W,None,origin=0)
            cacheb[b]=(tr(q,0,-p.H*drop),W)
        qa,Wa=cachet[a]; qb,Wb=cacheb[b]
        al={**ALIGN,**p.alt.get('ALIGN',{})}.get(b,Wb)
        shift=engine.g(p,Wa*pt.xs-al*pb.xs)
        if a in 'কফ': shift=engine.g(p,(BLW[a]+18)*pt.xs-al*pb.xs)
        parts=[tr(qa,-p.shear*(p.H-pt.H),0),tr(qb,shift+p.shear*p.H*drop,0)]
        lx,ly={**LINK,**p.alt.get('LINK',{})}.get(b,(Wb,100)); X=engine.g(p,lx*pb.xs)+shift; y0=Y(pb,ly)-p.H*drop-(0 if ly<100 else pb.wh/2)-(.35*pb.wv if p.nib else 0)
        X=max(X,0)
        poly=engine._raster([parts[0]]); hit=poly.intersection(LineString([(X,-50),(X,p.H)]))
        y1=hit.bounds[1]+pt.wh*(.45 if p.nib else .6) if not hit.is_empty else p.H*.5
        w=pb.wv
        if b in 'টঢ' and y1>p.H*.62:
            y1=Y(pb,100)-p.H*drop; X2=engine.g(p,Wb*pb.xs)+shift
            hit=poly.intersection(LineString([(X2,-50),(X2,p.H)])); yb=hit.bounds[1]+pt.wh*.6 if not hit.is_empty else p.H*.6
            parts.append(slab(X2,w,Y(pb,34)-p.H*drop,yb,p.shear))
        parts.append(slab(X,w,y0,y1,p.shear))
        L=min(0,shift); R=max(engine.g(p,Wa*pt.xs),engine.g(p,Wb*pb.xs)+shift)
        dx=ox-L; adv=R-L+p.wv+2*p.sb
        W0,m0,_s=G2[a]
        mx=-EXT if m0=='M' else (float(m0[1:])*pt.xs+dx-p.shear*(p.H-p.wm/2) if m0 else None)
        parts=[tr(q,dx,0) for q in parts]
        if mx is not None: parts.append(engine.headline(p,mx,adv))
        if b=='ট' and a!='ট':
            fx=dx+shift
            f=[broad.stroke(p,p.alt['flag'].format(4,17,40,58)[2:],fx,Y,False,p.mk)] if 'S' in p.alt else [stroke_path(p if p.nib else replace(p,wh=p.wh*p.mk),[(fx+v[0]*p.xs*xk-p.shear*Y(p,v[1]),Y(p,v[1]),v[2]) for v in ((4,138,''),(4,122,'R'),(58,122,'R'),(58,100,''))],k=p.mk if p.nib else 1,ox=fx)]
            parts+=f
        out[cj]=(union(parts,cj),adv)
        anch[cj]=dict(blw=((R if b not in BLW else (BLW[b] if not isinstance(BLW[b],tuple) else BLW[b][0])*pb.xs+shift)+dx,-p.H*drop),abv=(R+dx,p.H),can=(adv/2,p.H),W=(R-L)/p.xs)
    for k in ('ড়','ঢ়'):
        W,mm,st=G2[k]; st=[('DOT 5 auto .72' if s.startswith('DOT') else s) for s in st]
        q,adv=build(p,st,W,mm); out[k+'.l']=(q,adv); anch[k+'.l']=dict(anch[k]); anch[k+'.l']['blw']=((W-10)*p.xs+ox,0)
    # spacing signs
    for k,(W,m,st) in S2.items():
        kw={}
        if k in ('e','ai'): kw=dict(lsb=p.sb,rsb=0)
        q,adv=build(p,st,W,m,**kw); out['.'+k]=(q,adv)
        anch['.'+k]=dict(blw=(adv/2,0),abv=(W*p.xs+ox,p.H),can=(adv/2,p.H),W=W)
    for k,h in (('i',0),('ii',0)):
        for suf,L,up in (('n',46,0),('w',92,0),('h',62,26)):
            base=S2[k][2]; T=[]
            for t in base:
                if t.startswith('~'):
                    t=t.replace('62,',f'{L},').replace('-66,',f'-{L+4},').replace('-34,',f'-{int(L*.52)},')
                    if up:
                        t=re.sub(r',(1[1-3]\d)',lambda m:','+str(int(m[1])+up),t)
                T.append(t)
            if 'S' in p.alt: T=p.alt['arc'](k,L,up)
            q,adv=build(p,T,0,'M'); out[f'.{k}.{suf}']=(q,adv); anch[f'.{k}.{suf}']=anch['.'+k]
    marks={}
    for k,st in list(B2.items())+list(A2.items()):
        q,_=build(p,st,0,None,zero=True,origin=0)
        # drop is measured from skeleton baseline centre; shift so y=0 anchors to the base outline
        marks[k]=q
    marks.update(raised_candra(p,anch,out,ox))
    for k,(a,st) in p.alt.get('PXM',{}).items(): marks[k]=build(p,st,0,None,zero=True,origin=0)[0]
    if p.grid:
        u=p.grid[0]
        for a in anch.values():
            for k in ('blw','abv','can'):
                x,y=a[k]; a[k]=((round((x-ox)/u))*u+ox,round(y/u)*u)
    r=max(.62*p.wv,p.dmin*.9)
    dt={'round':False,'diamond':True,'square':'square','wedge':'wedge'}[p.dot]
    s=p.sb*1.2
    def dotg(*c): return union([ellipse(s+r+x,r+y,r,r,0,dt) for x,y in c])
    h=p.H
    out['.']=(dotg((0,0)),2*r+2*s); out[':']=(dotg((0,0),(0,h*.55)),2*r+2*s)
    com=[ellipse(s+r,r,r,r,0,dt),stroke_path(p,[(s+r*1.3,r,''),(s+r*.4,-r*1.6,'')])]
    out[',']=(union(com),2*r+2*s)
    out['?']=build(p,['0,72 0,100R 50,100R 50,52R 24,52R 24,26'],50,None); 
    q,adv=out['?']; out['?']=(union([q,ellipse(24*p.xs+ox,r,r,r,0,dt)]),adv)
    q,adv=build(p,['0,t 0,28'],0,None); out['!']=(union([q,ellipse(ox,r,r,r,0,dt)]),adv)
    out['-']=build(p,['0,46 40,46'],40,None); out['–']=build(p,['0,46 66,46'],66,None)
    out['(']=build(p,['!22,118 0,118R 0,-14R 22,-14'],22,None); out[')']=build(p,['!0,118 22,118R 22,-14R 0,-14'],22,None)
    def q1(x): return ellipse(s+r+x,h-r,r,r,0,dt),stroke_path(p,[(s+r*1.3+x,h-r,''),(s+r*.4+x,h-r*3.2,'')])
    out['’']=(union(q1(0)),2*r+2*s); out['”']=(union(q1(0)+q1(2.7*r)),4.7*r+2*s)
    def q2(x): return ellipse(s+r+x,h-r*2.4,r,r,0,dt),stroke_path(p,[(s+r*.7+x,h-r*2.4,''),(s+r*1.6+x,h,'')])
    out['‘']=(union(q2(0)),2*r+2*s); out['“']=(union(q2(0)+q2(2.7*r)),4.7*r+2*s)
    out[';']=(union([out[':'][0],out[','][0]]),out[':'][1]); out["'"]=(stroke_path(p,[(s+r,p.H,''),(s+r,p.H*.68,'')]),2*r+2*s)
    out['"']=(union([stroke_path(p,[(s+r+d,p.H,''),(s+r+d,p.H*.68,'')]) for d in (0,2.9*r)]),4.9*r+2*s)
    out['…']=(dotg((0,0),(3.6*r,0),(7.2*r,0)),9.2*r+2*s)
    for ch,(W,mm,st) in SYM.items(): out[ch]=build(p,st,W,mm)
    for ch,(n,st) in p.alt.get('PXP',{}).items(): out[ch]=(build(p,[st],0,None,zero=True,origin=p.grid[0]/2)[0],n*p.grid[0])
    for ch in PUNCT: anch.setdefault(ch,None)
    return out,anch,marks

with open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'VERSION')) as _f: VERSION=_f.read().strip()
_a,_b,_c=(int(x) for x in VERSION.split('.')); REVISION=f'{_a}.{_b:02d}{_c}'   # 1.0.0 -> 1.000
SNAP=[]
COPYRIGHT='Copyright 2026 Tanzir Rahman (https://github.com/tanzir71/bangla-fonts)'
LICENSE='This Font Software is licensed under the SIL Open Font License, Version 1.1. This license is available with a FAQ at: https://openfontlicense.org'
def clean(path,tol=1.2):
    rec=RecordingPen(); path.draw(rec); cs=[]; cur=None
    for op,a in rec.value:
        if op=='moveTo': cur=[('M',[a[0]])]
        elif op=='lineTo': cur.append(('L',list(a)))
        elif op=='curveTo': cur.append(('C',list(a)))
        elif op=='qCurveTo':
            es=[((a[i][0]+a[i+1][0])/2,(a[i][1]+a[i+1][1])/2) for i in range(len(a)-2)]+[a[-1]]
            for q,e in zip(a[:-1],es):
                p0=cur[-1][1][-1]
                cur.append(('C',[(p0[0]+2/3*(q[0]-p0[0]),p0[1]+2/3*(q[1]-p0[1])),(e[0]+2/3*(q[0]-e[0]),e[1]+2/3*(q[1]-e[1])),e]))
        else: cs.append(cur)
    out=[]
    def R(pt):
        y=pt[1]
        for s_ in SNAP:
            if abs(y-s_)<=1.6: y=s_; break
        return (round(pt[0]),round(y))
    for c in cs:
        seg=[]; pos=c[0][1][0]; st=pos
        for k,a in c[1:]:
            e=a[-1]
            if math.dist(pos,e)<tol: 
                continue
            seg.append((k,[R(x) for x in a])); pos=e
        if len(seg)<2: continue
        start=R(st)
        if seg[-1][1][-1]!=start:
            if math.dist(seg[-1][1][-1],start)<=2.5: start=seg[-1][1][-1]
            else: seg.append(('L',[start]))
        # merge collinear lines
        ch=True
        while ch and len(seg)>2:
            ch=False
            for i in range(len(seg)):
                a=seg[i]; b=seg[(i+1)%len(seg)]
                p0=seg[i-1][1][-1]; p1=a[1][-1]; p2=b[1][-1]
                if a[0]=='L' and (p0==p1): seg.pop(i); ch=True; break
                if a[0]=='L' and b[0]=='L':
                    cr=(p1[0]-p0[0])*(p2[1]-p1[1])-(p1[1]-p0[1])*(p2[0]-p1[0]); L=math.dist(p0,p2) or 1
                    if abs(cr)/L<.8 and (p1[0]-p0[0])*(p2[0]-p1[0])+(p1[1]-p0[1])*(p2[1]-p1[1])>=0: seg.pop(i); ch=True; break
        if len(seg)>=2: out.append((seg[-1][1][-1],seg))
    return out
def draw(cs,pen):
    for st,seg in cs:
        pen.moveTo(st)
        for i,(k,a) in enumerate(seg):
            if k=='L':
                if i==len(seg)-1: continue
                pen.lineTo(a[0])
            else: pen.curveTo(*a)
        pen.closePath()

FLAGGED={'ই':6,'ঈ':6,'উ':6,'ঊ':18,'ট':6}   # x of the small tick at the left of the top stroke
def raised_candra(p,anch,out,ox):
    """Smaller candrabindu for letters that already have something on top.
    fl sits above the flag of i, u and tta. up sits above the arc of the i-signs.
    side stands to the right of a raised i-sign, for tti. Also moves the anchors to match."""
    k=.7; t=k*p.wh*p.mk; gap=40-.2*p.wh; half=21; r=.3 if p.dot=='diamond' else .42
    dot=max(r*p.wv,p.dmin*r/.72)*(1.22 if p.dot=='diamond' else 1); top=Y(p,100)
    span=(Y(p,200)-top)/100
    def cup(bar,dx=0):
        yb=Y(p,bar)+p.wh*p.mk/2+gap+t/2
        s_=lambda v: 100+(v-top)/span
        lo,arm,d=s_(yb),s_(yb+t/2+.62*t+22),s_(yb+t/2+.5*gap+4-.22*max(0,p.wh-66)+dot)
        if p.nib: return build(p,[f'~%{dx-half},{arm:.2f}S {dx},{lo:.2f}E {dx+half},{arm:.2f}N@{k}',f'DOT {dx} {d:.2f} {r}'],0,None,zero=True,origin=0)[0]
        return build(p,[f'~{dx-half},{arm:.2f} {dx-half},{lo:.2f}R {dx+half},{lo:.2f}R {dx+half},{arm:.2f}@{k}',f'DOT {dx} {d:.2f} {r}'],0,None,zero=True,origin=0)[0]
    reach=(p.wv/2+gap+k*p.wv/2)/p.xs+half
    for ch in anch:
        if ch in FLAGGED: anch[ch]['can']=((FLAGGED[ch]+reach)*p.xs+ox,p.H)
    for ch in 'ঐঔ': anch[ch]['can']=((anch[ch]['W']/2+8)*p.xs+ox,p.H)
    for ch in ('.ii','.ii.n','.ii.w'): anch[ch]=dict(anch[ch],can=(ox-24*p.xs,p.H))
    anch['.aulen']=dict(anch['.aulen'],can=(ox-20*p.xs,p.H))
    side=(62*p.xs-2*p.sb-p.wv/2+gap+k*p.wv/2)/p.xs+half-34
    return {'candra.fl':cup(122),'candra.up':cup(138),'candra.side':cup(122,round(side,1))}

UNI={'.aa':0x9be,'.i':0x9bf,'.ii':0x9c0,'.e':0x9c7,'.ai':0x9c8,'.o':0x9cb,'.au':0x9cc,'.aulen':0x9d7,'.anus':0x982,'.visa':0x983,'.danda':0x964,'.ddanda':0x965}
MU={'u':0x9c1,'uu':0x9c2,'ri':0x9c3,'hasanta':0x9cd,'candra':0x981}
def make(p,family,style,path,weight=400):
    SNAP[:]=[0,p.H,p.H-p.wm]
    out,anch,marks=glyphset(p)
    for k,b in (('.o','.aa'),('.au','.aulen')):      # o and au are e with a second part. Shapers split them, but many programs first ask whether the font has them
        out[k]=(union([out['.e'][0],tr(out[b][0],round(out['.e'][1]))]),round(out['.e'][1])+round(out[b][1]))
    names={}; glyphs={}; cmap={0x20:'space',0xa0:'space',0x200c:'zwnj',0x200d:'zwj',0x25cc:'dotcircle'}; adv={}
    for k,(q,a) in out.items():
        if len(k)==1 and k in PUNCT: n='p%04X'%ord(k); cmap[ord(k)]=n
        elif k.startswith('.'): n='sign'+k.replace('.','_'); 
        elif k.endswith('.l'): n=nm(k[:-2])+'.dotleft'
        else: n=nm(k)
        if p.grid: q=pixel.ink(p,pixel.cells(p,q),round(a))
        if p.nib: q=broad.tidy(q)
        names[k]=n; glyphs[n]=clean(q); adv[n]=round(a)
        if k in UNI: cmap[UNI[k]]=n
        elif len(k)==1 and k not in PUNCT: cmap[ord(k)]=n
    dec={'ড়':0x9dc,'ঢ়':0x9dd,'য়':0x9df}
    for k,u in dec.items():
        for kk in names:
            if kk in (k,): cmap[u]=names[kk]
    for k,q in marks.items():
        if p.grid: q=pixel.ink(p,pixel.cells(p,q,-p.grid[0]/2)); q=q.transform(1,0,0,1,-p.grid[0]/2,0)
        if p.nib: q=broad.tidy(q)
        n='m_'+k; glyphs[n]=clean(q); adv[n]=0
        if k in MU: cmap[MU[k]]=n
    cmap[0x9bc]='nukta'; glyphs['nukta']=[]; adv['nukta']=0
    sp=round(engine.g(p,p.xs*36+p.sb))
    for n,w in (('.notdef',500),('space',sp),('zwnj',0),('zwj',0)): glyphs[n]=[]; adv[n]=w
    glyphs['.notdef']=clean(notdef(p))
    c=[ellipse(300+230*math.cos(i*math.pi/6),p.H/2+230*math.sin(i*math.pi/6),26,26) for i in range(12)]
    glyphs['dotcircle']=clean(union(c)); adv['dotcircle']=600
    cmap={u:n for u,n in cmap.items() if n in glyphs}
    order=['.notdef','space']+sorted(n for n in glyphs if n not in('.notdef','space'))
    fb=FontBuilder(1000,isTTF=False); fb.setupGlyphOrder(order); fb.setupCharacterMap(cmap)
    cs={}
    for n in order:
        pen=T2CharStringPen(adv[n],None); draw(glyphs[n],pen); cs[n]=pen.getCharString()
    ps=(family+'-'+style).replace(' ','')
    fb.setupCFF(ps,{'FullName':f'{family} {style}','FamilyName':family,'Weight':style},cs,{})
    fb.setupHorizontalMetrics({n:(adv[n],0) for n in order})
    lsb={}
    from fontTools.pens.boundsPen import BoundsPen
    gs=fb.font.getGlyphSet()
    for n in order:
        bp=BoundsPen(gs); gs[n].draw(bp); lsb[n]=round(bp.bounds[0]) if bp.bounds else 0
    fb.setupHorizontalMetrics({n:(adv[n],lsb[n]) for n in order})
    fb.setupHorizontalHeader(ascent=1080,descent=-420)
    rib=style in('Regular','Bold')
    fb.setupNameTable(dict(familyName=family if rib else f'{family} {style}',styleName=style if rib else 'Regular',typographicFamily=family,typographicSubfamily=style,uniqueFontIdentifier=ps+';'+REVISION,fullName=f'{family} {style}',psName=ps,version='Version '+REVISION,designer='Tanzir Rahman'))
    fb.setupOS2(sTypoAscender=1080,sTypoDescender=-420,usWinAscent=1100,usWinDescent=420,usWeightClass=weight,sxHeight=round(p.H*.7),sCapHeight=round(p.H),fsSelection=0x20 if style=='Bold' else 0x40,ulUnicodeRange1=1<<16)
    if style=='Bold': fb.font['head'].macStyle=1
    fb.setupPost(underlinePosition=-150,underlineThickness=66)
    finish(fb,p,style=='Bold')
    # features
    N=names; ha='m_hasanta'; 
    nuk=''.join(f'    sub {N[a]} nukta by {N[b]};\n' for a,b in (('ড','ড়'),('ঢ','ঢ়'),('য','য়')) if a in N and b in N)
    ligs=''
    for k in N:
        if len(k)>=3 and k[1]==HAS: ligs+=f'    sub {N[k[0]]} {ha} {N[k[2]]} by {N[k]};\n'
    bases=[k for k in N if anch.get(k) and not k.startswith('.i')] 
    letters=[k for k in bases if not k.startswith('.')]
    if p.grid or p.alt.get('usual'):      # class the letters by their usual widths, so that every family shapes alike
        import families
        ref=families.classes()
        for k in letters: anch[k]['W']=ref.get(k,anch[k]['W'])
    wide=[N[k] for k in letters if anch[k]['W']>=78]; nar=[N[k] for k in letters if anch[k]['W']<=63]
    high=[N[k] for k in letters if (k[-1] in 'টঠ')]
    wide=[w for w in wide if w not in high]; nar=[w for w in nar if w not in high]
    J=' '.join
    isign=J(N[k] for k in N if k.startswith('.i') and not k.startswith('.ii')); low=[N[k] for k in letters if N[k] not in high]
    flag=[N[k] for k in letters if k in FLAGGED or (len(k)>1 and k[-1]=='ট')]
    canda=''
    for m in ('',' @BM',' @BM @BM'):
        canda+=f"  sub [{isign}] [{J(high)}]{m} m_candra' lookup csi;\n  sub [{isign}] [{J(low)}]{m} m_candra' lookup cup;\n"
        canda+=f"  sub [{J(flag)}]{m} m_candra' lookup cfl;\n  sub [{J(N[k] for k in letters if k in 'ঐঔ' or k[-1]=='ঠ')}]{m} m_candra' lookup cup;\n"
    canda+=f"  sub [{J(N[k] for k in ('.ii','.ii.n','.ii.w','.aulen'))}] m_candra' lookup cup;\n"
    fea=f'''
languagesystem DFLT dflt; languagesystem beng dflt; languagesystem bng2 dflt;
@BM=[m_u m_uu m_ri m_raph m_hasanta m_bop m_mop]; 
lookup nukt {{ {nuk} }} nukt;
lookup akhn {{ {ligs} }} akhn;
lookup tob {{ sub {ha} {N['ব']} by m_bop; }} tob;
lookup tom {{ sub {ha} {N['ম']} by m_mop; }} tom;
@CJ=[{' '.join(N[k] for k in N if len(k)==3 and k[1]==HAS)}];
lookup tri {{ sub @CJ {ha}' lookup tob {N['ব']}'; sub @CJ {ha}' lookup tom {N['ম']}'; }} tri;
lookup rphf {{ sub {N['র']} {ha} by m_reph; }} rphf;
lookup blwf {{ sub {ha} {N['র']} by m_raph; }} blwf;
lookup pstf {{ sub {ha} {N['য']} by {N['.yaph']}; }} pstf;
lookup ihi {{ sub {N['.i']} by {N['.i.h']}; sub {N['.ii']} by {N['.ii.h']}; }} ihi;
lookup iwi {{ sub {N['.i']} by {N['.i.w']}; sub {N['.ii']} by {N['.ii.w']}; }} iwi;
lookup ina {{ sub {N['.i']} by {N['.i.n']}; sub {N['.ii']} by {N['.ii.n']}; }} ina;
lookup dotl {{ sub {N['ড়']} by {N['ড়.l']}; sub {N['ঢ়']} by {N['ঢ়.l']}; }} dotl;
lookup blws {{ sub [{N['ড়']} {N['ঢ়']}]' lookup dotl [m_u m_uu m_ri]; }} blws;
lookup cfl {{ sub m_candra by m_candra.fl; }} cfl;
lookup cup {{ sub m_candra by m_candra.up; }} cup;
lookup csi {{ sub m_candra by m_candra.side; }} csi;
lookup abvs {{
{canda}}} abvs;
lookup pres {{ lookupflag IgnoreMarks;
  sub {N['.i']}' lookup ihi [{J(high)}];
  sub {N['.i']}' lookup iwi [{J(wide)}];
  sub {N['.i']}' lookup ina [{J(nar)}];
}} pres;
lookup psts {{ lookupflag IgnoreMarks;
  sub [{J(high)}] {N['.ii']}' lookup ihi;
  sub [{J(wide)}] {N['.ii']}' lookup iwi;
  sub [{J(nar)}] {N['.ii']}' lookup ina;
}} psts;
feature nukt {{ lookup nukt; }} nukt;
feature akhn {{ lookup akhn; lookup tri; }} akhn;
feature rphf {{ lookup rphf; }} rphf;
feature blwf {{ lookup blwf; }} blwf;
feature pstf {{ lookup pstf; }} pstf;
feature pres {{ lookup pres; }} pres;
feature abvs {{ lookup abvs; }} abvs;
feature blws {{ lookup blws; }} blws;
feature psts {{ lookup psts; }} psts;
markClass [m_u m_uu m_ri m_raph m_hasanta m_bop m_mop] <anchor 0 0> @BLW;
markClass m_reph <anchor 0 {round(p.H)}> @ABV;
markClass [m_candra m_candra.fl m_candra.up m_candra.side] <anchor 0 {round(p.H)}> @CAN;
'''
    allb=[k for k in N if anch.get(k)]
    fea+='feature blwm {\n'+''.join(f" pos base {N[k]} <anchor {round(anch[k]['blw'][0])} {round(anch[k]['blw'][1])}> mark @BLW;\n" for k in allb)+'} blwm;\n'
    fea+='feature abvm {\n lookup ab1 {\n'+''.join(f" pos base {N[k]} <anchor {round(anch[k]['abv'][0])} {round(p.H)}> mark @ABV;\n" for k in allb)+'} ab1;\n lookup ab2 {\n'+''.join(f" pos base {N[k]} <anchor {round(anch[k]['can'][0])} {round(p.H)}> mark @CAN;\n" for k in allb)+'} ab2;\n} abvm;\n'
    low=lambda v: f'<anchor {round(-p.shear*(Y(p,v)-Y(p,0)))} {round(engine.g(p,Y(p,v)-Y(p,0)))}>'
    fea+=f"feature mkmk {{ pos mark m_raph {low(p.alt.get('lowr',-22))} mark @BLW; pos mark m_bop {low(-44)} mark @BLW; pos mark m_mop {low(-44)} mark @BLW; }} mkmk;\n"
    fea+='table GDEF { GlyphClassDef [%s],,[%s],; } GDEF;\n'%(J(N[k] for k in N),J(['m_'+k for k in marks]+['nukta']))
    addOpenTypeFeaturesFromString(fb.font,fea)
    fb.save(path); return out,anch,marks
