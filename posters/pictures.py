"""Drawing in one ink: solid black shapes with white cut into them, the way a stencil or a linocut works.
A Pic has its own origin, size and turn, so a picture is drawn once in simple numbers and then placed on the sheet."""
from sheet import *

class Pic:
    def __init__(p, s, x=0, y=0, z=1, turn=0, flip=False, negative=False):
        p.ink, p.paper = (WHITE, BLACK) if negative else (BLACK, WHITE)
        c, q = math.cos(math.radians(turn)), math.sin(math.radians(turn)); f = -1 if flip else 1; p.s, p.z, p.m = s, z, (z * c * f, z * q * f, -z * q, z * c, x, y)
    def at(p, x, y): a, b, c, d, e, f = p.m; return a * x + c * y + e, b * x + d * y + f
    def d(p, d):
        o = SVGPathPen(None, ntos=lambda v: f'{v:.1f}'.rstrip('0').rstrip('.')); parse_path(d, TransformPen(o, p.m)); return o.getCommands()
    def b(p, d, name='Black', edge=0):
        """a black shape. edge: a white rim that lifts it off the black behind it"""
        if edge: p.s.path(p.d(d), p.paper, p.paper, edge * 2 * p.z, 'Rim', join='round')
        p.s.path(p.d(d), p.ink, name=name)
    def w(p, d, name='White'): p.s.path(p.d(d), p.paper, name=name)
    def _line(p, d, w, ink, name, cap, join, dash): p.s.path(p.d(d), None, ink, w * p.z, name, ' '.join(num(v * p.z) for v in dash) if dash else None, cap, join)
    def bl(p, d, w, name='Black line', cap='round', edge=0, join='round', dash=None):
        if edge: p._line(d, w + edge * 2, p.paper, 'Rim', cap, join, None)
        p._line(d, w, p.ink, name, cap, join, dash)
    def wl(p, d, w, name='White line', cap='round', join='round', dash=None): p._line(d, w, p.paper, name, cap, join, dash)

def ring(x, y, rx, ry=None): ry = ry or rx; return f'M{x-rx} {y}A{rx} {ry} 0 1 1 {x+rx} {y}A{rx} {ry} 0 1 1 {x-rx} {y}Z'
def slab(x, y, w, h, r=0):
    if not r: return f'M{x} {y}H{x+w}V{y+h}H{x}Z'
    return f'M{x+r} {y}H{x+w-r}A{r} {r} 0 0 1 {x+w} {y+r}V{y+h-r}A{r} {r} 0 0 1 {x+w-r} {y+h}H{x+r}A{r} {r} 0 0 1 {x} {y+h-r}V{y+r}A{r} {r} 0 0 1 {x+r} {y}Z'
def star(x, y, r, n=4, k=.32): return 'M' + 'L'.join(f'{x+(r if i%2==0 else r*k)*math.sin(math.pi*i/n):.1f} {y-(r if i%2==0 else r*k)*math.cos(math.pi*i/n):.1f}' for i in range(2 * n)) + 'Z'
def burst(x, y, r0, r1, n, w, start=0, end=360):
    """short rays around a point, thicker at the outside"""
    o = ''
    for i in range(n):
        a = math.radians(start + (end - start) * i / (n if end - start == 360 else n - 1)); c, q = math.cos(a), math.sin(a); o += f'M{x+c*r0-q*w*.3:.1f} {y+q*r0+c*w*.3:.1f}L{x+c*r1-q*w:.1f} {y+q*r1+c*w:.1f}L{x+c*r1+q*w:.1f} {y+q*r1-c*w:.1f}L{x+c*r0+q*w*.3:.1f} {y+q*r0-c*w*.3:.1f}Z'
    return o
def area(d): p = pathops.Path(); parse_path(d, p.getPen()); p.simplify(); return p
def both(a, b): return K.dof(pathops.op(area(a), area(b), pathops.PathOp.INTERSECTION))
def less(a, b): return K.dof(pathops.op(area(a), area(b), pathops.PathOp.DIFFERENCE))

# ---- a building at night
def window(p, what):
    """what one sees in a window of 100 by 110"""
    if what == 'cat': p.b('M28 110C26 82 34 64 42 57L38 34L51 43H61L74 34L70 58C82 70 86 90 84 110Z'); p.bl('M80 104C104 106 100 80 92 74', 8); p.w(ring(49, 56, 3.4)); p.w(ring(63, 56, 3.4))
    if what == 'fan': p.bl('M50 0V34', 7); p.b(slab(4, 32, 92, 9, 4)); p.b(ring(50, 38, 13)); p.b('M22 110V84H78V110Z')
    if what == 'curtain': p.b('M0 0H46C44 44 28 70 6 76V110H0Z'); p.b('M100 0H54C56 44 72 70 94 76V110H100Z')
    if what == 'plant': p.b('M33 110L28 82H72L67 110Z'); p.b('M50 82C52 60 40 42 16 38C18 62 32 78 50 82Z'); p.b('M50 82C48 60 60 42 84 38C82 62 68 78 50 82Z'); p.b('M50 80C36 56 38 32 50 12C62 32 64 56 50 80Z')
    if what == 'shirt': p.bl('M50 24V16C50 6 62 6 61 14', 5); p.b('M50 24L22 36L6 62L22 72L30 62V104H70V62L78 72L94 62L78 36Z')
    if what == 'bulb': p.bl('M50 0V36', 5); p.b(slab(40, 30, 20, 16, 3)); p.b(ring(50, 64, 23)); p.wl('M40 64C40 56 46 52 50 52', 4)
    if what == 'reader': p.b(ring(50, 38, 17)); p.b('M14 110C14 74 32 60 50 60S86 74 86 110Z'); p.w('M24 82L50 90L76 82V106L50 114L24 106Z'); p.bl('M50 90V110', 4, cap='butt')
    if what == 'grill':
        for x in (20, 40, 60, 80): p.bl(f'M{x} 0V110', 7, cap='butt')
        p.bl('M0 36H100', 7, cap='butt'); p.bl('M0 74H100', 7, cap='butt')
    if what == 'cage': p.bl('M50 0V18', 5); p.bl('M24 88V46C24 10 76 10 76 46V88Z', 6); p.bl('M41 24V88M59 24V88', 4); p.b('M36 74C36 60 48 54 58 56L68 60L60 66C60 76 48 82 36 74Z', edge=3)
    if what == 'child': p.b(ring(50, 60, 19)); p.b('M22 110C22 90 34 82 50 82S78 90 78 110Z'); p.b(ring(16, 72, 9)); p.b(ring(84, 72, 9))
    if what == 'clock': p.b(ring(50, 44, 30)); p.wl('M50 44V26M50 44L62 50', 6); p.b('M10 110V92H90V110Z')
    if what == 'fern': p.bl('M50 0L28 34M50 0L72 34', 4); p.b('M24 32H76L68 58H32Z'); p.bl('M30 56C16 70 18 84 22 98M42 58C38 76 40 88 36 104M58 58C62 76 58 90 64 102M70 56C84 70 80 86 80 94', 7)
    if what == 'pair': p.b(ring(34, 46, 15)); p.b(ring(66, 54, 14)); p.b('M8 110C8 76 20 66 34 66C44 66 50 72 52 78C56 74 60 72 66 72C80 72 92 82 92 110Z')
def building(s, x, y, w, h, empty):
    """five windows across and three down. One is empty and has the board in it"""
    q = Pic(s, x, y); q.b(slab(0, 0, w, h), 'Building'); ww, wh = 104, 112; gx, gy = (w - 5 * ww) / 6, (h - 3 * wh) / 4
    for i, what in enumerate(('cat', 'fan', 'curtain', 'plant', 'shirt', 'bulb', 'reader', empty, 'grill', 'cage', 'child', 'clock', 'fern', 'pair', 'grill')):
        a, b = x + gx + i % 5 * (ww + gx), y + gy + i // 5 * (wh + gy); s.path(f'M{num(a)} {num(b)}h{ww}v{wh}h-{ww}Z', WHITE, name='Window')
        if what == empty: s.text('Dolna-Bold', empty, a + ww / 2, b + wh / 2 + 9, 25, .5, name='The empty flat')
        else: window(Pic(s, a + 2, b + 1, 1), what)
    r = Pic(s, x + w - 150, y); r.b('M0 -14V-66C0 -84 84 -84 84 -66V-14Z', 'Water tank'); r.bl('M10 0V-20M74 0V-20', 8); r.wl('M2 -50H82M2 -32H82', 4, cap='butt')
    k = Pic(s, x + 150, y); k.b(ring(0, -66, 11), 'Child with a kite'); k.bl('M-2 -48L-4 -26L-14 -2M-4 -26L10 -2M-2 -48L20 -62', 9); k.bl('M20 -62C80 -90 150 -70 214 -92', 2.4, 'String'); k.b('M214 -92L232 -118L262 -108L240 -80Z', 'Kite'); k.bl('M214 -92C204 -84 208 -76 198 -70', 3)
    t = Pic(s, x + 30, y); t.bl('M0 0V-70M-18 -66H42M-10 -52H32', 5, 'Aerial')

# ---- people, drawn with a few thick strokes
def pupil(p):
    """on the way up. The feet are on 0 and on -92"""
    p.b(slab(-26, -194, 62, 104, 18), 'School bag'); p.wl('M-14 -140H24', 6); p.bl('M44 -104L30 -56L-4 -12H18', 25, 'Leg'); p.bl('M48 -106L100 -148L112 -106H134', 25, 'Leg', edge=6)
    p.bl('M54 -166L46 -108', 58, 'Body', edge=7); p.bl('M56 -170L90 -140L122 -168', 19, 'Arm', edge=6); p.b(ring(66, -232, 33), 'Head'); p.b('M32 -238C32 -286 104 -286 102 -240L124 -236H66Z', 'Cap', edge=0)
def bust(p):
    """a person we do not know, 400 by 470"""
    p.b('M0 470C0 360 70 330 140 312V262H260V312C330 330 400 360 400 470Z', 'Shoulders'); p.b('M106 150C100 40 300 40 294 150C294 230 254 290 200 290S106 230 106 150Z', 'Head', edge=9); p.w('M200 312L160 306L200 372L240 306Z')

# ---- things
def lantern(p):
    p.wl('M0 -120V0', 3); p.w('M-14 0H14L30 26H-30Z'); p.w('M-30 32H30L40 100H-40Z'); p.w('M-32 106H32L14 128H-14Z'); p.b('M-18 40H18L24 92H-24Z'); p.w('M0 48C12 64 10 80 0 84C-10 80 -12 64 0 48Z')
def mosque(p):
    """a dome between two minarets, on a base at 0"""
    p.b('M-118 0V-96H-104C-128 -170 -34 -190 0 -244C34 -190 128 -170 104 -96H118V0Z', 'Dome'); p.bl('M0 -240V-276', 5); p.b('M10 -300A16 16 0 1 1 -6 -312A20 20 0 1 0 10 -300Z')
    for x in (-168, 168): p.b(f'M{x-19} 0V-210H{x-27}V-226H{x-19}V-262L{x} -312L{x+19} -262V-226H{x+27}V-210H{x+19}V0Z', 'Minaret')
    p.w('M-34 0V-58C-34 -80 -10 -88 0 -104C10 -88 34 -80 34 -58V0Z', 'Door')
def ektara(p):
    """white on black. The gourd is at 0"""
    p.w('M-134 -40C-128 -240 -46 -420 -20 -650H20C46 -420 128 -240 134 -40H98C92 -230 24 -390 0 -540C-24 -390 -92 -230 -98 -40Z', 'Neck'); p.wl('M0 -640V-60', 4.5, 'String'); p.w(slab(-74, -626, 148, 24, 12), 'Peg'); p.w(ring(74, -614, 21), 'Peg')
    p.w('M-150 -66H150C176 70 96 168 0 168S-176 70 -150 -66Z', 'Gourd'); p.bl('M-153 -30H153', 9, cap='butt'); p.b(burst(0, 58, 24, 76, 12, 9), 'Sun'); p.b(ring(0, 58, 13))
def scissors():
    """points up, the screw at 0. Returns the two halves as paths"""
    blade = 'M-17 26L-9 -318C-6 -334 4 -334 6 -320L22 26Z'; half = lambda turn: (Pic(None, turn=turn).d(blade), Pic(None, turn=turn).d('M20 10L-22 10L-74 136L-40 156Z'), Pic(None, turn=turn).d(ring(-86, 206, 62, 78) + 'M-122 206A36 50 0 1 0 -50 206A36 50 0 1 0 -122 206Z'))
    return half
def live_wire(p):
    """a cable coiled like a snake, with the plug for a head. The floor at 0"""
    skin = lambda d: p.wl(d, 17, 'Braid', cap='butt', dash=(16, 20))
    p.bl('M-270 -40C-370 -34 -392 0 -442 -44', 62, 'Tail'); p.bl('M-446 -40L-484 -72M-450 -30L-500 -38M-440 -50L-462 -98', 9, 'Bare copper')
    for i, (rx, y) in enumerate(((300, -62), (252, -146), (200, -224))): d = ring(0, y, rx, 46 - i * 4); p.bl(d, 70, 'Coil', edge=9); skin(d)
    d = 'M-196 -238C-150 -340 150 -330 164 -424C176 -520 -130 -500 -120 -610C-112 -684 -40 -700 30 -694'; p.bl(d, 70, 'Neck', edge=9); skin(d)
    q = Pic(p.s, *p.at(30, -694), p.z * 1.22, 7); q.b(slab(-14, -40, 26, 80, 8), 'Collar', edge=7); q.b(slab(20, -40, 18, 80, 6), 'Collar'); q.b('M46 -44H92C110 -44 112 -78 138 -78H214V78H138C112 78 110 44 92 44H46Z', 'Plug', edge=7); q.b(slab(222, -86, 22, 172, 8), 'Plug')
    for y in (-52, 28): q.b(slab(252, y, 108, 25, 12), 'Pin')
    q.wl('M150 -40H196M150 40H196', 7, 'Grip')
def spark(p): p.b('M0 0L46 -84H14L44 -160L-34 -58H2L-22 0Z', 'Spark')

# ---- pictures for the second set
def wheel(p, x, y, r): p.b(ring(x, y, r), 'Wheel'); p.w(ring(x, y, r * .52)); p.b(ring(x, y, r * .3)); p.w(ring(x, y, r * .1))
def moving(p):
    """a house that has become a lorry. 700 wide, the road at 0"""
    p.b('M0 -96V-372H-34L206 -540L446 -372H412V-96Z', 'House'); p.w(slab(60, -330, 116, 116), 'Window'); p.w(slab(236, -330, 116, 116), 'Window'); p.w('M160 -96V-176H252V-96Z', 'Door'); window(Pic(p.s, *p.at(60, -326), p.z * 1.16), 'cat'); window(Pic(p.s, *p.at(236, -326), p.z * 1.16), 'plant'); p.b(ring(236, -136, 5))
    p.b(slab(-30, -100, 726, 44, 8), 'Chassis'); p.b('M446 -96V-300H566C606 -300 636 -214 652 -190L696 -172V-72H446Z', 'Cab'); p.w('M474 -270H560C584 -270 602 -222 612 -196H474Z', 'Window'); p.wl('M474 -160H514', 9); p.w(ring(672, -128, 13), 'Lamp')
    for x in (96, 560): p.w(ring(x, -58, 74), 'Rim'); wheel(p, x, -58, 60)
def cycle(p):
    """the tall black roadster. Back wheel at 0, front wheel at 430"""
    for x in (0, 430):
        p.bl(ring(x, 0, 160), 22, 'Tyre')
        for i in range(12): a = math.pi * i / 12; p.bl(f'M{x-150*math.cos(a):.1f} {-150*math.sin(a):.1f}L{x+150*math.cos(a):.1f} {150*math.sin(a):.1f}', 2.6, 'Spoke', cap='butt')
        p.b(ring(x, 0, 20), 'Hub')
    p.bl('M0 0L176 18L112 -226M0 0L118 -200M176 18L356 -176M120 -196H352M116 -170L348 -150M340 -250L362 -150L430 0', 19, 'Frame'); p.b(ring(176, 18, 46), 'Chain wheel'); p.w(ring(176, 18, 27)); p.b(ring(176, 18, 12)); p.bl('M176 18L212 92M194 92H232', 15, 'Pedal'); p.bl('M4 -26L176 -26M4 24L176 62', 5, 'Chain')
    p.b('M44 -268C60 -288 130 -276 178 -262C190 -258 188 -240 172 -238C130 -234 96 -220 74 -232C52 -240 36 -252 44 -268Z', 'Saddle'); p.bl('M340 -250L330 -286C360 -300 300 -300 262 -262', 17, 'Handlebar'); p.bl('M-96 -186H96M-92 -186L-6 -10', 13, 'Carrier'); p.b(ring(396, -204, 28, 24), 'Lamp'); p.w(ring(406, -204, 12, 14))
def ball(p, r):
    """a cricket ball: one seam, sewn on both sides"""
    p.b(ring(0, 0, r), 'Ball', edge=12); bow = lambda x: f'M{x} {-(r*r-x*x)**.5:.0f}C{x+r*.2:.0f} {-r*.4:.0f} {x+r*.2:.0f} {r*.4:.0f} {x} {(r*r-x*x)**.5:.0f}'
    p.wl(bow(-r * .02), 9, 'Seam', cap='butt')
    for x in (-r * .17, r * .13): p.wl(bow(x), 26, 'Stitches', cap='butt', dash=(8, 13))
    p.wl(f'M{-r*.74:.0f} {-r*.3:.0f}C{-r*.68:.0f} {-r*.5:.0f} {-r*.56:.0f} {-r*.64:.0f} {-r*.42:.0f} {-r*.74:.0f}', 15, 'Shine')
def stumps(p):
    """560 high, the ground at 0"""
    for x, t in ((0, 0), (92, 17), (184, 2)):
        q = Pic(p.s, *p.at(x + (14 if t > 10 else 0), 0), p.z, t); q.b(slab(-18, -470, 36, 470, 10), 'Stump'); q.wl('M-18 -430H18M-18 -80H18', 7, cap='butt')
    for x, y, t in ((36, -540, -38), (250, -560, 24)): q = Pic(p.s, *p.at(x, y), p.z, t); q.b('M-46 -9H-30V-15H30V-9H46V9H30V15H-30V9H-46Z', 'Bail')
def mango(p):
    """fat at the shoulder, with a small beak"""
    p.b('M20 -232C190 -270 326 -128 306 50C290 204 136 306 -58 300C-164 296 -276 258 -314 206C-328 184 -308 168 -284 170C-244 172 -240 118 -236 60C-226 -96 -120 -206 20 -232Z', 'Mango'); p.wl('M238 -78C268 40 212 158 106 214', 24, 'Shine'); p.wl('M62 232L46 236', 24, 'Shine')
    p.bl('M16 -230C14 -262 24 -286 44 -304', 20, 'Stalk'); p.b('M36 -296C104 -392 250 -404 348 -336C256 -276 126 -246 36 -296Z', 'Leaf'); p.wl('M72 -302C150 -334 226 -342 300 -334', 7, 'Vein')
def tiffin(p, words, k):
    """three boxes on one frame, the table at 0"""
    p.bl('M-190 -8V-470C-190 -540 -120 -560 0 -560S190 -540 190 -470V-8', 20, 'Frame'); p.b(slab(-54, -590, 108, 34, 17), 'Handle'); p.b('M-160 -426C-150 -500 -80 -520 0 -520S150 -500 160 -426Z', 'Lid')
    for i, t in enumerate(words): y = -414 + i * 138; p.b(slab(-160, y, 320, 126, 22), 'Box'); p.s.text(k, t, *p.at(0, y + 88), 78 * p.z, .5, WHITE, 'Food')
    p.b(slab(-206, -16, 412, 18, 9), 'Foot')
def cat(p):
    """sitting, looking at you. 620 high, the ground at 0"""
    p.bl('M150 -40C290 -20 330 -150 262 -214C240 -236 214 -226 210 -204', 44, 'Tail'); p.b('M-168 0C-196 -150 -150 -262 -104 -324H104C150 -262 196 -150 168 0Z', 'Body')
    p.b('M-166 -430L-176 -614C-176 -628 -160 -632 -150 -622L-84 -556C-34 -572 34 -572 84 -556L150 -622C160 -632 176 -628 176 -614L166 -430C166 -330 90 -286 0 -286S-166 -330 -166 -430Z', 'Head', edge=9)
    for k in (-1, 1): p.w(ring(72 * k, -440, 40, 36), 'Eye'); p.b(ring(72 * k, -440, 9, 32), 'Eye'); p.wl(f'M{52*k} -356L{196*k} -376M{52*k} -340L{190*k} -330', 5, 'Whisker'); p.wl(f'M{20*k} 0V-70', 7, 'Paw', cap='butt')
    p.w('M-20 -390H20L0 -368Z', 'Nose'); p.wl('M0 -368V-352C0 -336 -26 -334 -30 -348M0 -352C0 -336 26 -334 30 -348', 6, 'Mouth')
def shaved(s, cx, y, w, bottom):
    """a head whose beard runs off the sheet and becomes the strips"""
    p = Pic(s, cx, y); p.b('M-196 120C-230 -40 -170 -160 -40 -176C20 -200 180 -180 214 -60C224 0 210 80 196 120L160 120V30C60 40 -60 20 -110 -30C-120 20 -140 40 -160 50V120Z', 'Hair'); p.bl('M-160 60V200C-160 210 -160 220 -158 232M160 60V200C160 210 160 220 158 232', 10, 'Cheek', cap='butt')
    p.b('M-160 118C-210 96 -222 190 -164 206Z', 'Ear'); p.b('M160 118C210 96 222 190 164 206Z', 'Ear'); p.bl('M-112 92C-90 76 -60 78 -40 90M112 92C90 76 60 78 40 90', 18, 'Brow'); p.bl('M-104 134C-92 146 -62 146 -50 134M104 134C92 146 62 146 50 134', 11, 'Closed eye'); p.bl('M8 128C4 160 -20 184 -14 196C-8 204 8 204 18 198', 10, 'Nose')
    h = bottom - y; p.b(f'M-164 188C-150 230 -116 250 -84 238C-50 224 -30 214 0 226C30 214 50 224 84 238C116 250 150 230 164 188C176 262 196 310 250 346L{w/2} 396V{h}H{-w/2}V396L-250 346C-196 310 -176 262 -164 188Z', 'Beard'); p.w('M-40 262C-20 254 20 254 40 262C28 286 -28 286 -40 262Z', 'Mouth')
def phone_hurt(p):
    p.b(slab(-176, -340, 352, 680, 50), 'Phone'); p.wl('M-40 -300H40', 9); p.wl('M-6 -120L-60 -196L-44 -250L-118 -336M-6 -120L48 -200L36 -262L110 -338M-6 -120L98 -124L122 -168L176 -160M-6 -120L-104 -90L-176 -128M-6 -120L-40 -24L-110 22L-176 10M-6 -120L70 -30L176 -20', 7, 'Crack', join='miter')
    p.wl('M-60 -196L6 -176L48 -200M48 -200L98 -124L70 -30L-40 -24L-104 -90L-60 -196', 5, 'Crack', join='miter')
    for t in (32, -32):
        q = Pic(p.s, *p.at(0, 130), p.z, t); q.b(slab(-206, -48, 412, 96, 48), 'Plaster'); q.w(slab(-196, -38, 392, 76, 38), 'Plaster'); q.b(slab(-62, -38, 124, 76), 'Pad') if t < 0 else None
        for x in (-160, -120, 120, 160):
            for y in (-16, 16): q.b(ring(x, y, 6), 'Hole')
def sewing(p):
    """the black machine with the wheel. The table at 0"""
    p.b(slab(-330, -46, 660, 46, 12), 'Bed'); p.b('M96 -46C120 -120 116 -190 100 -236H-150C-168 -236 -176 -224 -176 -208V-168H-262V-300C-262 -346 -230 -366 -190 -366H206C262 -366 286 -330 280 -280C272 -190 270 -120 296 -46Z', 'Machine')
    p.bl('M-218 -168V-70', 11, 'Needle'); p.b('M-250 -76H-188V-60H-250Z', 'Foot'); p.b(slab(-236, -420, 34, 56, 6), 'Post'); p.b(slab(120, -446, 64, 76, 8), 'Spool'); p.wl('M120 -424H184M120 -408H184M120 -392H184', 4, cap='butt'); p.bl('M130 -430C40 -470 -110 -440 -218 -424L-218 -168', 3.4, 'Thread')
    p.w(ring(330, -270, 88), 'Rim'); p.b(ring(330, -270, 78), 'Wheel'); p.w(ring(330, -270, 50)); p.bl('M330 -330V-210M270 -270H390', 12); p.b(ring(330, -270, 17)); p.wl('M-160 -300H70M-160 -284H70', 4); p.w(star(168, -292, 34, 8, .45), 'Flower'); p.b(ring(168, -292, 7)); p.wl('M196 -80C190 -130 200 -180 196 -230', 4)
def mosquito(p):
    """striped legs, thin wings, and a needle"""
    for k in (-1, 1):
        for d in (f'M{20*k} -34L{140*k} -196L{236*k} -70L{330*k} -120', f'M{26*k} 6L{196*k} -64L{290*k} 96L{372*k} 84', f'M{20*k} 44L{150*k} 86L{226*k} 236L{318*k} 252'): p.bl(d, 19, 'Leg', join='miter'); p.wl(d, 9, 'Stripes', cap='butt', join='miter', dash=(15, 40))
        p.b(f'M{10*k} -6C{84*k} -10 {196*k} 96 {214*k} 262C{212*k} 290 {180*k} 288 {162*k} 262C{118*k} 190 {50*k} 110 {10*k} 50Z', 'Wing', edge=8); p.wl(f'M{36*k} 24C{100*k} 70 {156*k} 160 {182*k} 246M{40*k} 56C{86*k} 100 {126*k} 170 {160*k} 232', 6, 'Vein')
    p.b('M-32 30C-46 160 -34 280 0 356C34 280 46 160 32 30Z', 'Body', edge=9)
    for y, w in ((108, 42), (156, 42), (204, 38), (252, 30), (296, 20)): p.w(slab(-w, y, 2 * w, 19), 'Band')
    p.b(ring(0, -4, 60, 68), 'Chest', edge=7); p.wl('M-22 -44C-30 -14 -30 16 -20 42M22 -44C30 -14 30 16 20 42M0 -50V46', 8, 'Lines'); p.b(ring(0, -100, 42), 'Head', edge=6); p.bl('M0 -140V-296', 12, 'Needle'); p.bl('M-16 -134C-46 -186 -72 -210 -108 -216M16 -134C46 -186 72 -210 108 -216', 9, 'Feeler'); p.w(ring(-19, -106, 11)); p.w(ring(19, -106, 11))
def car(p, k, t):
    """a car that is sorry. 560 wide, the ground at 0"""
    for x in (-226, 226): p.b(slab(x - 44, -100, 88, 100, 14), 'Tyre')
    p.b('M-272 -56V-190C-272 -236 -244 -252 -206 -258L-150 -396C-138 -424 -118 -432 -92 -432H92C118 -432 138 -424 150 -396L206 -258C244 -252 272 -236 272 -190V-56Z', 'Body'); p.w('M-164 -262L-118 -380C-112 -394 -104 -398 -92 -398H92C104 -398 112 -394 118 -380L164 -262Z', 'Windscreen'); p.b('M-300 -300C-318 -300 -320 -258 -300 -256H-216L-204 -292Z', 'Mirror'); p.b('M300 -300C318 -300 320 -258 300 -256H216L204 -292Z', 'Mirror')
    for x in (-1, 1): p.w(ring(186 * x, -186, 46), 'Lamp'); p.b(ring(180 * x, -172, 17), 'Eye'); p.b(f'M{236*x} -178L{132*x} -222L{140*x} -246L{240*x} -236Z', 'Lid')
    p.wl('M-86 -150C-50 -196 50 -196 86 -150', 13, 'Mouth'); p.w(slab(-104, -124, 208, 56, 6), 'Plate'); p.s.text(k, t, *p.at(0, -84), 38 * p.z, .5, name='Plate text')
def sweater(p):
    p.b('M-90 -300C-40 -270 40 -270 90 -300L176 -262C216 -244 236 -214 250 -170L330 190L232 216L186 20V300H-186V20L-232 216L-330 190L-250 -170C-236 -214 -216 -244 -176 -262Z', 'Sweater'); p.b('M-92 -300C-88 -336 88 -336 92 -300C50 -262 -50 -262 -92 -300Z', 'Collar', edge=6); p.wl('M-186 262H186', 6, cap='butt')
    for i in range(-8, 9): p.wl(f'M{i*22} 264V298', 6, 'Rib', cap='butt')
    z = lambda y, h, n=9: 'M' + 'L'.join(f'{-180+360*i/(2*n):.0f} {y+(h if i%2 else 0)}' for i in range(2 * n + 1))
    p.wl(z(-128, 26), 9, 'Knit', cap='butt', join='miter'); p.wl(z(148, 26), 9, 'Knit', cap='butt', join='miter'); p.wl('M-182 -152H182M-182 -78H182M-182 124H182M-182 198H182', 7, 'Knit', cap='butt')
    for x in (-120, 0, 120): p.w(star(x, 24, 58, 8, .5), 'Snowflake'); p.b(ring(x, 24, 11))
    for k in (-1, 1): p.wl(f'M{216*k} 172L{318*k} 146M{206*k} 134L{308*k} 108', 8, 'Cuff', cap='butt')
def mouth(p, k):
    """wide open. 720 wide, its middle at 0"""
    p.b('M-360 0C-300 -150 -150 -240 -70 -240C-30 -240 -20 -222 0 -222S30 -240 70 -240C150 -240 300 -150 360 0C300 190 150 270 0 270S-300 190 -360 0Z', 'Lips'); p.w('M-300 -4C-240 -110 -120 -176 0 -176S240 -110 300 -4C240 140 130 206 0 206S-240 140 -300 -4Z', 'Inside'); p.b('M-276 -4C-220 -98 -116 -154 0 -154S220 -98 276 -4C220 124 122 182 0 182S-220 124 -276 -4Z', 'Inside')
    for i in range(-3, 4): x = i * 58; h = 74 - abs(i) * 11; y = -158 + i * i * 9.5; p.w(slab(x - 26, round(y), 52, h, 13), 'Tooth')
    p.w('M-176 116C-150 44 -60 26 0 48C60 26 150 44 176 116C130 156 70 178 0 178S-130 156 -176 116Z', 'Tongue'); p.bl('M0 70V150', 9, 'Tongue line'); p.s.text(k, 'আ', *p.at(0, 22), 112 * p.z, .5, WHITE, 'Letter')
def leaf(p, l=300, w=120, cuts=4):
    """from the stalk at 0 up to -l"""
    p.b(f'M0 0C{-w*1.35} {-l*.18} {-w*1.05} {-l*.75} 0 {-l}C{w*1.05} {-l*.75} {w*1.35} {-l*.18} 0 0Z', 'Leaf', edge=7); p.wl(f'M0 -8V{-l*.9}', 7, 'Vein')
    for i in range(cuts):
        y = -l * (.16 + i * .17)
        for k in (-1, 1): p.wl(f'M{12*k} {y:.0f}L{w*1.2*k:.0f} {y-l*.2:.0f}', 8, 'Cut')
def bull(p):
    p.b('M-150 -170C-250 -170 -340 -240 -330 -370C-326 -400 -300 -396 -296 -372C-286 -300 -220 -262 -120 -262Z', 'Horn'); p.b('M150 -170C250 -170 340 -240 330 -370C326 -400 300 -396 296 -372C286 -300 220 -262 120 -262Z', 'Horn')
    for k in (-1, 1): p.b(f'M{130*k} -156C{210*k} -176 {300*k} -140 {320*k} -84C{250*k} -56 {180*k} -70 {140*k} -96Z', 'Ear', edge=8); p.w(f'M{182*k} -124C{220*k} -132 {260*k} -118 {278*k} -96C{240*k} -88 {206*k} -92 {182*k} -124Z')
    p.b('M0 -276C80 -276 160 -250 168 -160C172 -60 140 20 126 90C140 150 120 262 0 262S-140 150 -126 90C-140 20 -172 -60 -168 -160C-160 -250 -80 -276 0 -276Z', 'Head', edge=8); p.w('M0 -220C44 -190 40 -60 30 60C20 90 -20 90 -30 60C-40 -60 -44 -190 0 -220Z', 'Blaze')
    for k in (-1, 1): p.w(ring(98 * k, -84, 26, 20), 'Eye'); p.b(ring(94 * k, -82, 13), 'Eye'); p.wl(f'M{64*k} -116L{132*k} -112', 8, 'Lid')
    p.w('M-104 112C-104 86 104 86 104 112C122 180 84 236 0 236S-122 180 -104 112Z', 'Muzzle'); p.b(ring(-46, 148, 19, 25), 'Nostril'); p.b(ring(46, 148, 19, 25), 'Nostril'); p.bl('M-46 204C-20 218 20 218 46 204', 9, 'Mouth'); p.b('M-62 -300C-40 -250 40 -250 62 -300C70 -244 40 -216 0 -204C-40 -216 -70 -244 -62 -300Z', 'Forelock')
def hand(p):
    """a hand pressed on the glass, the wrist at 0. White on black"""
    p.w('M-100 0V-84C-146 -130 -166 -180 -165 -244H165C170 -170 150 -118 108 -80V0Z', 'Palm')
    for d, w in (('M-126 -232L-146 -386', 78), ('M-42 -240L-50 -456', 78), ('M42 -240L42 -474', 78), ('M126 -232L138 -414', 78), ('M106 -116L256 -248', 82)): p.wl(d, w, 'Finger')
    p.bl('M-146 -196C-80 -172 -10 -186 48 -224M-150 -146C-70 -122 30 -142 104 -206M120 -176C62 -156 22 -100 30 -36', 9, 'Lines of the hand')
    for x, y, a in ((-146, -372, -8), (-50, -442, -2), (42, -460, 0), (137, -400, 4), (246, -240, 48)):
        q = Pic(p.s, *p.at(x, y), p.z, a, negative=p.ink == WHITE)
        for r in (7, 16, 25): q.bl(f'M{-r} 16V0C{-r} {-r*1.3:.0f} {r} {-r*1.3:.0f} {r} 0V16', 4, 'Fingerprint', cap='butt')
def doorway(p, w, h):
    """white on black: an open door and the light that falls out. The threshold starts at 0"""
    p.w(f'M0 0V{-h}H{w}V0L{w+118} 74H-36Z', 'Light'); p.b(f'M0 0V{-h}L-148 {-h-56}V74L0 0Z', 'Door'); p.wl(f'M-4 -2V{-h+2}L-146 {-h-52}V70Z', 5, 'Door', join='miter')
    f = lambda x, y: f'{x:.0f} {y + (-x / 148) * (74 if y > -h / 2 else -56) * abs(y + h / 2) / (h / 2):.0f}'       # the same slope as the edge of the door
    for a, b in ((-h + 34, -h * .56), (-h * .47, -34)): p.wl('M' + 'L'.join(f(x, y) for x, y in ((-28, a), (-118, a), (-118, b), (-28, b))) + 'Z', 4, 'Panel', join='miter')
    p.w(ring(-130, -h * .5, 8), 'Handle')

# ---- pictures for the everyday set
def kettle(p, k):
    p.bl('M-146 -250C-176 -470 176 -470 146 -250', 26, 'Handle'); p.b('M-176 -96C-270 -100 -280 -196 -334 -252L-378 -236L-362 -204C-322 -170 -316 -26 -168 -12Z', 'Spout')
    p.b('M-176 0C-232 -70 -210 -226 -112 -256H112C210 -226 232 -70 176 0C120 18 -120 18 -176 0Z', 'Kettle'); p.b('M-116 -266C-96 -326 96 -326 116 -266Z', 'Lid'); p.b(ring(0, -330, 19), 'Knob'); p.wl('M150 -196C176 -150 176 -90 156 -44', 13, 'Shine'); p.s.text(k, 'চা', *p.at(-10, -64), 176 * p.z, .5, WHITE, 'Tea', turn=round(math.degrees(math.atan2(p.m[1], p.m[0])), 1))
def fish(p):
    """a hilsa, 770 wide, its middle at 0"""
    body = 'M-372 18C-300 -110 -150 -178 0 -172C130 -166 230 -90 288 -14C296 0 296 10 288 24C230 100 120 170 -10 172C-160 172 -300 116 -372 18Z'
    p.b('M-60 -166C-20 -236 60 -246 96 -238C92 -200 96 -172 118 -142Z', 'Fin'); p.b('M20 166C40 214 100 226 130 214C128 184 136 160 156 130Z', 'Fin'); p.b(body, 'Fish'); p.b('M272 4C320 -60 360 -120 392 -190C372 -90 372 90 396 196C360 130 320 70 272 4Z', 'Tail', edge=8)
    p.wl('M-196 -150C-150 -60 -150 80 -196 148', 11, 'Gill'); p.w(ring(-276, -20, 25), 'Eye'); p.b(ring(-276, -20, 11)); p.wl('M-366 20C-340 28 -318 24 -300 14', 8, 'Mouth'); inside = area('M-150 0C-150 -100 -120 -146 0 -146C116 -142 206 -76 262 4C206 82 110 146 -10 146C-120 146 -150 100 -150 0Z')
    d = ''
    for i, x in enumerate(range(-126, 260, 44)):
        for y in range(-154 + (24 if i % 2 else 0), 160, 48):
            if inside.contains((x, y - 19)) and inside.contains((x, y + 19)) and inside.contains((x + 20, y)): d += f'M{x} {y-20}C{x+26} {y-16} {x+26} {y+16} {x} {y+20}'
    p.wl(d, 7, 'Scales')
def crow(p):
    p.b('M-92 -76L-62 -92C-54 -122 -14 -128 6 -104C20 -88 28 -74 48 -62L150 8L112 6L124 26L62 4C20 22 -22 8 -40 -24C-48 -40 -50 -54 -52 -66Z', 'Crow', edge=7); p.w(ring(-32, -94, 6)); p.bl('M4 8V26M22 6V26', 6, 'Legs'); p.wl('M-2 -52C16 -22 44 -8 78 -2', 5, 'Wing')
def pole(s, x, y0, y1):
    """a pole that carries far too many lines"""
    p = Pic(s); p.b(slab(x - 19, y0, 38, y1 - y0), 'Pole'); p.b(slab(x - 160, y0 + 34, 320, 22), 'Arm'); p.b(slab(x - 126, y0 + 104, 252, 22), 'Arm')
    for i in (-140, -86, 86, 140): p.b(slab(x + i - 9, y0 + 6, 18, 30, 5), 'Insulator')
    for i, (l, m, r, w) in enumerate(((y0 + 60, y0 + 16, y0 + 34, 8), (y0 + 100, y0 + 40, y0 + 96, 12), (y0 + 176, y0 + 116, y0 + 150, 8), (y0 + 210, y0 + 140, y0 + 226, 15), (y0 + 284, y0 + 170, y0 + 264, 9), (y0 + 330, y0 + 196, y0 + 350, 12))):
        p.bl(f'M{M} {l}C{(M+x)/2:.0f} {l+58} {x-90} {m+46} {x} {m}C{x+80} {m+54} {(x+W-M)/2:.0f} {r+66} {W-M} {r}', w, 'Line', cap='butt')
    for cx, cy, r, a in ((x + 8, y0 + 236, 82, 26), (x - 16, y0 + 250, 62, 16), (x + 22, y0 + 262, 96, 13), (x - 4, y0 + 224, 44, 14)): p.bl(ring(cx, cy, r, r * .8), a, 'Loop', edge=4)
def rehal(p):
    """an open book on its folding stand, the floor at 0"""
    for k in (-1, 1): p.b(f'M{-250*k} 0H{-168*k}L{276*k} -262L{232*k} -318Z', 'Stand', edge=9)
    for k in (-1, 1): p.wl(f'M{-176*k} -26L{-60*k} -102', 7, 'Carving'); p.w(star(-122 * k, -64, 17, 8, .5), 'Carving')
    p.b('M0 -226C-90 -300 -220 -322 -330 -300V-520C-220 -544 -90 -520 0 -446C90 -520 220 -544 330 -520V-300C220 -322 90 -300 0 -226Z', 'Book', edge=10); p.wl('M0 -432V-244', 9, 'Fold', cap='butt')
    for k in (-1, 1):
        for i in range(4): y = -484 + i * 44; p.wl(f'M{44*k} {y+42}C{120*k} {y-8} {220*k} {y-20} {294*k} {y-12}', 9, 'Line of text')
        p.w(star(300 * k, -540, 0.1, 4))
    for a in range(-60, 61, 20): c, q = math.sin(math.radians(a)), -math.cos(math.radians(a)); p.bl(f'M{c*190:.0f} {-420+q*190:.0f}L{c*(250 if a%40 else 290):.0f} {-420+q*(250 if a%40 else 290):.0f}', 13, 'Light')
def flood(s, x0, x1, y0, y1):
    """a roof, a palm and a boat, and then only water"""
    w = x1 - x0; p = Pic(s, x0, y0, w / 770); h = (y1 - y0) / (w / 770)
    p.bl('M560 40C566 -90 600 -190 640 -250', 26, 'Palm')
    for d in ('M640 -250C570 -320 490 -310 440 -250C500 -274 570 -262 640 -250Z', 'M640 -250C600 -350 520 -390 460 -376C530 -350 580 -300 640 -250Z', 'M640 -250C660 -350 730 -380 770 -360C710 -340 676 -300 640 -250Z', 'M640 -250C710 -300 760 -270 770 -210C736 -250 690 -256 640 -250Z', 'M640 -250C600 -220 566 -170 570 -120C590 -170 612 -210 640 -250Z', 'M640 -250C690 -220 712 -170 704 -110C690 -166 668 -210 640 -250Z'): p.b(d, 'Leaf')
    p.b('M40 40L132 -150H372L464 40Z', 'Roof')
    for i in range(1, 9): p.wl(f'M{132+240*i/9:.0f} -146L{40+424*i/9:.0f} 40', 6, 'Tin', cap='butt')
    q = Pic(s, *p.at(214, -150), p.z * 1.0); q.b('M-60 -4C-86 -30 -70 -66 -40 -60C-30 -40 0 -36 16 -52C10 -86 40 -100 54 -80L72 -72L56 -64C60 -30 40 0 10 0H-30Z', 'Hen'); q.bl('M-14 -2V14M4 -2V14', 5, 'Legs')
    wave = lambda y, a: f'M0 {y}' + ''.join(f'q{770/12:.2f} {-a if i%2 else a} {770/6:.2f} 0' for i in range(6)); p.b(wave(20, 26) + f'V{h:.0f}H0Z', 'Water', edge=8)
    for i in range(1, 6):
        y = 20 + i * (h - 20) / 6
        if y < h - 16: p.wl(f'M{30+(i%2)*40} {y:.0f}' + ''.join(f'q{58.3:.1f} {-20 if j%2 else 20} {116.6:.1f} 0' for j in range(5 if i % 2 else 6)), 8, 'Wave')
    q = Pic(s, *p.at(560, 96), p.z); q.b('M-150 -30C-90 10 90 10 170 -46C150 30 90 54 0 54C-80 54 -130 26 -150 -30Z', 'Boat', edge=9)
    for x in (-50, 14, 78): q.b(slab(x - 30, -52, 58, 46, 8), 'Sack', edge=5)
def plot(p, k, t):
    """a piece of land, cut out like cake. 700 wide"""
    p.b('M-350 -60L0 116V330C-60 312 -90 270 -150 262C-220 252 -290 206 -350 150Z', 'Earth'); p.b('M350 -60L0 116V330C70 320 110 268 170 256C230 246 300 200 350 150Z', 'Earth'); p.wl('M0 116V330', 7, cap='butt'); p.w('M-350 -60L0 -236L350 -60L0 116Z', 'Field'); p.bl('M-350 -60L0 -236L350 -60L0 116Z', 12, 'Field', join='miter')
    for d in ('M-300 40C-220 70 -120 130 -40 176', 'M-300 96C-240 120 -190 160 -120 184', 'M300 40C220 70 120 130 40 176', 'M300 100C240 126 160 170 70 236'): p.wl(d, 9, 'Layer')
    for x, y, r in ((-200, 132, 12), (-90, 220, 15), (190, 150, 14), (110, 246, 10), (-260, 60, 8)): p.w(ring(x, y, r, r * .74), 'Stone')
    for x, y in ((-210, -60), (-130, -96), (-120, -20), (-40, 30), (40, -170), (150, -90), (210, -50), (60, 50), (130, 0), (-40, -170)): p.bl(f'M{x-13} {y}L{x-19} {y-24}M{x} {y}V{y-32}M{x+13} {y}L{x+19} {y-24}', 7, 'Grass')
    p.bl('M20 -40V-296', 18, 'Post'); p.b('M20 -314H250L212 -260L250 -206H20Z', 'Flag', edge=7); p.s.text(k, t, *p.at(118, -238), 58 * p.z, .5, WHITE, 'Size')
def knot(p):
    """a water pipe that has looped around itself, with one drop left. Centre at 0"""
    a = 74; p.bl('M-392 -96H-210C-20 -96 170 0 150 130C132 246 -130 246 -148 130C-166 6 20 -96 170 -96H282', a, 'Pipe', cap='butt')
    p.bl('M-104 24C-40 -52 66 -96 170 -96', a, 'Pipe', edge=11, cap='butt'); p.bl('M-128 62C-116 40 -104 24 -92 10M160 -96H190', a, 'Pipe', cap='butt'); p.wl('M-104 176C-60 212 60 212 104 172', 11, 'Shine')
    for x in (-392, -262): p.b(slab(x, -148, 36, 104, 6), 'Collar', edge=6)
    p.b('M270 -146H352C404 -146 424 -112 424 -64V-4H340V-46C340 -56 334 -60 324 -60H270Z', 'Tap', edge=6); p.b(slab(298, -196, 32, 54)); p.b(slab(246, -226, 136, 34, 17), 'Handle'); p.b('M382 40C408 84 420 102 420 124A38 38 0 0 1 344 124C344 102 356 84 382 40Z', 'Drop')
def cylinder(p, k):
    """a gas cylinder that is already on its way. The ground at 0"""
    p.bl('M-46 -150L-104 -92L-176 -120', 38, 'Leg'); p.bl('M-176 -120L-206 -158', 30, 'Foot'); p.bl('M46 -150L120 -92L92 -12H150', 38, 'Leg')
    q = Pic(p.s, *p.at(0, -150), p.z, 9); q.b('M-152 -40C-152 6 -90 14 0 14S152 6 152 -40V-280C152 -350 90 -376 0 -376S-152 -350 -152 -280Z', 'Cylinder', edge=8); q.wl('M-148 -262H148M-148 -76H148', 9, 'Seam', cap='butt'); q.b('M-84 -384C-90 -470 -84 -486 -70 -486H70C84 -486 90 -470 84 -384H52C56 -430 54 -448 46 -448H-46C-54 -448 -56 -430 -52 -384Z', 'Collar'); q.b(slab(-19, -430, 38, 60, 5), 'Valve'); q.b(slab(-34, -444, 68, 20, 8), 'Valve')
    x, y = q.at(0, -146); p.s.text(k, 'গ্যাস', x, y, 92 * p.z, .5, WHITE, 'Word', turn=9)
    for y, x in ((-420, -330), (-340, -380), (-260, -320)): p.bl(f'M{x} {y}H{x+110}', 15, 'Speed')
def nib(p):
    """the pen that signs, with a heart where the ink breathes. The point at 0"""
    p.b('M0 0C-40 -120 -150 -200 -140 -330C-134 -396 -110 -430 -104 -470H104C110 -430 134 -396 140 -330C150 -200 40 -120 0 0Z', 'Nib'); p.wl('M0 -14V-226', 8, 'Slit', cap='butt'); p.w('M0 -214C-54 -254 -74 -282 -60 -312C-46 -338 -12 -334 0 -306C12 -334 46 -338 60 -312C74 -282 54 -254 0 -214Z', 'Heart'); p.b(slab(-120, -500, 240, 38, 8), 'Ring', edge=6); p.b('M-104 -508H104L88 -700H-88Z', 'Pen'); p.wl('M52 -528L44 -676', 12, 'Shine'); p.wl('M-92 -400C-108 -330 -96 -270 -72 -226', 9, 'Shine')
def cabin(s, x, y, w, h):
    """what a learner sees"""
    s.path(slab(x, y, w, h), name='Cabin'); cx = x + w / 2; top, bot = y + 44, y + h * .62; hz = y + h * .27; s.path(f'M{num(x+92)} {num(top)}H{num(x+w-92)}L{num(x+w-34)} {num(bot)}H{num(x+34)}Z', WHITE, name='Windscreen')
    s.path(f'M{num(cx-20)} {num(hz)}H{num(cx+20)}L{num(cx+270)} {num(bot)}H{num(cx-270)}Z', name='Road')
    for a, b in ((.06, .17), (.28, .46), (.62, .94)): f = lambda t: hz + (bot - hz) * t; g = lambda t: 2.5 + 15 * t; s.path(f'M{num(cx-g(a))} {num(f(a))}H{num(cx+g(a))}L{num(cx+g(b))} {num(f(b))}H{num(cx-g(b))}Z', WHITE, name='Road mark')
    s.path(f'M{num(x+34+58*(bot-hz)/(bot-top))} {num(hz)}H{num(x+w-34-58*(bot-hz)/(bot-top))}', None, BLACK, 7, 'Horizon'); p = Pic(s, cx, y); p.b(slab(-104, 40, 208, 66, 20), 'Mirror', edge=8); p.w(slab(-88, 54, 176, 38, 10)); p.b(slab(-10, 8, 20, 40))
    for tx, th in ((-300, 74), (-240, 50), (268, 80), (208, 46)): q = Pic(s, cx + tx, hz + 4); q.bl(f'M0 0V{-th*.5:.0f}', 9, 'Tree', cap='butt'); q.b(f'M0 {-th*1.5:.0f}L{th*.42:.0f} {-th*.3:.0f}H{-th*.42:.0f}Z', 'Tree')
    q = Pic(s, cx, y + h); wheel_ = 'M-236 0C-246 -176 -134 -270 0 -270S246 -176 236 0'; q.wl(wheel_, 62, 'Rim', cap='butt'); q.bl(wheel_, 42, 'Steering wheel', cap='butt')
    q.b('M-210 -84C-130 -96 -112 -146 -66 -150H66C112 -146 130 -96 210 -84L206 -30C146 -36 104 -18 78 0H-78C-104 -18 -146 -36 -206 -30Z', 'Spoke', edge=9); q.wl(ring(0, -76, 36), 8, 'Horn')
def penguin(p):
    """at home at last. 430 high, the floor at 0"""
    p.b('M-118 -20C-160 -120 -150 -300 -92 -362C-60 -440 60 -440 92 -362C150 -300 160 -120 118 -20Z', 'Penguin'); p.w('M-78 -16C-112 -100 -100 -230 -62 -286C-78 -330 -56 -366 -18 -350L0 -334L18 -350C56 -366 78 -330 62 -286C100 -230 112 -100 78 -16Z', 'Front')
    p.b(ring(-30, -324, 9)); p.b(ring(30, -324, 9)); p.b('M-20 -302H20L0 -268Z', 'Beak'); p.b('M-120 -270C-180 -220 -210 -140 -200 -90C-170 -120 -140 -150 -130 -200Z', 'Wing', edge=6); p.b('M120 -270C180 -220 210 -140 200 -90C170 -120 140 -150 130 -200Z', 'Wing', edge=6); p.b('M-100 0C-110 -30 -30 -34 -14 0Z', 'Foot', edge=5); p.b('M100 0C110 -30 30 -34 14 0Z', 'Foot', edge=5)
def cooler(p):
    """the machine on the wall, 560 wide, its top at 0"""
    p.b(slab(-280, 0, 560, 150, 20), 'Cooler'); p.wl('M-236 104H236M-236 124H236', 7, 'Slot'); p.w(ring(236, 44, 9), 'Light')
    for i in range(6): x = -210 + i * 84; p.bl(f'M{x} 176C{x-24} 200 {x+22} 222 {x-4} 250', 12, 'Cold air')
def tuberose(p):
    """white on black. The cut end at 0"""
    p.wl('M0 0C10 -160 -14 -320 6 -520', 11, 'Stem'); p.w('M2 -110C-60 -150 -90 -220 -96 -300C-50 -250 -14 -190 2 -110Z', 'Leaf'); p.w('M4 -60C60 -90 96 -150 110 -226C60 -190 20 -130 4 -60Z', 'Leaf')
    for y, k, z in ((-300, 1, 1), (-340, -1, 1), (-384, 1, .92), (-424, -1, .86), (-462, 1, .74), (-496, -1, .62)):
        q = Pic(p.s, *p.at(2, y), p.z * z, 52 * k, negative=True)
        for a in (-34, 0, 34): q2 = Pic(p.s, *q.at(0, 0), p.z * z, 52 * k + a, negative=True); q2.b('M0 0C-24 -40 -22 -84 0 -112C22 -84 24 -40 0 0Z', 'Petal', edge=3)
    for a in (-16, 14): q = Pic(p.s, *p.at(6, -514), p.z * .6, a, negative=True); q.b('M0 0C-18 -30 -16 -62 0 -84C16 -62 18 -30 0 0Z', 'Bud', edge=3)
def ambulance(p, k):
    """leaning into the road. The ground at 0"""
    p.m = (p.m[0], p.m[1], p.m[2] - .16 * p.z, p.m[3], p.m[4], p.m[5]); p.b('M-330 -60V-318C-330 -340 -318 -350 -298 -350H150C176 -350 196 -340 212 -318L292 -204L344 -182C356 -176 360 -166 360 -152V-60Z', 'Ambulance'); p.w('M120 -310H146C160 -310 170 -304 178 -292L236 -206H120Z', 'Window'); p.wl('M-330 -122H92', 13, 'Stripe', cap='butt'); p.w(ring(336, -128, 12, 15), 'Lamp'); p.b('M-20 -354C-20 -402 66 -402 66 -354Z', 'Siren')
    p.b(burst(23, -366, 60, 118, 7, 9, 200, 340), 'Siren'); p.s.text(k, '২৪ ঘণ্টা', *p.at(-114, -196), 104 * p.z, .5, WHITE, 'Hours')
    for x in (-206, 236): p.w(ring(x, -56, 72), 'Rim'); wheel(p, x, -56, 57)
    for y, x, l in ((-270, -452, 74), (-196, -470, 100), (-122, -448, 86)): p.bl(f'M{x} {y}H{x+l}', 16, 'Speed')
def roach(p):
    for k in (-1, 1):
        for d, w in ((f'M{40*k} -110L{160*k} -170L{216*k} -260L{260*k} -270', 17), (f'M{60*k} 0L{210*k} -20L{290*k} 50L{336*k} 46', 18), (f'M{56*k} 90L{180*k} 150L{236*k} 280L{286*k} 306', 20)): p.bl(d, w, 'Leg', join='miter')
        for x, y in ((120, -156), (186, -218), (150, -14), (252, 14), (126, 130), (206, 214)): p.bl(f'M{x*k} {y}l{20*k} {-22 if y<0 else 20}', 7, 'Hair')
        p.bl(f'M{26*k} -222C{80*k} -340 {200*k} -350 {300*k} -330', 8, 'Feeler')
    p.b('M0 -96C90 -96 124 0 120 110C116 230 60 320 0 336C-60 320 -116 230 -120 110C-124 0 -90 -96 0 -96Z', 'Wings', edge=8); p.wl('M0 -80C14 60 4 200 -30 318', 8, 'Wing')
    for i in range(5): p.wl(f'M{-14-i*3} {-20+i*56}C{-60} {i*56} {-88} {20+i*56} {-104+i*7} {60+i*52}M{22-i*5} {-20+i*56}C{60} {i*56} {88} {20+i*56} {104-i*7} {60+i*52}', 5, 'Vein')
    p.b('M0 -206C84 -206 118 -160 108 -112C70 -84 -70 -84 -108 -112C-118 -160 -84 -206 0 -206Z', 'Shield', edge=8); p.w(ring(-40, -146, 22, 27)); p.w(ring(40, -146, 22, 27)); p.b('M-44 -214C-44 -262 44 -262 44 -214C20 -202 -20 -202 -44 -214Z', 'Head', edge=5)
def parrot(p):
    """on its perch, 620 high. The perch at 0"""
    p.b('M-70 30C-40 120 -10 220 60 330C70 230 66 120 40 20Z', 'Tail'); p.b('M-20 20C10 110 60 200 116 250C112 170 90 80 60 0Z', 'Tail', edge=6); p.b('M60 40C-90 60 -170 -60 -150 -210C-146 -330 -60 -390 30 -372C120 -354 150 -270 136 -190C130 -100 120 -10 60 40Z', 'Parrot'); p.b('M-138 -300C-190 -300 -222 -262 -208 -206C-196 -222 -176 -232 -146 -230Z', 'Beak', edge=8); p.w('M-150 -222C-160 -200 -152 -186 -134 -180L-128 -222Z')
    p.w(ring(-74, -290, 30), 'Eye'); p.b(ring(-78, -290, 13)); p.wl('M-134 -170C-90 -130 -20 -150 20 -200C50 -240 90 -250 130 -240', 10, 'Collar'); p.b('M-10 -130C70 -170 140 -120 134 -20C130 80 100 140 60 170C10 110 -30 -30 -10 -130Z', 'Wing', edge=8)
    for d in ('M30 -110C80 -60 90 10 76 100', 'M66 -120C108 -70 114 0 100 70', 'M8 -70C40 -20 56 40 58 120'): p.wl(d, 8, 'Feather')
    p.b(slab(-250, 34, 480, 26, 13), 'Perch', edge=6); p.bl('M-46 26V58M-18 30V60', 17, 'Claw', edge=4)
def hennaed(p):
    """the same hand, black, with the vine and the sun drawn into it"""
    p.b('M-100 0V-84C-146 -130 -166 -180 -165 -244H165C170 -170 150 -118 108 -80V0Z', 'Palm')
    for d, w in (('M-126 -232L-146 -386', 78), ('M-42 -240L-50 -456', 78), ('M42 -240L42 -474', 78), ('M126 -232L138 -414', 78), ('M106 -116L256 -248', 82)): p.bl(d, w, 'Finger')
    c = (0, -170); p.w(burst(*c, 30, 74, 16, 6), 'Sun'); p.wl(ring(*c, 22), 6); p.w(ring(*c, 9)); p.wl(ring(*c, 86), 6)
    for i in range(24): a = math.pi * i / 12; p.w(ring(c[0] + 101 * math.cos(a), c[1] + 101 * math.sin(a), 5), 'Dot')
    for (x0, y0), (x1, y1) in (((-131, -286), (-147, -386)), ((-45, -300), (-50, -456)), ((42, -300), (42, -474)), ((130, -286), (138, -414)), ((180, -181), (256, -248))):
        l = math.hypot(x1 - x0, y1 - y0); q = Pic(p.s, *p.at(x0, y0), p.z, math.degrees(math.atan2(x1 - x0, y0 - y1)), negative=p.ink == WHITE); q.wl('M-37 0H37M-37 -14H37', 6, 'Band', cap='butt'); n = int((l - 20) // 34)
        for i in range(n): y = -34 - i * 34; q.w(f'M0 {y}C{-22} {y-4} {-24} {y-24} 0 {y-30}C24 {y-24} 22 {y-4} 0 {y}Z', 'Leaf'); q.b(ring(0, y - 15, 4))
        q.w(ring(0, -l - 10, 13), 'Tip')
    p.wl('M-100 -34H108M-100 -52H108M-100 -8H108', 6, 'Bracelet', cap='butt')
    for i in range(9): p.w(ring(-86 + i * 23, -21, 6), 'Bead')
