"""The same wall twice, for the Posters page: what it looks like now, and with these templates.
The notices on the first wall are invented. They repeat the habits, not anyone's poster."""
import random
from sheet import *
WALL_W, WALL_H, PW, PH = 1296, 620, 236, 334
GREY = ('#FFFFFF', '#F4F4F1', '#E9E9E5', '#FFFFFF')
FACES = ['Janala-Bold', 'Dalan-Black', 'Bera-Bold', 'Kolom-Bold', 'Jontro-Bold', 'Chhata-Bold', 'Puthi-Regular', 'Uthan-Bold', 'Dheu-Regular', 'Nolok-Regular', 'Minar-Medium', 'Britto-Bold']
HEADS = ['ভর্তি চলছে', 'সুবর্ণ সুযোগ', 'বিশাল মূল্যছাড়', 'জরুরি বিজ্ঞপ্তি', 'আর নয় চিন্তা', 'সীমিত সময়', 'আজই আসুন', 'নিয়োগ চলছে', 'টু-লেট', 'গ্যারান্টি সহ']
LINES = ['১০০% নিশ্চয়তা', 'অভিজ্ঞ শিক্ষক দ্বারা', 'যোগাযোগ করুন', 'মাত্র ৭ দিনে', 'বিফলে মূল্য ফেরত', 'আসন সীমিত', 'সকল বিষয়ে', 'বিশেষ ছাড়', 'শর্ত প্রযোজ্য', 'প্রথম থেকে দ্বাদশ', 'বাসায় গিয়ে সেবা', 'দেশের সেরা', 'সরাসরি যোগাযোগ', 'ঠিকানা: মেইন রোড', 'সকাল ৮টা থেকে রাত ১০টা']
def burst_(x, y, r, n=14): return 'M' + 'L'.join(f'{num(x+(r if i%2 else r*.74)*math.cos(math.pi*i/n))} {num(y+(r if i%2 else r*.74)*math.sin(math.pi*i/n))}' for i in range(2 * n)) + 'Z'
def crowded(rnd):
    """everything at once: frames in frames, a face per line, a star in the corner and the number three times"""
    s = Sheet('crowded', 'crowded', PW, PH); s.rect(0, 0, PW, PH, rnd.choice(GREY)); kind = rnd.randrange(4)
    if kind != 2: s.frame(5, 5, PW - 10, PH - 10, rnd.choice((2, 4, 6))); s.frame(12, 12, PW - 24, PH - 24, 1)
    y = 20; h = rnd.choice(HEADS); k = rnd.choice(FACES[:6]); a, b, c, d = box(k, h); z = min((PW - 40) / (c - a), 62); bar = kind in (0, 3)
    if bar: s.rect(14, y - 2, PW - 28, z * 1.15, name='Bar')
    s.text(k, h, PW / 2, y + z * .92, z, .5, WHITE if bar else BLACK); y += z * 1.32
    while y < PH - 84:
        t = rnd.choice(LINES); k = rnd.choice(FACES); a, b, c, d = box(k, t); z = min((PW - 34 - rnd.choice((0, 0, 40))) / (c - a), rnd.choice((17, 21, 26, 34))); inv = rnd.random() < .22
        if inv: s.rect(16, y, PW - 32, z * 1.25, name='Bar')
        s.text(k, t, PW / 2 + rnd.choice((0, 0, -8, 8)), y + z * .98, z, .5, WHITE if inv else BLACK); y += z * 1.28
        if rnd.random() < .3: s.line(18, y, PW - 18, y, rnd.choice((1, 2)), dash=rnd.choice((None, '4 3'))); y += 4
    if kind in (1, 3): bx, by, br = rnd.choice((44, PW - 44)), rnd.randrange(130, 230), 34; s.path(burst_(bx, by, br), BLACK); s.text('Dalan-Black', rnd.choice(('ফ্রি', '৫০%', 'নতুন')), bx, by + 7, 20, .5, WHITE)
    for i in range(rnd.choice((2, 3))): s.fit(rnd.choice(('Nirob-Bold', 'Bera-Bold', 'Dalan-Black')), '০১৭' + rnd.choice('১৩৫৭৯') + '০ ০০০০০০', 20, PH - 66 + i * 25, PW - 40)
    return s
def place(s, x, y, turn, w=PW, h=PH, shade=True, ident=''):
    """a sheet on the wall"""
    z = w / s.w; o = [f'<g transform="translate({num(x)} {num(y)}) rotate({turn:.2f}) scale({z:.4f})">']
    if shade: o.append(f'<path d="M{num(3/z)} {num(4/z)}h{s.w}v{s.h}h-{s.w}Z" fill="#141617" fill-opacity=".16"/>')
    for i in s.items:
        if i['kind'] == 'text': t = f' transform="rotate({i["turn"]} {num(i["x"])} {num(i["y"])})"' if i['turn'] else ''; o.append(f'<path d="{s._glyphs(i, 1)}" fill="{i["fill"]}"{t}/>')
        else:
            k = f' stroke="{i["stroke"]}" stroke-width="{num(i["sw"])}"' + (f' stroke-dasharray="{i["dash"]}"' if i['dash'] else '') + (f' stroke-linecap="{i["cap"]}"' if i['cap'] != 'butt' else '') + (f' stroke-linejoin="{i["join"]}"' if i['join'] != 'miter' else '') if i['stroke'] else ''
            o.append(f'<path d="{i["d"]}" fill="{i["fill"] or "none"}"{k}/>')
    return ''.join(o) + '</g>'
def save(out, P):
    os.makedirs(os.path.join(out, 'wall'), exist_ok=True)
    for n, t in (('before', now()), ('after', then(P))): open(os.path.join(out, 'wall', n + '.svg'), 'wb').write(t.encode())
def wall(inside, title):
    """bare plaster with a skirting, the same both times"""
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{WALL_W}" height="{WALL_H}" viewBox="0 0 {WALL_W} {WALL_H}"><title>{title}</title><path d="M0 0H{WALL_W}V{WALL_H}H0Z" fill="#D9DCDB"/><path d="M0 566H{WALL_W}V{WALL_H}H0Z" fill="#C4C8C7"/>' + inside + '</svg>\n'
def now():
    rnd = random.Random(23); o = ''; spots = [(x, y) for y in (-60, 90, 232) for x in range(-90, 1290, 186)]; rnd.shuffle(spots)
    for x, y in spots: z = rnd.choice((.8, .92, 1, 1, 1.12)); o += place(crowded(rnd), x + rnd.randrange(-30, 30), y + rnd.randrange(-26, 26), rnd.uniform(-7, 7), PW * z)
    return wall(o, 'A wall today: notices over notices')
def then(P):
    pick = [P.tutor, P.tolet, P.internet, P.quran, P.lostcat]; w, g = 226, 28; h = w * 1191 / 842; x0 = (WALL_W - 5 * w - 4 * g) / 2; o = ''
    for i, f in enumerate(pick): s = f(); s.items.insert(0, dict(group=None, kind='path', d=f'M0 0H{W}V{H}H0Z', fill=WHITE, stroke=None, sw=0, name='Paper', dash=None, cap='butt', join='miter')); o += place(s, x0 + i * (w + g), 118, 0, w)
    return wall(o, 'The same wall with five of these posters')
