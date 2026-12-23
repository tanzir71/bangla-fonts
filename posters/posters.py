"""The posters. Each one has a single idea taken from the trade or from the word itself.
They share one headline line, one place for the phone number and one foot, so different posters side by side still look calm.
One solid picture on each, black enough to stop someone, never more than 45% of the sheet.
Rules: nothing under 17 points, nothing under 20 points in a Regular, no line under 1.4 points, nothing within 12 points of the edge except cut lines, only 100% black."""
from sheet import *
from pictures import *
import pictures

R, B = 'Nirob-Regular', 'Nirob-SemiBold'
MATRA = 104                              # every headline hangs from this line
def number(k):
    """the phone number and the font it is set in. The Bangla fonts have Bangla digits only; Dolna has the English ones"""
    return ('Dolna-SemiBold', '01700 000000') if ENGLISH else (k, '০১৭০০ ০০০০০০')
def foot(s, y=1120, rule=True):
    """publisher and place, printer and place, the day it comes down"""
    s.group = 'Foot'
    if rule: s.rect(M, y, W - 2 * M, 1.6, name='Foot line')
    for t, x in (('প্রকাশক, স্থান', 0), ('মুদ্রণ, স্থান', 2), ('তুলে নেব', 4)):
        w = s.text(B, t, col(x), y + 26, 18, name=t); a = col(x) + w + 8
        if rule: s.line(a, y + 28, col(x) + span(2) - 4, y + 28, 1.4, 'Write here')
    s.group = None
def head(s, k, t, name='Headline'):
    """the headline as wide as the sheet, hanging from the common line. Returns the baseline"""
    a, b, c, d = box(k, t); z = (W - 2 * M) / (c - a); y = MATRA + z * capital(k); s.text(k, t, M - a * z, y, z, name=name); return y
def phone(s, k=B, y=1092, note=None, x=M, w=None, fill=BLACK):
    k, n = number(k); s.group = 'Phone'; z = s.fit(k, n, x, y, w or W - 2 * M, name='Phone number', fill=fill)
    if note: s.left(R, note, x, y - z * capital(k) - 22, 27, name='Phone note')
    s.group = None
def strips(s, label, n=10, h=166, k=B):
    """tear-off strips. Cut along the dashes before the poster goes up"""
    k, t = number(k); s.group = 'Strips'; top = H - h; w = W / n; a, b, c, d = box(k, t); z = (h - 34) / (c - a); s.line(0, top, W, top, 1.4, 'Tear line', '6 5')
    for i in range(n):
        x = w * i
        if i: s.line(x, top, x, H, 1.4, 'Cut here', '6 5')
        s.text(k, t, x + w * .46, H - 18 + a * z, z, turn=-90, name='Strip number'); s.text(B, label, x + w * .78, H - 18, 17, turn=-90, name='Strip label')
    s.group = None
def white(s, k, t, x, y, w, name='Headline'):
    """a headline in white, as wide as w, hanging from y. Returns the baseline"""
    a, b, c, d = box(k, t); z = w / (c - a); s.text(k, t, x - a * z, y + z * capital(k), z, name=name, fill=WHITE); return y + z * capital(k)
def facts(s, rows, y, lead=40, x=None, size=28):
    s.group = 'Facts'
    for i, (l, v) in enumerate(rows): s.left(R, l, M, y + i * lead, 24, name='Label'); s.left(R if i else B, v, x or col(1) + 40, y + i * lead, size, name='Value')
    s.group = None

def tolet():
    # one flat in the building is empty
    s = Sheet('to-let', 'ভাড়া হবে'); k = 'Janala-Bold'; head(s, k, 'ভাড়া হবে'); s.group = 'Building'; building(s, M, 392, W - 2 * M, 424, 'TO-LET'); s.group = 'Facts'
    for i, (l, v) in enumerate((('ফ্ল্যাট', '২ বেড, ২ বাথ'), ('ভাড়া', '১৮,০০০ টাকা'), ('কবে থেকে', '১ ফেব্রুয়ারি'))): s.left(R, l, col(2 * i), 858, 22, name='Label'); s.left(B, v, col(2 * i), 896, 33, name='Value')
    s.group = None; s.lines(R, 'তিন তলা, দক্ষিণ পাশ। গ্যাস ও লিফট আছে\nবাড়ি ১২, রোড ৫, ব্লক সি, মিরপুর ১০, ঢাকা', M, 950, 28, 42, name='Details'); phone(s, k); foot(s); return s

def roommate():
    # two toothbrushes, one still to come
    s = Sheet('roommate', 'রুমমেট চাই'); k = 'Chhata-SemiBold'; head(s, k, 'রুমমেট চাই'); gx, top, base = W - M - 170, 640, 940
    def brush(at, foot_, turn):
        L = 560; p = pathops.Path(); q = p.getPen(); cs, sn = math.cos(math.radians(turn)), math.sin(math.radians(turn))
        def T(x, y): return at + x * cs + y * sn, foot_ + x * sn - y * cs
        def bar(x0, y0, x1, y1, r):
            c = .4477 * r
            q.moveTo(T(x0 + r, y0)); q.lineTo(T(x1 - r, y0)); q.curveTo(T(x1 - c, y0), T(x1, y0 + c), T(x1, y0 + r)); q.lineTo(T(x1, y1 - r)); q.curveTo(T(x1, y1 - c), T(x1 - c, y1), T(x1 - r, y1))
            q.lineTo(T(x0 + r, y1)); q.curveTo(T(x0 + c, y1), T(x0, y1 - c), T(x0, y1 - r)); q.lineTo(T(x0, y0 + r)); q.curveTo(T(x0, y0 + c), T(x0 + c, y0), T(x0 + r, y0)); q.closePath()
        bar(-15, 0, 15, L - 170, 14); bar(-8, L - 190, 8, L - 110, 4); bar(-15, L - 124, 15, L, 12)
        return p, T, L
    s.group = 'Toothbrushes'; p, T, L = brush(gx + 30, base - 18, -13); p.simplify(); s.path(K.dof(p), name='The one who lives here')
    for i in range(7):
        y0 = L - 114 + i * 15.4; a, b, c, d = T(-21, y0), T(-62, y0), T(-62, y0 + 8.5), T(-21, y0 + 8.5); s.path('M' + 'L'.join(f'{num(u)} {num(v)}' for u, v in (a, b, c, d)) + 'Z', name='Bristle')
    p, T, L = brush(gx - 30, base - 18, 13); p.simplify(); s.path(K.dof(p), WHITE, BLACK, 3, 'The one to come', '8 7'); a, b, c, d = (T(21, L - 114), T(62, L - 114), T(62, L - 12), T(21, L - 12)); s.path('M' + 'L'.join(f'{num(u)} {num(v)}' for u, v in (a, b, c, d)) + 'Z', None, BLACK, 3, 'The one to come', '8 7')
    s.path(f'M{gx-128} {top}L{gx-104} {base}H{gx+104}L{gx+128} {top}Z', None, BLACK, 8, 'Glass', join='round'); s.group = None
    s.left(B, 'ছাত্রী বা চাকরিজীবী নারী', M, 372, 34, name='For whom'); s.lines(R, 'এক রুমে দুইজন\nবাথরুম ও বারান্দা সাথে\nগ্যাস, ওয়াইফাই আছে', M, 440, 30, 48, name='Room')
    s.left(R, 'ভাড়া', M, 640, 22, name='Label'); s.left(B, '৪,৫০০ টাকা', M, 686, 46, name='Rent'); s.left(R, 'কবে থেকে', M, 750, 22, name='Label'); s.left(B, '১ ফেব্রুয়ারি', M, 792, 38, name='From'); s.lines(R, 'চতুর্থ তলা, বাড়ি ৮\nতাজমহল রোড\nমোহাম্মদপুর, ঢাকা', M, 860, 28, 42, name='Address'); phone(s, k); foot(s); return s

def admission():
    # each class is a step
    s = Sheet('admission', 'ভর্তি চলছে'); k = 'Nirob-Bold'; head(s, k, 'ভর্তি চলছে'); y0, n, dx, dy = 892, 5, (W - 2 * M) / 5, 92; s.group = 'Stairs'; d = f'M{M} {y0}'
    for i in range(n): d += f'V{y0-dy*(i+1)}H{num(M+dx*(i+1))}'
    s.path(d + f'V{y0}Z', name='Stairs'); pupil(Pic(s, M + dx * 1.24, y0 - dy * 2))
    for i, t in enumerate('৬ ৭ ৮ ৯ ১০'.split()): s.text(k, t, M + dx * (i + .5), y0 - dy * (i + 1) + 80, 92, .5, name='Class', fill=WHITE)
    s.group = None; s.lines(B, 'গণিত\nবিজ্ঞান\nইংরেজি', M, 346, 40, 56, name='Subject'); s.left(B, 'আলোর পাঠ কোচিং', M, 946, 38, name='Name'); s.left(R, 'কলেজ রোড, রাজশাহী', M, 990, 29, name='Address'); s.text(B, '৫ জানুয়ারি', W - M, 946, 38, 1, name='Start'); s.text(R, 'ক্লাস শুরু', W - M, 990, 29, 1, name='Start label'); phone(s, k); foot(s); return s

def tutor():
    # a page of a school exercise book
    s = Sheet('tutor', 'পড়াতে চাই'); k = 'Kolom-SemiBold'; s.group = 'Page'
    for y in range(116, 1020, 60): s.line(M, y, W - M, y, 1.6, 'Ruled line')
    s.line(118, 36, 118, 1016, 2.6, 'Margin line'); s.group = None
    x = 150; s.text(k, 'পড়াতে', x, 296, 236, name='Headline 1'); s.text(k, 'চাই', x, 536, 236, name='Headline 2')
    for i, t in enumerate(('গণিত ও বিজ্ঞান, ষষ্ঠ থেকে দশম', 'বাসায় গিয়ে, সপ্তাহে তিন দিন', 'নাম পদবি', 'পদার্থবিজ্ঞান, ঢাকা বিশ্ববিদ্যালয়')): s.text('Kolom-Regular', t, x, 646 + 60 * i, 38, name='Line')
    phone(s, k, 947, x=x, w=W - M - x - 14); s.group = 'Foot'
    for t, a in (('প্রকাশক, স্থান', x), ('মুদ্রণ, স্থান', x + (W - M - x) * .36), ('তুলে নেব', x + (W - M - x) * .72)): s.text(B, t, a, 1009, 18, name=t)
    s.group = None; strips(s, 'গণিত ও বিজ্ঞান', k=k); return s

def batch():
    # the blackboard
    s = Sheet('batch', 'ব্যাচে পড়াই'); k = 'Kolom-Bold'; s.group = 'Blackboard'; s.rect(M, M, W - 2 * M, 574, name='Board'); s.frame(M + 14, M + 14, W - 2 * M - 28, 546, 3.5, 'Frame'); s.items[-1]['stroke'] = WHITE
    white(s, k, 'ব্যাচে পড়াই', M + 44, MATRA, W - 2 * M - 88); s.lines(k, 'গণিত\nবিজ্ঞান\nইংরেজি', M + 52, 388, 60, 88, name='Subject', fill=WHITE)
    p = Pic(s, W - M - 280, 446, 1.1); p.w('M0 0V-84L112 0Z', 'Triangle'); p.w('M-10 0V-84H-94V0Z', 'Square'); p.wl('M0 12H112V124H0Z', 6, join='miter')
    for i in range(1, 4): p.wl(f'M{28*i} 12V124M0 {12+28*i}H112', 3, 'Grid', cap='butt')
    p.wl('M9 -92L93 -204L205 -120L121 -8Z', 6, join='miter')
    for i in range(1, 8): p.wl(f'M{9+10.5*i} {-92-14*i}L{121+10.5*i} {-8-14*i}', 4, 'Hatch', cap='butt')
    s.group = 'Ledge'; s.rect(M, 646, W - 2 * M, 16, name='Ledge'); q = Pic(s, M + 330, 644); q.b(slab(0, -40, 150, 40, 6), 'Duster', edge=6); q.w(slab(8, -15, 134, 8)); q = Pic(s, M + 540, 644); q.wl('M0 -8H64M92 -8H116', 26); q.bl('M0 -10H64M92 -10H116', 14, 'Chalk'); s.group = None
    s.left('Kolom-SemiBold', 'অষ্টম থেকে দশম, ব্যাচে ১০ জন', M, 728, 44, name='Classes'); s.lines('Kolom-Regular', 'শনি, সোম, বুধ বিকাল ৪টা। মিরপুর ১১, রোড ৩\nনাম পদবি, গণিত, জাহাঙ্গীরনগর বিশ্ববিদ্যালয়', M, 784, 33, 48, name='Line'); phone(s, k, 958); foot(s, 984); strips(s, 'ব্যাচে পড়াই', k=k); return s

def job():
    # one place is empty
    s = Sheet('job', 'একজন চাই'); k = 'Britto-SemiBold'; head(s, k, 'একজন চাই'); s.left(B, 'নিয়োগ বিজ্ঞপ্তি', M, 334, 40, name='Kind'); s.group = 'Team'; r = 33; dx = (W - 2 * M - 2 * r) / 5; dy = 99
    for j in range(4):
        for i in range(6):
            x, y = M + r + dx * i, 410 + dy * j
            if (i, j) == (4, 2): s.circle(x, y, r - 2.5, sw=5, name='The empty place')
            else: s.circle(x, y, r, name='Person')
    s.group = None; facts(s, (('পদ', 'দোকান সহকারী, ১ জন'), ('যোগ্যতা', 'এসএসসি পাস, বয়স ১৮ থেকে ৩০'), ('বেতন', '১২,০০০ টাকা ও দুপুরের খাবার'), ('আবেদন', 'ছবি ও সনদ নিয়ে ১৫ জানুয়ারির মধ্যে'), ('ঠিকানা', 'সততা স্টোর, সাহেব বাজার, রাজশাহী')), 800); phone(s, k); foot(s); return s

def chamber():
    # the week, with the open hours as doors you can walk through
    s = Sheet('chamber-hours', 'চক্ষু বিশেষজ্ঞ'); k = 'Hisab-SemiBold'; q = 'Hisab-Regular'; head(s, k, 'চক্ষু বিশেষজ্ঞ', 'Specialty')
    s.left(k, 'ডা. নাম পদবি', M, 304, 50, name='Name'); s.lines(q, 'এমবিবিএস, এফসিপিএস (চক্ষু)\nবিএমডিসি নিবন্ধন ০০০০০', M, 350, 28, 40, name='Degrees'); s.left(k, 'রোগী দেখার সময়', M, 470, 32, name='Hours title')
    x0, y0 = M + 96, 540; cw = (W - M - x0) / 7; ch = 96; s.group = 'Week'
    for i, t in enumerate('শনি রবি সোম মঙ্গল বুধ বৃহঃ শুক্র'.split()): s.text(k, t, x0 + cw * (i + .5), y0 - 14, 25, .5, name='Day')
    for j, t in enumerate(('সকাল', 'বিকাল', 'রাত')): s.left(k, t, M, y0 + ch * (j + .5) + 9, 27, name='Part of day')
    for i, j, t in ((1, 0, '৯-১টা'), (3, 0, '৯-১টা'), (5, 0, '৯-১টা'), (0, 1, '৩-৬টা'), (2, 1, '৩-৬টা'), (4, 1, '৩-৬টা'), (1, 2, '৭-৯টা'), (3, 2, '৭-৯টা'), (5, 2, '৭-৯টা')): s.rect(x0 + cw * i, y0 + ch * j, cw, ch, name='Open'); s.text(k, t, x0 + cw * (i + .5), y0 + ch * (j + .5) + 9, 27, .5, WHITE, name='Hours')
    for i in range(8): s.line(x0 + cw * i, y0, x0 + cw * i, y0 + 3 * ch, 1.6, 'Grid')
    for j in range(4): s.line(x0, y0 + ch * j, W - M, y0 + ch * j, 1.6, 'Grid')
    s.group = None; s.lines(q, 'চেম্বার: সেবা ভবন, দ্বিতীয় তলা\nহাসপাতাল মোড়, বগুড়া', M, 892, 34, 48, name='Address'); phone(s, k, note='সিরিয়ালের জন্য ফোন করুন'); foot(s); return s

def event():
    # an ektara, and the air around it
    s = Sheet('event', 'বাউল গান'); k = 'Dalan-Black'; x0 = col(3) + 4; y0, y1 = M, 1000; s.group = 'Ektara'; s.rect(x0, y0, W - M - x0, y1 - y0, name='Black'); cx = (x0 + W - M) / 2; cy = 716
    for r in (204, 246, 288): a = math.acos(min(1, 148 / r)); s.path(f'M{num(cx-r*math.cos(a))} {num(cy+30+r*math.sin(a))}A{r} {r} 0 0 0 {num(cx+r*math.cos(a))} {num(cy+30+r*math.sin(a))}', None, WHITE, 20, 'Sound')
    ektara(Pic(s, cx, cy, .98)); s.group = None
    w = x0 - M - 30; y = MATRA
    for t in ('বাউল', 'গান'):
        a, b, c, d = box(k, t); z = min(w / (c - a), 250); y += z * capital(k); s.text(k, t, M - a * z, y, z, name='Headline'); y += 74
    s.text(k, '১২', M - 8, 700, 278, name='Day'); s.left(B, 'ফেব্রুয়ারি, শুক্রবার', M, 768, 42, name='Month'); s.lines(R, 'সন্ধ্যা ৬টা থেকে রাত ১০টা\nশিল্পকলা একাডেমি মাঠ\nকুষ্টিয়া। সবার জন্য খোলা', M, 830, 32, 50, name='Place'); phone(s, k); foot(s); return s

def gathering():
    # a mosque in front of the moon
    s = Sheet('gathering', 'ওয়াজ মাহফিল'); k = 'Kolom-Bold'; cx = W / 2; h = W / 2 - M; y1 = 600; s.group = 'Night'
    s.path(f'M{M} {y1}V270C{M} 176 {num(cx-h*.46)} 130 {num(cx)} {M}C{num(cx+h*.46)} 130 {W-M} 176 {W-M} 270V{y1}Z', name='Arch'); s.circle(cx, 370, 204, WHITE, name='Moon'); s.rect(M, y1 - 60, W - 2 * M, 60, name='Ground'); mosque(Pic(s, cx, y1 - 56, .92)); lantern(Pic(s, cx - 290, 318, .86)); lantern(Pic(s, cx + 290, 318, .86))
    for x, y, r in ((-222, 196, 12), (224, 190, 12), (-346, 262, 9), (346, 262, 9), (-96, 124, 8), (104, 120, 8), (-226, 480, 9), (226, 470, 9)): s.path(star(cx + x, y, r), WHITE, name='Star')
    s.group = None; a, b, c, d = box(k, 'ওয়াজ মাহফিল'); z = (W - 2 * M) / (c - a); y = y1 + 50 + z * capital(k); s.text(k, 'ওয়াজ মাহফিল', M - a * z, y, z, name='Headline')
    s.left(k, '১৫ জানুয়ারি, শুক্রবার', M, y + 82, 40, name='Date'); s.left('Kolom-SemiBold', 'বাদ আসর', M, y + 134, 36, name='Time'); s.lines('Kolom-Regular', 'ঈদগাহ মাঠ, নতুন বাজার\nময়মনসিংহ', M, y + 184, 31, 42, name='Place'); x = col(3) + 24
    for i, (l, v) in enumerate((('প্রধান মেহমান', 'মাওলানা নাম পদবি'), ('সভাপতি', 'হাফেজ নাম পদবি'))): s.left('Kolom-Regular', l, x, y + 72 + i * 84, 24, name='Role'); s.left('Kolom-SemiBold', v, x, y + 110 + i * 84, 34, name='Speaker')
    s.left('Kolom-Regular', 'মহিলাদের বসার ব্যবস্থা আছে', x, y + 226, 26, name='Women'); phone(s, k); foot(s); return s

def sale():
    # the price, cut in half
    s = Sheet('sale', 'অর্ধেক দাম'); k = 'Bera-Bold'; y0 = head(s, k, 'অর্ধেক দাম'); cx = W * .5; top, bot = y0 + 56, y0 + 410; s.group = 'Price'; sy = bot + 30; z1 = .9
    s.path(f'M{M} {top}H{num(cx-22)}L{num(cx-46)} {bot}H{M}Z', name='Price'); s.path(f'M{num(cx+22)} {top}H{W-M}V{bot}H{num(cx+46)}Z', name='Price')
    for t, x, w in (('৫০', M, cx - 62 - M), ('%', cx + 62, W - M - cx - 62)): a, b, c, d = box(k, t); z = min((w - 44) / (c - a), 400); s.text(k, t, x + (w - (a + c) * z) / 2, (top + bot) / 2 + (d + b) / 2 * z, z, name='Number', fill=WHITE)
    for f in (False, True):
        q = Pic(s, cx, sy, z1, -9 if f else 9, f)
        for d in ('M-17 26L-9 -318C-6 -334 4 -334 6 -320L22 26Z', 'M20 10L-22 10L-74 136L-40 156Z'): q.b(d, 'Blade', edge=5)
        q.bl(ring(-88, 200, 50, 66), 27, 'Ring')
    s.circle(cx, sy, 8, WHITE, name='Screw'); s.group = None
    s.lines(B, 'সব শীতের\nকাপড়ে', M, 814, 44, 56, name='What'); s.lines(R, '১ থেকে ৭\nজানুয়ারি', M, 928, 32, 42, name='When'); s.lines(B, 'রঙিন\nবস্ত্রালয়', cx + 178, 814, 44, 56, name='Shop'); s.lines(R, 'নিউমার্কেট\nখুলনা', cx + 178, 928, 32, 42, name='Address'); phone(s, k); foot(s); return s

def opening():
    # the shutter goes up
    s = Sheet('opening', 'শুভ উদ্বোধন'); k = 'Uthan-SemiBold'; s.group = 'Shutter'; y = M
    while y < 500: s.rect(M, y, W - 2 * M, 5, name='Slat'); y += 27
    s.rect(M, y, W - 2 * M, 26, name='Bottom bar'); s.rect(W / 2 - 46, y + 26, 92, 12, name='Handle'); s.group = None; t = y + 38
    a, b, c, d = box(k, 'শুভ উদ্বোধন'); z = (W - 2 * M) / (c - a); y = t + 70 + z * capital(k); s.text(k, 'শুভ উদ্বোধন', M - a * z, y, z, name='Headline')
    s.left(B, '১ জানুয়ারি', M, y + 130, 50, name='Date'); s.left(R, 'শুক্রবার, সকাল ১০টা', M, y + 184, 32, name='Time'); s.left(B, 'মায়ের দোয়া স্টোর', col(3), y + 130, 36, name='Shop'); s.lines(R, 'চাল, ডাল, তেল, মসলা\nস্টেশন রোড, সিলেট', col(3), y + 184, 30, 44, name='What'); phone(s, k); foot(s); return s

def lost():
    # the door is still open, and the photo stands in it
    s = Sheet('missing', 'হারানো বিজ্ঞপ্তি'); k = 'Nirob-Bold'; w, h = 318, 424; y1 = 822; s.group = 'Door'; s.rect(M, M, W - 2 * M, y1 - M, name='Dark'); x = W / 2 - w / 2 + 34; doorway(Pic(s, x, y1 - 74, negative=False), w, h)
    s.group = 'Photo'; s.lines(B, 'এখানে ছবি বসান\nসাদাকালো, মুখ বড় করে', x + w / 2, y1 - 74 - h / 2, 25, 40, name='Photo note', anchor=.5); s.group = None; white(s, k, 'হারানো', W / 2 - 345, MATRA - 20, 690)
    s.group = 'Facts'
    for i, (l, v) in enumerate((('নাম', 'নাম পদবি, ৬৫ বছর'), ('শেষ দেখা', '২০ ডিসেম্বর সকাল, গাবতলী'), ('পরনে', 'সাদা পাঞ্জাবি, নীল চাদর'))): s.left(R, l, M, 872 + i * 48, 27, name='Label'); s.left(B, v, col(1) + 26, 872 + i * 48, 36, name='Value')
    s.group = None; phone(s, k); s.text(B, 'দেখলে ফোন করুন', W - M, 872, 28, 1, name='Phone note'); foot(s); return s

def blood():
    # a drop that still needs filling
    s = Sheet('blood', 'রক্ত চাই'); k = 'Britto-SemiBold'; head(s, k, 'রক্ত চাই'); p = pathops.Path(); t = p.getPen(); r = 190; f = r / 160; cx, top = W - M - r - 4, 344; cy = top + 322 * f
    t.moveTo((cx, top)); t.curveTo((cx + 40 * f, top + 90 * f), (cx + r, cy - 110 * f), (cx + r, cy)); t.curveTo((cx + r, cy + .5523 * r), (cx + .5523 * r, cy + r), (cx, cy + r)); t.curveTo((cx - .5523 * r, cy + r), (cx - r, cy + .5523 * r), (cx - r, cy)); t.curveTo((cx - r, cy - 110 * f), (cx - 40 * f, top + 90 * f), (cx, top)); t.closePath()
    full = pathops.Path(); q = full.getPen(); lv = cy + r * .5; q.moveTo((0, lv)); q.lineTo((W, lv)); q.lineTo((W, H)); q.lineTo((0, H)); q.closePath()
    s.group = 'Drop'; s.path(K.dof(p), None, BLACK, 8, 'Drop'); s.path(K.dof(pathops.op(p, full, pathops.PathOp.INTERSECTION)), name='What we have'); s.group = None
    s.text('Dolna-Bold', 'O+', cx, cy + 40, 220, .5, name='Blood group'); s.left(B, 'ও পজিটিভ', M, 560, 50, name='Blood group in Bangla'); s.left(B, '২ ব্যাগ', M, 650, 84, name='How much'); s.left(B, 'আজ রাতের মধ্যে', M, 712, 40, name='When'); s.lines(R, 'ঢাকা মেডিকেল\nকলেজ হাসপাতাল\nওয়ার্ড ২১২, বেড ৮', M, 808, 34, 49, name='Hospital'); phone(s, k); foot(s); return s

def course():
    # the cursor
    s = Sheet('course', 'কম্পিউটার শিখুন'); k = 'Chouko-Regular'; u = 30; Z = '#|##|###|####|#####|######|#######|########|#########|##########|###########|############|#######|###.####|##..####|#....####|.....####|......##'.split('|'); s.group = 'Cursor'; x0, y0 = W - M - 12 * u - 4, 330; p = pathops.Path(); t = p.getPen()
    for j, row in enumerate(Z):
        for i, c in enumerate(row):
            if c == '#': x, y = x0 + i * u, y0 + j * u; t.moveTo((x, y)); t.lineTo((x + u, y)); t.lineTo((x + u, y + u)); t.lineTo((x, y + u)); t.closePath()
    p.simplify(); s.path(K.dof(p), None, BLACK, 8, 'Cursor'); s.group = None
    head(s, k, 'কম্পিউটার শিখুন'); s.lines(R, 'অফিস প্যাকেজ\nগ্রাফিক ডিজাইন\nওয়েব ডিজাইন\nবাংলা ও ইংরেজি টাইপ', M, 372, 36, 56, name='Subject'); s.lines(B, '৩ মাস\n৩,০০০ টাকা', M, 668, 46, 60, name='Terms'); s.lines(R, 'শেষে সনদ দেওয়া হয়\nআইটি ঘর, দ্বিতীয় তলা\nজেলা স্কুল রোড, যশোর', M, 818, 31, 46, name='Address'); phone(s, k); foot(s); return s

def repair():
    # a live wire, coiled to strike
    s = Sheet('electrician', 'বিদ্যুৎ মিস্ত্রি'); k = 'Jontro-Bold'; head(s, k, 'বিদ্যুৎ মিস্ত্রি'); s.group = 'Live wire'; live_wire(Pic(s, W / 2 - 4, 790, .64)); s.group = None
    s.lines(B, 'লাইন, সুইচ, ফ্যান\nএসি, পানির মোটর', M, 838, 35, 44, name='Work'); s.lines(R, 'সকাল ৮টা থেকে রাত ৯টা\nউত্তরা ও টঙ্গী', col(3) + 20, 838, 31, 44, name='Terms'); phone(s, k, 975); foot(s, 990); strips(s, 'বিদ্যুৎ মিস্ত্রি', k=k); return s

def empty():
    # bricks, and the peace of nothing on them
    s = Sheet('empty-wall', 'এই দেয়ালটা ফাঁকা থাক'); k = 'Nirob-Bold'; s.group = 'Bricks'; g = 13; bw, bh = (W - 2 * M - 5 * g) / 6, 46; n = 19; x0, x1 = M + bw, W - M - bw
    for j in range(n):
        for i in range(-1, 6):
            x = M + i * (bw + g) + (bw + g) / 2 * (j % 2); a, b = max(M, x), min(W - M, x + bw); y = M + j * (bh + g)
            if b - a > 20 and not (4 <= j <= n - 5 and b > x0 + 2 and a < x1 - 2): s.rect(a, y, b - a, bh, name='Brick')
    s.group = None; y = M + 4 * (bh + g); m = (y + M + (n - 4) * (bh + g)) / 2; s.lines(k, 'এই দেয়ালটা\nফাঁকা থাক।', W / 2, m - 34, 84, 120, name='Headline', anchor=.5); s.text(B, 'এখানে পোস্টার লাগাবেন না', W / 2, m + 164, 30, .5, name='Request'); return s

def moving():
    # the house itself drives off
    s = Sheet('moving', 'বাসা বদল'); k = 'Doptor-Bold'; head(s, k, 'বাসা বদল'); s.group = 'House'; z = 770 / 732; pictures.moving(Pic(s, (W - 770) / 2 + 34 * z, 872, z)); s.rect(M, 874, W - 2 * M, 9, name='Road'); s.group = None
    s.lines(B, 'প্যাকিং থেকে\nসাজানো পর্যন্ত', M, 932, 38, 48, name='What'); s.lines(R, 'ঢাকার ভেতরে ও বাইরে\nট্রাক, পিকআপ, দক্ষ লোক', col(3), 932, 31, 48, name='Terms'); phone(s, k); foot(s); return s
def cycle():
    # the roadster, with its price on a string
    s = Sheet('cycle', 'সাইকেল বিক্রি'); k = 'Hisab-Bold'; head(s, k, 'সাইকেল বিক্রি'); s.group = 'Cycle'; z = (W - 2 * M) / 772; pictures.cycle(Pic(s, M + 171 * z, 706, z)); s.group = 'Price'; q = Pic(s, M + 200 * z, 330, 1, -7); q.b('M0 0H252L300 34V64L252 98H0Z', 'Tag'); q.w(ring(266, 49, 9)); a, b = q.at(266, 49); s.path(f'M{num(a)} {num(b)}C{num(a+50)} {num(b-6)} {num(a+70)} {num(b+20)} {num(M+171*z+334*z)} {num(706-268*z)}', None, BLACK, 4, 'String'); x, y = q.at(122, 71); s.text(k, '৭,৫০০ ৳', x, y, 58, .5, WHITE, 'Price', turn=-7); s.group = None
    s.lines(B, 'হিরো রোডস্টার\nএক বছর চালানো', M, 936, 38, 48, name='What'); s.lines(R, 'নতুন টায়ার, তালা ও বেল আছে\nস্টেশন রোড, বগুড়া', col(3), 936, 30, 48, name='Terms'); phone(s, k); foot(s); return s
def cricket():
    # bowled
    s = Sheet('cricket', 'ক্রিকেট টুর্নামেন্ট'); k = 'Jontro-Bold'; y = head(s, k, 'ক্রিকেট'); s.group = 'Bowled'; stumps(Pic(s, M + 74, 884, .84)); ball(Pic(s, W - M - 240, 566, 1, 24), 240)
    s.rect(M, 884, W - 2 * M, 9, name='Ground'); s.group = None
    s.left(k, 'টুর্নামেন্ট', M, 954, 62, name='Kind'); s.left(R, '১৬ দল, ৮ ওভার, টেপ টেনিস', M, 1002, 30, name='Format'); s.text(B, '২১ ফেব্রুয়ারি', W - M, 950, 40, 1, name='Date'); s.text(R, 'কলেজ মাঠ, যশোর', W - M, 1002, 30, 1, name='Place'); phone(s, k); foot(s); return s
def fruit():
    # the sticker says it all
    s = Sheet('mango', 'রাজশাহীর আম'); k = 'Chhata-Bold'; head(s, k, 'রাজশাহীর আম'); s.group = 'Mango'; p = Pic(s, W / 2 + 8, 592, .93); mango(p); q = Pic(s, W / 2 - 66, 598, 1, -10); q.w(ring(0, 0, 118, 104), 'Sticker'); q.bl(ring(0, 0, 104, 91), 5, 'Sticker'); s.text(B, 'কেজি', *q.at(0, -32), 34, .5, name='Unit', turn=-10); s.text(k, '৯০', *q.at(0, 40), 84, .5, name='Price', turn=-10); s.text(B, 'টাকা', *q.at(0, 74), 28, .5, name='Unit', turn=-10); s.group = None
    s.lines(B, 'হিমসাগর, ল্যাংড়া\nআম্রপালি', M, 930, 40, 50, name='What'); s.lines(R, 'গাছ থেকে সরাসরি বাসায়\nকমপক্ষে ১০ কেজি', col(3), 930, 31, 50, name='Terms'); phone(s, k); foot(s); return s
def food():
    # three boxes and what is in them
    s = Sheet('home-food', 'ঘরের খাবার'); k = 'Kolom-Bold'; head(s, k, 'ঘরের খাবার'); s.group = 'Tiffin'; cx = W - M - 214; tiffin(Pic(s, cx, 930, .98), ('ভাত', 'মাছ', 'ডাল'), k)
    s.group = None; s.left(R, 'এক বেলা', M, 386, 30, name='Label'); s.left(k, '৮০', M, 494, 150, name='Price'); s.left(B, 'টাকা', M, 548, 42, name='Unit'); s.lines(R, 'দুপুর ও রাত\nমাসিক প্যাকেজ আছে\nছাত্র ও চাকরিজীবীদের\nজন্য', M, 640, 32, 48, name='Terms'); s.lines(B, 'ফার্মগেট\nতেজতুরী বাজার', M, 880, 36, 48, name='Area'); phone(s, k); foot(s); return s
def lostcat():
    # she is looking at you
    s = Sheet('lost-cat', 'বিড়াল হারিয়েছে'); k = 'Britto-Bold'; head(s, k, 'বিড়াল হারিয়েছে'); s.group = 'Cat'; cx = W - M - 312; p = Pic(s, cx, 932, 1); cat(p); s.text(k, 'মিনি', cx, 836, 92, .5, name='Name', fill=WHITE); s.group = None
    s.lines(B, 'কালো রং\nচোখ হলুদ\nগলায় ঘণ্টি', M, 420, 38, 54, name='Looks'); s.left(R, 'শেষ দেখা', M, 612, 24, name='Label'); s.lines(B, '২০ ডিসেম্বর\nলেক রোড\nধানমন্ডি', M, 656, 34, 48, name='Seen'); s.left(R, 'পুরস্কার', M, 836, 24, name='Label'); s.left(k, '২,০০০ ৳', M, 890, 50, name='Reward'); phone(s, k); foot(s); return s
def barber():
    # tear off a strip and he gets a shave
    s = Sheet('barber', 'চুল দাড়ি'); k = 'Bera-Bold'; h = 172; top = H - h; head(s, k, 'চুল দাড়ি'); s.group = 'Head'; shaved(s, W / 2, 474, W - 2 * M, top); s.group = 'Strips'; n = 9; g = 12; w = (W - 2 * M - (n - 1) * g) / n; kk, t = number(k); a, b, c, d = box(kk, t); z = (h - 48) / (c - a)
    for i in range(n): x = M + (w + g) * i; s.path(f'M{num(x)} {top-1}H{num(x+w)}V{H-34}L{num(x+w/2)} {H-14}L{num(x)} {H-34}Z', name='Lock of beard'); s.text(kk, t, x + w / 2 + z * .33, H - 34 + a * z, z, turn=-90, name='Strip number', fill=WHITE)
    s.group = None; phone(s, k, 966, x=M + 26, w=W - 2 * M - 52, fill=WHITE); s.group = 'Foot'
    for t, x in (('প্রকাশক, স্থান', 0), ('মুদ্রণ, স্থান', 1), ('তুলে নেব', 2)): x = M + 26 + x * (W - 2 * M - 52) / 3; ww = s.text(B, t, x, 1002, 18, name=t, fill=WHITE); s.line(x + ww + 8, 1004, x + (W - 2 * M - 52) / 3 - 12, 1004, 1.6, 'Write here', stroke=WHITE)
    s.group = None; s.lines(B, 'চুল ১০০ ৳\nদাড়ি ৬০ ৳', M, 420, 34, 48, name='Price'); s.lines(R, 'সকাল ৯টা\nরাত ১০টা', W - M, 420, 32, 48, anchor=1, name='Hours'); s.lines(R, 'মডার্ন\nসেলুন', M, 620, 32, 44, name='Shop'); return s
def phonefix():
    # it will live
    s = Sheet('phone-repair', 'মোবাইল সারাই'); k = 'Uthan-Bold'; head(s, k, 'মোবাইল সারাই'); s.group = 'Phone in plaster'; phone_hurt(Pic(s, W - M - 226, 610, .92, 8)); s.group = None
    s.lines(B, 'ডিসপ্লে\nব্যাটারি\nচার্জিং পোর্ট\nপানিতে পড়া', M, 400, 42, 62, name='Work'); s.left(k, '১ ঘণ্টায়', M, 740, 62, name='Speed'); s.lines(R, 'রহমান টেলিকম\nবসুন্ধরা মার্কেট, দোকান ২১\nকুমিল্লা', M, 810, 31, 46, name='Address'); phone(s, k); foot(s); return s
def tailor():
    # the machine every street knows by its sound
    s = Sheet('tailor', 'দর্জির দোকান'); k = 'Minar-Medium'; head(s, k, 'দর্জির দোকান'); s.group = 'Sewing machine'; z = (W - 2 * M) / 752; sewing(Pic(s, M + 332 * z, 868, z * .98)); s.rect(M, 874, W - 2 * M, 9, name='Table'); s.group = None
    s.lines(B, 'পাঞ্জাবি, ব্লাউজ\nসালোয়ার কামিজ', M, 934, 38, 50, name='Work'); s.lines(R, 'তিন দিনে ডেলিভারি\nবড় বাজার, দিনাজপুর', col(3) + 30, 934, 31, 50, name='Terms'); phone(s, 'Nirob-Bold'); foot(s); return s
def dengue():
    # know who you are dealing with
    s = Sheet('dengue', 'জমা পানি ফেলুন'); k = 'Nirob-Bold'; head(s, k, 'জমা পানি ফেলুন'); s.group = 'Mosquito'; s.rect(M, 330, W - 2 * M, 520, name='Black'); mosquito(Pic(s, W / 2, 578, .75, 16, negative=True)); s.group = None
    s.left(B, 'তিন দিনে একবার', M, 930, 40, name='When'); s.lines(R, 'টব, টায়ার, বালতি\nছাদ ও এসির নিচে দেখুন', M, 976, 29, 40, name='Where') if 0 else s.left(R, 'টব, টায়ার, বালতি, ছাদ, এসি', M, 982, 30, name='Where'); s.text(B, 'জ্বর হলে ডাক্তার দেখান', W - M, 930, 32, 1, name='Fever'); s.text(R, 'ওয়ার্ড অফিস', W - M, 982, 30, 1, name='Office'); phone(s, k); foot(s); return s
def gate():
    # it knows it should not be here
    s = Sheet('keep-clear', 'গেট খালি রাখুন'); k = 'Doptor-Bold'; head(s, k, 'গেট খালি রাখুন'); s.group = 'Car'; z = (W - 2 * M) / 640; car(Pic(s, W / 2, 880, z), k, 'সরে যাচ্ছি'); s.rect(M, 880, W - 2 * M, 9, name='Road'); s.group = None
    s.left(B, 'এখানে গাড়ি রাখবেন না', M, 944, 42, name='What'); s.left(R, 'গাড়ি বের হয়। দরকার হলে ফোন করুন', M, 996, 30, name='Why'); phone(s, k); foot(s); return s
def winter():
    # a jumper, in a face made of stitches
    s = Sheet('winter-clothes', 'শীতের কাপড় দিন'); k = 'Chouko-Regular'; head(s, k, 'শীতের কাপড় দিন'); s.group = 'Jumper'; sweater(Pic(s, W / 2, 588, .98)); s.group = None
    s.lines(B, 'সোয়েটার, কম্বল\nশাল, মোজা', M, 934, 40, 52, name='What'); s.lines(R, 'ধোয়া ও ভালো থাকলেই চলবে\n১৫ জানুয়ারি পর্যন্ত, পাড়ার ক্লাবে', col(3) - 20, 934, 28, 52, name='Terms'); phone(s, 'Nirob-Bold'); foot(s); return s
def clinic():
    # say aa
    s = Sheet('medical-camp', 'ফ্রি চিকিৎসা'); k = 'Hisab-Bold'; head(s, k, 'ফ্রি চিকিৎসা'); s.group = 'Mouth'; z = (W - 2 * M) / 720; mouth(Pic(s, W / 2, 548, z * .95), k); s.group = None
    s.left(k, '৮ জানুয়ারি, শুক্রবার', M, 890, 48, name='Date'); s.lines(R, 'সকাল ৯টা থেকে ২টা\nসরকারি প্রাথমিক বিদ্যালয়, শ্রীমঙ্গল', M, 940, 30, 44, name='Place'); s.text(B, 'চোখ, দাঁত, রক্তচাপ', W - M, 890, 32, 1, name='What'); phone(s, k); foot(s); return s
def plants():
    # a leaf bigger than the pot
    s = Sheet('plants', 'গাছের চারা'); k = 'Chhata-Bold'; head(s, k, 'গাছের চারা'); s.group = 'Plant'; cx, y = W / 2, 700
    for x, yy, t, l, w in ((-10, 0, -58, 300, 104), (10, 0, 58, 300, 104), (-6, -14, -28, 360, 112), (8, -14, 30, 350, 112), (0, -10, 1, 390, 122)): leaf(Pic(s, cx + x, y + yy, 1, t), l, w)
    q = Pic(s, cx, y); q.b('M-170 -14H170V40H-170Z', 'Pot', edge=8); q.b('M-150 50H150L116 190H-116Z', 'Pot'); s.text(k, '৩০ ৳', cx, y + 146, 70, .5, name='Price', fill=WHITE); s.group = None
    s.lines(B, 'ফল, ফুল, ঔষধি\nছাদ বাগানের টব', M, 940, 38, 50, name='What'); s.lines(R, 'সবুজ নার্সারি\nকলেজ গেট, ময়মনসিংহ', col(3) + 30, 940, 31, 50, name='Address'); phone(s, k); foot(s); return s
def cattle():
    # looks you in the eye before the price
    s = Sheet('cattle', 'গরু বিক্রি হবে'); k = 'Dalan-Black'; head(s, k, 'গরু বিক্রি হবে'); s.group = 'Bull'; bull(Pic(s, W / 2, 628, 1.04)); s.group = None
    s.lines(B, 'দেশি ষাঁড়\nদুই দাঁত, ১৮০ কেজি', M, 932, 38, 50, name='What'); s.lines(R, 'খামারে এসে দেখুন\nশাহজাদপুর, সিরাজগঞ্জ', col(3) + 30, 932, 31, 50, name='Address'); phone(s, k); foot(s); return s

def copies():
    # someone always copies a hand
    s = Sheet('photocopy', 'ফটোকপি'); k = 'Janala-Bold'; head(s, k, 'ফটোকপি'); s.group = 'Hand'; y = 372; s.rect(M, y, W - 2 * M, 500, name='Glass'); hand(Pic(s, W / 2 - 10, y + 500, .96, 0)); s.group = None
    s.text(k, '৩ ৳', M, 936, 62, name='Price'); s.left(R, 'প্রতি পাতা', M, 980, 30, name='Unit'); s.lines(R, 'প্রিন্ট, স্ক্যান, বাঁধাই\nকলেজ গেটের পাশে', col(3), 932, 32, 48, name='Work'); phone(s, k); foot(s); return s

def tea():
    # it pours itself
    s = Sheet('tea', 'চায়ের দোকান'); k = 'Bera-Bold'; head(s, k, 'চায়ের দোকান'); s.group = 'Kettle'; q = Pic(s, W / 2 + 116, 670, .92, -18); kettle(q, k); x, y = q.at(-372, -218); gx = x - 6; s.path(f'M{num(x)} {num(y)}C{num(x-8)} {num(y+80)} {num(gx)} {num(y+150)} {num(gx)} 800', None, BLACK, 15, 'Tea', cap='round')
    g = Pic(s, gx, 878); g.b('M-56 -96H56L46 -4H-46Z', 'Tea'); g.bl('M-70 -146L-54 0H54L70 -146', 11, 'Glass'); s.group = None
    s.lines(B, 'দুধ চা ১৫ ৳\nআদা চা ১০ ৳', M, 930, 38, 48, name='Price'); s.lines(R, 'ভোর ৬টা থেকে রাত ১১টা\nস্টেশন রোড, টঙ্গী', col(3), 930, 31, 48, name='Terms'); phone(s, k); foot(s); return s
def hilsa():
    # a whole one
    s = Sheet('fish', 'পদ্মার ইলিশ'); k = 'Dalan-Black'; head(s, k, 'পদ্মার ইলিশ'); s.group = 'Hilsa'; z = (W - 2 * M) / 790; fish(Pic(s, W / 2 - 16, 560, z * .95, -10)); s.group = None
    s.left(k, '১,৬০০ ৳', M, 842, 76, name='Price'); s.left(R, 'কেজি, আজকের দর', M, 892, 31, name='Unit'); s.lines(R, 'চাঁদপুর ঘাট থেকে সকালে আসে\nকেটে, পরিষ্কার করে দিই\nকারওয়ান বাজার, দোকান ৭', M, 940, 0, 0) if 0 else s.lines(R, 'ঘাট থেকে সকালে আসে\nকেটে পরিষ্কার করে দিই\nনতুন বাজার, দোকান ৭', col(3), 836, 32, 48, name='Terms'); s.left(B, 'বাসায় পৌঁছে দিই', M, 976, 38, name='Delivery'); phone(s, k); foot(s); return s
def internet():
    # the pole outside every window
    s = Sheet('internet', 'ইন্টারনেট লাইন'); k = 'Uthan-Bold'; head(s, k, 'ইন্টারনেট লাইন'); s.group = 'Pole'; x = W * .56; pole(s, x, 330, 880)
    for cx, cy, z, f in ((M + 84, 420, .82, False), (M + 200, 446, .82, True), (W - M - 72, 416, .82, True)): crow(Pic(s, cx, cy, z, 0, f))
    s.group = None; s.lines(B, '২০ এমবিপিএস\n৫০০ টাকা', M, 776, 42, 56, name='Price'); s.lines(R, 'নতুন লাইন ফ্রি', M, 876, 30, 44, name='Offer'); s.lines(B, 'শ্যামলী, আদাবর\nমোহাম্মদপুর', M, 942, 36, 48, name='Area'); s.lines(R, 'সমস্যা হলে একই দিনে\nরাত ১২টা পর্যন্ত ফোন ধরি', col(3), 942, 30, 48, name='Terms'); phone(s, k); foot(s); return s
def quran():
    # light over an open book
    s = Sheet('quran', 'কোরআন শিক্ষা'); k = 'Khagra-Regular'; head(s, k, 'কোরআন শিক্ষা'); s.group = 'Open book'; rehal(Pic(s, W / 2, 866, .8)); s.group = None
    s.left(B, 'শিশু ও বড়দের আলাদা ব্যাচ', M, 926, 36, name='Who'); s.left(R, 'আসরের পর, সপ্তাহে পাঁচ দিন', M, 974, 30, name='When'); s.text(B, 'হাফেজ নাম পদবি', W - M, 926, 32, 1, name='Teacher'); s.text(R, 'বড় মসজিদ, পাবনা', W - M, 974, 30, 1, name='Place'); phone(s, B); foot(s); return s
def relief():
    # the roof is still there
    s = Sheet('flood-relief', 'বন্যার্তদের পাশে'); k = 'Nirob-Bold'; head(s, k, 'বন্যার্তদের পাশে'); s.group = 'Flood'; flood(s, M, W - M, 672, 880); s.group = None
    s.lines(B, 'চাল, ডাল, স্যালাইন\nশুকনো খাবার, কাপড়', M, 938, 37, 50, name='What'); s.lines(R, 'জমা দিন রাত ৯টা পর্যন্ত\nকলেজ ছাত্রাবাস, সিলেট', col(3) + 20, 938, 30, 50, name='Where'); phone(s, k); foot(s); return s
def land():
    # cut out like a piece of cake
    s = Sheet('land', 'জমি বিক্রি'); k = 'Janala-Bold'; head(s, k, 'জমি বিক্রি'); s.group = 'Land'; plot(Pic(s, W / 2, 576, .92), k, '৫ কাঠা'); s.group = None
    s.lines(B, 'কাঠা ১২ লাখ টাকা\nদক্ষিণমুখী', M, 934, 38, 50, name='Price'); s.lines(R, '২০ ফুট রাস্তা, কাগজপত্র আছে\nব্যাংক কলোনি, সাভার', col(3), 934, 30, 50, name='Terms'); phone(s, k); foot(s); return s
def plumber():
    # that explains the water
    s = Sheet('plumber', 'পানির মিস্ত্রি'); k = 'Britto-Bold'; head(s, k, 'পানির মিস্ত্রি'); s.group = 'Pipe'; knot(Pic(s, W / 2 - 16, 570, .932)); s.group = None
    s.lines(B, 'কল, পাইপ, মোটর\nগিজার, কমোড', M, 850, 42, 56, name='Work'); s.left(R, 'ট্যাংক পরিষ্কারও করি', M, 966, 32, name='Tank'); s.lines(R, 'এক ঘণ্টায় আসি\nশুক্রবারও খোলা\nখালিশপুর, খুলনা', col(3) + 20, 850, 32, 58, name='Terms'); phone(s, k); foot(s); return s
def gas():
    # already on its way
    s = Sheet('gas', 'গ্যাস সিলিন্ডার'); k = 'Hisab-Bold'; head(s, k, 'গ্যাস সিলিন্ডার'); s.group = 'Cylinder'; cylinder(Pic(s, W / 2 + 60, 876, .86), k); s.rect(M, 880, W - 2 * M, 9, name='Road'); s.group = None
    s.left(k, '৩০ মিনিটে বাসায়', M, 946, 46, name='Speed'); s.left(R, '১২ কেজি ও ৩৫ কেজি, সব ব্র্যান্ড', M, 994, 30, name='What'); s.text(B, 'রামপুরা, বনশ্রী', W - M, 946, 32, 1, name='Area'); s.text(R, 'রাত ১১টা পর্যন্ত', W - M, 994, 30, 1, name='Hours'); phone(s, k); foot(s); return s
def kazi():
    # sign here
    s = Sheet('kazi-office', 'কাজী অফিস'); k = 'Kolom-Bold'; head(s, k, 'কাজী অফিস'); s.group = 'Pen'; nib(Pic(s, M + 236, 846, .86, 34)); s.path(f'M{M+236} 846C{M+150} 850 {M+96} 838 {M+30} 852', None, BLACK, 5, 'Ink', cap='round') if 0 else None; s.path(f'M{M+236} 846C{M+300} 790 {M+330} 880 {M+390} 830S{M+470} 872 {M+540} 826S{M+650} 852 {W-M} 838', None, BLACK, 7, 'Signature', cap='round'); s.group = None
    s.lines(B, 'বিয়ে নিবন্ধন\nকাবিননামার নকল', M, 916, 40, 52, name='Work') if 0 else s.lines(B, 'বিয়ে নিবন্ধন\nকাবিননামার নকল', M, 922, 38, 50, name='Work'); s.lines(R, 'কাজী নাম পদবি, নিবন্ধন ০০০০\nথানা রোড, নরসিংদী', col(3), 922, 30, 50, name='Address'); phone(s, k); foot(s); return s
def driving():
    # your seat
    s = Sheet('driving', 'ড্রাইভিং শিখুন'); k = 'Doptor-Bold'; head(s, k, 'ড্রাইভিং শিখুন'); s.group = 'Cabin'; cabin(s, M, 306, W - 2 * M, 560); s.group = None
    s.lines(B, '৩০ দিনের কোর্স\n৬,০০০ টাকা', M, 924, 40, 52, name='Terms'); s.lines(R, 'মেয়েদের জন্য নারী প্রশিক্ষক\nমিরপুর ১, মাজার রোড', col(3), 924, 30, 52, name='Address'); phone(s, k); foot(s); return s
def cooling():
    # home at last
    s = Sheet('ac-repair', 'এসি সারাই'); k = 'Nirob-Bold'; head(s, k, 'এসি সারাই'); s.group = 'Cold room'; x = W - M - 262; cooler(Pic(s, x, 330, .93)); penguin(Pic(s, x, 960, .94)); s.group = None
    s.lines(B, 'এসি, ফ্রিজ\nওয়াশিং মেশিন', M, 640, 36, 52, name='Work') if 0 else s.lines(B, 'এসি\nফ্রিজ\nওয়াশিং\nমেশিন', M, 400, 42, 60, name='Work'); s.lines(R, 'গ্যাস ভরা\nপরিষ্কার\nনতুন লাগানো', M, 676, 32, 48, name='Service'); s.lines(B, 'হালিশহর\nচট্টগ্রাম', M, 872, 36, 48, name='Area'); phone(s, k); foot(s); return s
def condolence():
    # one stem, and quiet
    s = Sheet('condolence', 'শোক সংবাদ'); k = 'Nodi-Regular'; s.group = 'Flower'; s.rect(M, M, W - 2 * M, 620, name='Black'); tuberose(Pic(s, W - M - 214, 624, .92, 9)); s.group = None
    s.lines(k, 'শোক\nসংবাদ', M + 44, 190, 116, 142, name='Headline', fill=WHITE); s.left(B, 'নাম পদবি', M + 46, 540, 48, name='Name', fill=WHITE); s.left(R, '১৯৫২ থেকে ২০২৬', M + 46, 596, 34, name='Years', fill=WHITE)
    s.left(R, 'জানাজা', M, 744, 30, name='Label'); s.left(B, 'আজ বাদ জোহর', M, 802, 54, name='When'); s.left(R, 'বায়তুল আমান মসজিদ, ফেনী', M, 856, 36, name='Where'); s.lines(R, 'পরিবারের পক্ষ থেকে\nসবার দোয়া চাই', M, 962, 0, 0) if 0 else s.lines(R, 'পরিবারের পক্ষ থেকে\nসবার কাছে দোয়া চাই', M, 930, 32, 46, name='Family'); phone(s, k, y=1088, w=460); foot(s); return s
def ambulance_():
    # it does not stop to look
    s = Sheet('ambulance', 'অ্যাম্বুলেন্স'); k = 'Nirob-Bold'; head(s, k, 'অ্যাম্বুলেন্স'); s.group = 'Ambulance'; ambulance(Pic(s, W / 2 + 24, 850, .94), k); s.rect(M, 852, W - 2 * M, 9, name='Road'); s.group = None
    s.lines(B, 'এসি, আইসিইউ\nফ্রিজার ভ্যান', M, 920, 42, 54, name='What'); s.lines(R, 'ঢাকা থেকে সব জেলায়\nডাকলেই রওনা', col(3) + 30, 920, 32, 54, name='Terms'); phone(s, k); foot(s); return s
def pest():
    # life size, more or less
    s = Sheet('pest-control', 'তেলাপোকা শেষ'); k = 'Minar-Medium'; head(s, k, 'তেলাপোকা শেষ'); s.group = 'Cockroach'; roach(Pic(s, W / 2 + 6, 592, .74, 24)); s.group = None
    s.lines(B, 'ছারপোকা, উইপোকা\nমশা, ইঁদুর', M, 934, 38, 50, name='What'); s.lines(R, 'তিন মাসের গ্যারান্টি\nশিশু ঘরে থাকলে আগে বলুন', col(3) + 20, 934, 30, 50, name='Terms'); phone(s, 'Nirob-Bold'); foot(s); return s
def english():
    # it only repeats what it hears
    s = Sheet('spoken-english', 'ইংরেজি বলুন'); k = 'Chhata-Bold'; head(s, k, 'ইংরেজি বলুন'); s.group = 'Parrot'; parrot(Pic(s, W - M - 214, 690, .84)); s.group = 'Words'
    for i, l in enumerate(('How', 'are', 'you?')): s.text('Dolna-Bold', l, M, 420 + i * 84, 86, name='Words')
    s.group = None; s.lines(B, 'তিন মাসে\nকথা বলার সাহস', M, 726, 40, 54, name='Terms'); s.lines(R, 'ব্যাচে ৮ জন\n২,৫০০ টাকা মাসে\nঝাউতলা, কুমিল্লা', M, 850, 32, 48, name='Address'); phone(s, B); foot(s); return s
def mehndi():
    # drawn by hand
    s = Sheet('mehndi', 'মেহেদি'); k = 'Kolom-Bold'; head(s, k, 'মেহেদি'); s.group = 'Hand'; hennaed(Pic(s, W - M - 322, 946, 1.08)); s.group = None
    s.lines(B, 'ঈদ\nবিয়ে\nগায়ে হলুদ', M, 480, 44, 62, name='When'); s.left(R, 'এক হাত', M, 700, 28, name='Label'); s.left(k, '২০০ ৳', M, 762, 62, name='Price'); s.lines(R, 'বাসায় গিয়ে\nদিয়ে আসি', M, 830, 32, 46, name='Terms'); s.left(B, 'উপশহর, সিলেট', M, 960, 30, name='Area'); phone(s, k); foot(s); return s
ALL = [roommate, course, job, tutor, lostcat, barber, internet, tolet, quran, admission, repair, lost, moving, blood, opening, chamber, clinic, cycle, gas, plumber, cooling, kazi, tailor, food, tea, ambulance_, land, driving, event, cricket, batch, english, sale, gathering, dengue, phonefix, copies, hilsa, pest, mehndi, gate, plants, fruit, condolence, relief, winter, cattle, empty]
