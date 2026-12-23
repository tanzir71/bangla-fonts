"""Builds Dolna, the English font."""
from mkfont import *
from latin import L
import engine
def latinset(p):
    out={}
    for ch,(W,m,st) in L.items():
        if ch=='’': continue
        out[ch]=build(p,st,W,m)
    o,a,_=glyphset(p,only=[])
    for k in PUNCT: out[k]=o[k]
    return out
def make_latin(p,family,style,path,weight=400):
    import mkfont; mkfont.SNAP[:]=[0,p.H,p.H-p.wm]
    out=latinset(p); glyphs={}; adv={}; cmap={0x20:'space',0xa0:'space'}
    for k,(q,a) in out.items():
        n='uni%04X'%ord(k); glyphs[n]=clean(q); adv[n]=round(a); cmap[ord(k)]=n
    glyphs['.notdef']=clean(notdef(p)); adv['.notdef']=500; glyphs['space']=[]; adv['space']=round(p.xs*32+p.sb)
    order=['.notdef','space']+sorted(n for n in glyphs if n not in('.notdef','space'))
    fb=FontBuilder(1000,isTTF=False); fb.setupGlyphOrder(order); fb.setupCharacterMap(cmap); cs={}
    for n in order:
        pen=T2CharStringPen(adv[n],None); draw(glyphs[n],pen); cs[n]=pen.getCharString()
    ps=(family+'-'+style).replace(' ','')
    fb.setupCFF(ps,{'FullName':f'{family} {style}','FamilyName':family,'Weight':style},cs,{})
    fb.setupHorizontalMetrics({n:(adv[n],0) for n in order})
    from fontTools.pens.boundsPen import BoundsPen
    gs=fb.font.getGlyphSet(); hm={}
    for n in order:
        bp=BoundsPen(gs); gs[n].draw(bp); hm[n]=(adv[n],round(bp.bounds[0]) if bp.bounds else 0)
    fb.setupHorizontalMetrics(hm); fb.setupHorizontalHeader(ascent=1080,descent=-420)
    rib=style in('Regular','Bold')
    fb.setupNameTable(dict(familyName=family if rib else f'{family} {style}',styleName=style if rib else 'Regular',**({} if rib else dict(typographicFamily=family,typographicSubfamily=style)),uniqueFontIdentifier=ps+';'+REVISION,fullName=f'{family} {style}',psName=ps,version='Version '+REVISION,designer='Tanzir Rahman'))
    fb.setupOS2(sTypoAscender=1080,sTypoDescender=-420,usWinAscent=1100,usWinDescent=420,usWeightClass=weight,sxHeight=round(p.H),sCapHeight=round(p.H),fsSelection=0x20 if style=='Bold' else 0x40)
    if style=='Bold': fb.font['head'].macStyle=1
    fb.setupPost(underlinePosition=-150,underlineThickness=66); finish(fb,p,style=='Bold'); fb.save(path); return out
