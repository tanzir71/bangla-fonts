"""A broad pen for cursive faces.

A stroke is a smooth line through a few points. The pen is an ellipse held at an angle,
so strokes swell and thin as they turn and their ends are cut the way a nib cuts them.

Notation, separated by spaces:
  x,y        a point on the 0 to 100 grid. y may be b (stands on the baseline) or t (cut flat at the top)
  N S E W    direction of travel at that point, for example 0,44S
  :deg       the same as an angle, 0 is right and 90 is up
  :in/out    a sharp turn: arrives at one angle, leaves at another
  *k         pen pressure at that point, 1 is full. It changes evenly to the next point
  z          closes the stroke"""
import math, re
import pathops

TOK=re.compile(r'(-?[\d.]+),(-?[\d.]+|b|t)(?:([NSEW])|:(-?[\d.]+)(?:/(-?[\d.]+))?)?(?:\*([\d.]+))?$')
DIR=dict(N=90,S=270,E=0,W=180)

def nodes(p,s,ox,Y):
    out=[]
    for t in s.split():
        m=TOK.match(t); assert m,(s,t)
        x=float(m[1])*p.xs+ox
        y=foot(p) if m[2]=='b' else p.H+30 if m[2]=='t' else Y(p,float(m[2]))
        a=b=None
        if m[3]: a=b=DIR[m[3]]
        elif m[4]: a=float(m[4]); b=float(m[5]) if m[5] else a
        out.append((complex(x,y),None if a is None else math.radians(a),None if b is None else math.radians(b),float(m[6] or 1)))
    return out

def foot(p):
    """height of a stem's end, so that the low corner of the slanted cut touches the baseline"""
    a,b,c,d=nib(p); return p.wv/2*(a*b+c*d)/(a*a+c*c)

def _f(t,f):
    return (2+math.sqrt(2)*(math.sin(t)-math.sin(f)/16)*(math.sin(f)-math.sin(t)/16)*(math.cos(t)-math.cos(f)))/(3*(1+.5*(math.sqrt(5)-1)*math.cos(t)+.5*(3-math.sqrt(5))*math.cos(f)))
def _wrap(a): return (a+math.pi)%(2*math.pi)-math.pi

def _solve(A,B):
    """small linear system"""
    n=len(B); M=[r+[b] for r,b in zip(A,B)]
    for i in range(n):
        p=max(range(i,n),key=lambda r:abs(M[r][i])); M[i],M[p]=M[p],M[i]
        for r in range(i+1,n):
            f=M[r][i]/M[i][i]
            if f: M[r]=[x-f*y for x,y in zip(M[r],M[i])]
    x=[0.0]*n
    for i in range(n-1,-1,-1): x[i]=(M[i][n]-sum(M[i][k]*x[k] for k in range(i+1,n)))/M[i][i]
    return x

def spline(ns,closed=False,sq=1.0):
    """Hobby's curve through the nodes. Returns cubic segments."""
    import cmath
    ns=list(ns)
    if closed: ns.append(ns[0])
    n=len(ns); zs=[a[0] for a in ns]
    d=[abs(zs[i+1]-zs[i]) for i in range(n-1)]; ang=[cmath.phase(zs[i+1]-zs[i]) for i in range(n-1)]
    out=[None]*n; inn=[None]*n
    for i,(z,a,b,_) in enumerate(ns): inn[i]=a; out[i]=b
    i=0
    while i<n-1:
        j=i+1
        while j<n-1 and inn[j] is None: j+=1
        m=j-i
        # unknown turning angles between two nodes with known direction (or free ends)
        A=[[0.0]*(m+1) for _ in range(m+1)]; B=[0.0]*(m+1)
        psi=[0]*(m+1)
        for k in range(1,m): psi[k]=_wrap(ang[i+k]-ang[i+k-1])
        if out[i] is not None: A[0][0]=1; B[0]=_wrap(out[i]-ang[i])
        else:
            A[0][0]=1; A[0][1]=1; B[0]=-psi[1] if m>1 else 0
        for k in range(1,m):
            a_=1/d[i+k-1]; b_=1/d[i+k]
            A[k][k-1]=a_; A[k][k]=2*a_+2*b_; A[k][k+1]=b_
            B[k]=-2*psi[k]*a_-(psi[k+1] if k+1<m else 0)*b_
        if inn[j] is not None: A[m][m]=1; B[m]=_wrap(inn[j]-ang[j-1])
        else: A[m][m]=1; A[m][m-1]=1
        th=[0.0,0.0] if m==1 and out[i] is None and inn[j] is None else _solve(A,B)
        for k in range(m):
            q=i+k
            if out[q] is None: out[q]=ang[q]+th[k]
        for k in range(1,m): inn[i+k]=out[i+k]
        if inn[j] is None: inn[j]=ang[j-1]+th[m]
        i=j
    segs=[]
    for i in range(n-1):
        c=zs[i+1]-zs[i]; t=_wrap(out[i]-ang[i]); f=_wrap(ang[i]-inn[i+1])
        l=abs(c)*(sq if abs(t)+abs(f)>.3 else 1)
        segs.append((zs[i],zs[i]+cmath.rect(l*_f(t,f),out[i]),zs[i+1]-cmath.rect(l*_f(f,t),inn[i+1]),zs[i+1]))
    return segs

def nib(p,k=1.0):
    """matrix of the pen: columns are its long and short half axes"""
    r,deg=p.nib; f=math.radians(deg)
    a=p.wv/2*k/math.sqrt(math.cos(f)**2+(r*math.sin(f))**2); b=a*r
    return (a*math.cos(f),a*math.sin(f),-b*math.sin(f),b*math.cos(f))

def _flare(p,ns,segs,free):
    """change of width near the two ends of an open stroke, as a function of distance"""
    amt,ln=p.flare; ln=ln*p.wv; n=[]; s=0
    for g in segs: n.append(s); s+=abs(g[1]-g[0])+abs(g[2]-g[1])+abs(g[3]-g[2])
    ln=min(ln,s*.45)
    f=lambda d: amt*max(0,1-d/ln)**2.2 if ln else 0
    lj=min(1.3*p.wv,s*.45); j=lambda d: -.2*max(0,1-d/lj)**1.5 if lj else 0      # thinner where it joins another stroke
    e=lambda d,fr: f(d) if fr else j(d)
    return lambda x: 1+e(x,free[0])+e(s-x,free[1])

def _pressed(p,ns,segs,k,fl=None):
    """stroke with changing pressure: walk along the line and set the pen down on both sides"""
    a,b,c,d=nib(p,k); L=[];R=[]; s=0; last=None
    for i,g in enumerate(segs):
        k0,k1=ns[i][3],ns[i+1][3]; ln=abs(g[3]-g[0]); m=max(8,int(ln/5))
        for j in range(m+1 if i==len(segs)-1 else m):
            t=j/m; e=t*t*(3-2*t); w=k0+(k1-k0)*e
            z=(1-t)**3*g[0]+3*(1-t)**2*t*g[1]+3*(1-t)*t*t*g[2]+t**3*g[3]
            v=3*((1-t)**2*(g[1]-g[0])+2*(1-t)*t*(g[2]-g[1])+t*t*(g[3]-g[2]))
            if abs(v)<1e-6: v=g[3]-g[0]
            if last is not None: s+=abs(z-last)
            last=z
            if fl: w*=fl(s)
            n=v*1j/abs(v); u1=a*n.real+b*n.imag; u2=c*n.real+d*n.imag; q=math.hypot(u1,u2)
            o=complex(a*u1+c*u2,b*u1+d*u2)/q*w
            L.append(z+o); R.append(z-o)
    q=pathops.Path(); pen=q.getPen(); pts=L+R[::-1]
    pen.moveTo((pts[0].real,pts[0].imag))
    for z in pts[1:]: pen.lineTo((z.real,z.imag))
    pen.closePath(); q.fillType=pathops.FillType.WINDING; q.simplify(fix_winding=True)
    return q

def stroke(p,s,ox,Y,closed=False,k=1.0,free=None):
    ns=nodes(p,s,ox,Y); segs=spline(ns,closed,p.sq)
    if p.flare and not closed: return _pressed(p,ns,segs,k,_flare(p,ns,segs,free or (True,True)))
    if any(n[3]!=1 for n in ns): return _pressed(p,ns,segs,k)
    q=pathops.Path(); pen=q.getPen(); pt=lambda z:(z.real,z.imag)
    pen.moveTo(pt(segs[0][0]))
    for g in segs:
        if abs(g[1]-g[0])+abs(g[3]-g[2])<1e-6: pen.lineTo(pt(g[3]))
        else: pen.curveTo(pt(g[1]),pt(g[2]),pt(g[3]))
    pen.closePath() if closed else pen.endPath()
    return _ink(p,q,k,pathops.LineJoin.ROUND_JOIN)

def _ink(p,q,k,join):
    """run the pen along a line"""
    a,b,c,d=nib(p,k); det=a*d-b*c; u=math.sqrt(det); Q=8.0
    inv=(d/det*u*Q,-b/det*u*Q,-c/det*u*Q,a/det*u*Q)
    q=q.transform(*inv,0,0)
    q.stroke(2*u*Q,pathops.LineCap.BUTT_CAP,join,4)
    q.convertConicsToQuads(.25)
    q=q.transform(a/u/Q,b/u/Q,c/u/Q,d/u/Q,0,0)
    q.fillType=pathops.FillType.WINDING
    q.simplify(fix_winding=True)
    return q

# ---- turn the many small curves the stroker makes into a few clean ones
def _flat(path):
    """contours as dense points"""
    out=[]
    for v,pp in path.segments:
        if v=='moveTo': cur=[complex(*pp[0])]
        elif v=='lineTo':
            z=complex(*pp[0]); a=cur[-1]; m=max(1,int(abs(z-a)/6)); cur+=[a+(z-a)*i/m for i in range(1,m+1)]
        elif v=='curveTo':
            a=cur[-1]; b,c,d=(complex(*q) for q in pp); m=max(4,int((abs(b-a)+abs(c-b)+abs(d-c))/5))
            cur+=[(1-t)**3*a+3*(1-t)**2*t*b+3*(1-t)*t*t*c+t**3*d for t in (i/m for i in range(1,m+1))]
        elif v=='qCurveTo':
            q=[complex(*x) for x in pp]
            on=[(q[i]+q[i+1])/2 for i in range(len(q)-2)]+[q[-1]]
            for c,e in zip(q[:-1],on):
                a=cur[-1]; m=max(3,int((abs(c-a)+abs(e-c))/5))
                cur+=[(1-t)**2*a+2*(1-t)*t*c+t*t*e for t in (i/m for i in range(1,m+1))]
        elif v in ('closePath','endPath'):
            c=[cur[0]]
            for z in cur[1:]:
                if abs(z-c[-1])>.05: c.append(z)
            if len(c)>1 and abs(c[0]-c[-1])<.05: c.pop()
            if len(c)>2: out.append(c)
    return out

def _fit(pts,t0,t1,tol,depth=0):
    """least squares cubic through pts with end directions t0, t1"""
    q=pts if len(pts)<=40 else [pts[round(i*(len(pts)-1)/39)] for i in range(40)]
    L=[0.0]
    for x,y in zip(q,q[1:]): L.append(L[-1]+abs(y-x))
    l=L[-1]
    if l<1e-6: return []
    u=[v/l for v in L]; best=None; a,d=q[0],q[-1]; dot=lambda v,w: v.real*w.real+v.imag*w.imag; c0=dot(t0,t1)
    for it in range(8):
        c11=c12=c22=x1=x2=0.0
        for t,z in zip(u,q):
            m=1-t; b1=3*t*m*m; b2=3*t*t*m; r=z-(m*m*m+b1)*a-(b2+t*t*t)*d
            c11+=b1*b1; c12+=b1*b2; c22+=b2*b2; x1+=b1*(t0.real*r.real+t0.imag*r.imag); x2+=b2*(t1.real*r.real+t1.imag*r.imag)
        c12*=c0; det=c11*c22-c12*c12
        if abs(det)<1e-9: s1=s2=l/3
        else: s1=(x1*c22-x2*c12)/det; s2=(c11*x2-c12*x1)/det
        if s1<l*.02 or s2<l*.02: s1=s2=l/3
        b=a+t0*s1; c=d+t1*s2; e=0; n=[]; top=0
        for t,z in zip(u,q):
            m=1-t; v=m*m*m*a+3*m*m*t*b+3*m*t*t*c+t*t*t*d-z; e=max(e,abs(v))
            v1=3*(m*m*(b-a)+2*m*t*(c-b)+t*t*(d-c)); v2=6*(m*(c-2*b+a)+t*(d-2*c+b))
            k=v1.real*v1.real+v1.imag*v1.imag+v.real*v2.real+v.imag*v2.imag
            w=t-(v.real*v1.real+v.imag*v1.imag)/k if abs(k)>1e-9 else t
            top=max(top,min(1,max(0,w))); n.append(top)
        if best is None or e<best[0]: best=(e,(a,b,c,d))
        if e<tol*.5: break
        n[0]=0.0; n[-1]=1.0; u=n
    if best[0]<=tol or len(pts)<6 or depth>7: return [best[1]]
    n=len(pts); m=n//2; t=pts[min(m+2,n-1)]-pts[max(m-2,0)]; t/=abs(t)
    return _fit(pts[:m+1],t0,-t,tol,depth+1)+_fit(pts[m:],t,t1,tol,depth+1)

def tidy(path,tol=.7,corner=16):
    """refit: corners stay corners, straight parts stay straight, curves get few points"""
    out=pathops.Path(); pen=out.getPen(); pt=lambda z:(z.real,z.imag)
    for c in _flat(path):
        n=len(c); per=sum(abs(c[i]-c[i-1]) for i in range(n))
        if per<8: continue
        def ahead(i,d,L):
            z=c[i]; s=0; j=i
            while s<L:
                k=(j+d)%n; s+=abs(c[k]-c[j]); j=k
                if j==i: break
            return c[j]
        brk=set()
        turn=[]
        for i in range(n):
            a=c[i]-ahead(i,-1,3.0); b=ahead(i,1,3.0)-c[i]
            turn.append(abs(math.degrees(math.atan2((a.conjugate()*b).imag,(a.conjugate()*b).real))) if abs(a)*abs(b)>0 else 0)
        for i in range(n):
            if turn[i]>corner and turn[i]==max(turn[(i+k)%n] for k in (-2,-1,0,1,2)): brk.add(i)
        corners=set(brk)
        # extremes, so horizontal and vertical curve tops get a point
        for i in range(n):
            a=c[i]-ahead(i,-1,2.0); b=ahead(i,1,2.0)-c[i]
            for f in (lambda z:z.real,lambda z:z.imag):
                if f(a)*f(b)<0 or (abs(f(a))<1e-9)!=(abs(f(b))<1e-9):
                    if all(min((i-k)%n,(k-i)%n)>0 and abs(c[i]-c[k])>9 for k in brk): brk.add(i)
        if len(brk)<2: brk|={0,n//2}
        B=sorted(brk); segs=[]
        for x,i in enumerate(B):
            j=B[(x+1)%len(B)]; run=[c[(i+k)%n] for k in range(((j-i)%n or n)+1)]
            ch=run[-1]-run[0]
            dev=max(abs(((z-run[0])*ch.conjugate()).imag)/abs(ch) for z in run) if abs(ch)>1e-6 else 9
            if dev<.35: segs.append((run[0],None,None,run[-1])); continue
            def tan(i,d):
                if i in corners: v=ahead(i,d,4.0)-c[i]
                else:
                    v=(ahead(i,1,4.0)-ahead(i,-1,4.0))*d
                    if abs(v.real)<.12*abs(v): v=complex(0,v.imag)
                    elif abs(v.imag)<.12*abs(v): v=complex(v.real,0)
                return v/abs(v)
            segs+=_fit(run,tan(i,1),tan(j,-1),tol)
        pen.moveTo(pt(segs[0][0]))
        for s in segs:
            if s[1] is None: pen.lineTo(pt(s[3]))
            else: pen.curveTo(pt(s[1]),pt(s[2]),pt(s[3]))
        pen.closePath()
    return out

def skeleton(p,pts,closed=False,k=1.0):
    """the squared notation of engine.py, drawn with the pen: straight runs with rounded turns"""
    pts=[(complex(x,y),f) for x,y,f in pts]
    if not closed:      # ends on the baseline or the headline run on and are cut flat by the letter height
        for i,j in ((0,1),(-1,-2)):
            z,f=pts[i]
            if abs(z.imag)<.01 or abs(z.imag-p.H)<.01:
                v=z-pts[j][0]; pts[i]=(z+v/abs(v)*p.wh,f)
    n=len(pts); L=[abs(pts[(i+1)%n][0]-pts[i][0]) for i in range(n if closed else n-1)]
    def kind(i):
        if not closed and i in (0,n-1): return 'E'
        f=pts[i][1]; return 'R' if 'R' in f else '0' if '0' in f or 'k' in f else 'c'
    tin=[0]*n; tout=[0]*n
    for s,l in enumerate(L):
        i,j=s,(s+1)%n; a,b=kind(i),kind(j); lo=lambda q: min(p.rc,l*.34) if q=='c' else 0
        if a==b=='R': x=y=l/2
        elif a=='R': y=lo(b); x=(l-y)*(.9 if b=='E' else .96)
        elif b=='R': x=lo(a); y=(l-x)*(.9 if a=='E' else .96)
        else: x,y=lo(a),lo(b)
        tout[i]=min(x,p.Rmax) if a=='R' else x; tin[j]=min(y,p.Rmax) if b=='R' else y
    for i in range(n):
        m=min(tin[i],tout[i]); q=p.asym if kind(i)=='R' else 1; tin[i]=min(tin[i],m*q); tout[i]=min(tout[i],m*q)
    q=pathops.Path(); pen=q.getPen(); pt=lambda z:(z.real,z.imag); start=None
    for i in range(n):
        z=pts[i][0]
        if kind(i)=='E': (pen.moveTo if i==0 else pen.lineTo)(pt(z)); continue
        a,b=pts[i-1][0],pts[(i+1)%n][0]; u=(z-a)/abs(z-a); v=(b-z)/abs(b-z); A=z-u*tin[i]; B=z+v*tout[i]
        (pen.lineTo if (i or not closed) else pen.moveTo)(pt(A))
        if tin[i]+tout[i]>1:
            f=abs(math.atan2((u.conjugate()*v).imag,(u.conjugate()*v).real)); h=4/3*math.tan(f/4)/max(math.tan(f/2),1e-6); h+=(1-h)*(p.q if kind(i)=='R' else 0)
            pen.curveTo(pt(A+u*tin[i]*h),pt(B-v*tout[i]*h),pt(B))
    pen.closePath() if closed else pen.endPath()
    return _ink(p,q,k,pathops.LineJoin.MITER_JOIN)
