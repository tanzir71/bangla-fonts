"""python posters/make.py [folder]   writes every poster as SVG and PDF, and the previews and posters.json for the site.
Four rounds: A3 and 18 x 23 inch paper, each with Bangla and with English digits in the phone number.
It stops with a message if a poster breaks one of the rules at the top of posters.py."""
import json, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
INFO = [  # slug, kind, English name, what it is for, the idea
    ('roommate', 'Home', 'Roommate wanted', 'Sublet, seat or roommate', 'One toothbrush is in the glass. The other is still to come.'),
    ('course', 'Learning', 'Skills course', 'Computer, language and trade courses', 'The cursor, large enough to step on.'),
    ('job', 'Notices', 'Job', 'Shops, offices and factories', 'A full team with one empty place.'),
    ('tutor', 'Learning', 'Tutor', 'Home tuition, with strips to tear off', 'A page from a school exercise book.'),
    ('lost-cat', 'Notices', 'Lost cat', 'Lost pets', 'She looks at you, so you look for her.'),
    ('barber', 'Services', 'Barber', 'Salons, with strips to tear off', 'Tear off a number and he gets a shave.'),
    ('internet', 'Services', 'Internet line', 'Broadband and cable lines', 'The pole outside every window.'),
    ('to-let', 'Home', 'To let', 'A flat or a room for rent', 'Every window has someone in it, except one.'),
    ('quran', 'Learning', 'Quran lessons', 'Lessons at the mosque or at home', 'Light over an open book.'),
    ('admission', 'Learning', 'Admission open', 'Coaching centres and schools', 'Each class is a step.'),
    ('electrician', 'Services', 'Electrician', 'Home repairs, with strips to tear off', 'A live wire, coiled to strike.'),
    ('missing', 'Notices', 'Missing person', 'A photo, a name and a number', 'The door is still open. The photo stands in the light.'),
    ('moving', 'Services', 'House moving', 'Movers and packers', 'The house drives itself, with the cat on board.'),
    ('blood', 'Health', 'Blood needed', 'An urgent request', 'A drop that still needs filling.'),
    ('opening', 'Shops', 'Shop opening', 'A new shop or branch', 'The shutter goes up.'),
    ('chamber-hours', 'Health', 'Doctor’s hours', 'For the chamber door only', 'The week, with the open hours filled in.'),
    ('medical-camp', 'Health', 'Free medical camp', 'Health camps and dentists’ visits', 'Say aa. The letter is already in the mouth.'),
    ('cycle', 'Shops', 'Used cycle', 'Anything second-hand', 'The old roadster, with its price on a string.'),
    ('gas', 'Services', 'Gas cylinder', 'Cylinder delivery', 'It is already on its way.'),
    ('plumber', 'Services', 'Plumber', 'Pipes, pumps and tanks', 'That explains the water.'),
    ('ac-repair', 'Services', 'AC and fridge repair', 'Cooling, fridges and washing machines', 'A penguin, home at last.'),
    ('kazi-office', 'Services', 'Kazi office', 'Marriage registration', 'The pen that signs has a heart in it.'),
    ('tailor', 'Services', 'Tailor', 'Tailors and boutiques', 'The machine every street knows by its sound.'),
    ('home-food', 'Shops', 'Home-cooked food', 'Tiffin services and messes', 'Three boxes, and what is in them.'),
    ('tea', 'Shops', 'Tea stall', 'Tea stalls and small cafes', 'It pours itself.'),
    ('ambulance', 'Health', 'Ambulance', 'Day and night transport', 'It leans into the road.'),
    ('land', 'Home', 'Land for sale', 'Plots and houses', 'Cut out like a piece of cake.'),
    ('driving', 'Learning', 'Driving school', 'Driving lessons', 'Your seat.'),
    ('event', 'Events', 'Concert', 'Music, theatre and talks', 'An ektara, and the sound under it.'),
    ('cricket', 'Events', 'Cricket tournament', 'Local sport', 'Bowled.'),
    ('batch', 'Learning', 'Group classes', 'Teachers with their own batch, with strips to tear off', 'The blackboard is the poster.'),
    ('spoken-english', 'Learning', 'Spoken English', 'Language classes', 'A parrot, because it starts with repeating.'),
    ('sale', 'Shops', 'Sale', 'A shop offer', 'The price, cut in half.'),
    ('gathering', 'Events', 'Mahfil', 'Religious gatherings', 'A mosque in front of the moon.'),
    ('dengue', 'Health', 'Dengue warning', 'Wards, schools and buildings', 'Know who you are dealing with.'),
    ('phone-repair', 'Services', 'Phone repair', 'Repair shops', 'Two plasters. It will live.'),
    ('photocopy', 'Services', 'Photocopy shop', 'Print, copy and scan shops', 'Someone always copies a hand.'),
    ('fish', 'Shops', 'Hilsa', 'Fish markets and home delivery', 'A whole one.'),
    ('pest-control', 'Services', 'Pest control', 'Cockroaches, bedbugs, termites and rats', 'Larger than life, so nobody walks past.'),
    ('mehndi', 'Services', 'Mehndi', 'Eid, weddings and holud', 'A hand, and the vine drawn into it.'),
    ('keep-clear', 'Notices', 'Keep the gate clear', 'Gates, garages and entrances', 'The car already knows it should not be there.'),
    ('plants', 'Shops', 'Plant nursery', 'Saplings, pots and roof gardens', 'Leaves bigger than the pot.'),
    ('mango', 'Shops', 'Mangoes', 'Fruit straight from the garden', 'The sticker says the price.'),
    ('condolence', 'Notices', 'Condolence notice', 'A death in the family', 'One tuberose, and quiet.'),
    ('flood-relief', 'Notices', 'Flood relief', 'Collections after a flood', 'The roof is still there.'),
    ('winter-clothes', 'Notices', 'Winter clothes', 'Collections for people who need them', 'A jumper, and a headline made of stitches.'),
    ('cattle', 'Shops', 'Cattle', 'Farms, and the market before Eid', 'He looks you in the eye before the price.'),
    ('empty-wall', 'Notices', 'Empty wall', 'For a wall that should stay clean', 'The best poster for some walls.')]
KINDS = ['Home', 'Learning', 'Services', 'Health', 'Events', 'Shops', 'Notices']

def check(s, P):
    """the print rules. Returns a list of what is wrong"""
    from fontTools.ttLib import TTFont
    bad = []; boxes = []
    for i in s.items:
        strip = i['group'] == 'Strips'
        if i['fill'] not in (P.BLACK, P.WHITE, None) or i.get('stroke') not in (P.BLACK, P.WHITE, None): bad.append(f'{i["name"]}: not pure black or white')
        if i['kind'] == 'text':
            if i['size'] < 17: bad.append(f'{i["name"]}: {i["size"]:.1f} points is too small')
            if i['size'] < 20 and i['font'].endswith(('Regular', 'Light')): bad.append(f'{i["name"]}: use SemiBold under 20 points')
            f = os.path.join(P.ROOT, 'fonts', 'otf', i['font'] + '.otf'); m = TTFont(f).getBestCmap(); gone = [c for c in i['text'] if ord(c) not in m]
            if gone: bad.append(f'{i["name"]}: {i["font"]} has no {gone}')
            a, b, c, d = P.box(i['font'], i['text']); x = i['x'] - P.width(i['font'], i['text']) * i['size'] * i['anchor']; r = (x + a * i['size'], i['y'] - d * i['size'], x + c * i['size'], i['y'] - b * i['size'])
            if not i["turn"]:
                if r[0] < 30 or r[2] > s.w - 30 or r[1] < 30 or r[3] > s.h - 12: bad.append(f'{i["name"]}: too near the edge')
                boxes.append((i['name'], r))
        elif i['stroke'] and i['sw'] < 1.4: bad.append(f'{i["name"]}: a line of {i["sw"]} points is too thin')
    for n, (u, a) in enumerate(boxes):
        for v, b in boxes[n + 1:]:
            if min(a[2], b[2]) - max(a[0], b[0]) > 1 and min(a[3], b[3]) - max(a[1], b[1]) > 1 and not (u.startswith("Headline") and v.startswith("Headline")): bad.append(f"{u} and {v} overlap")
    return bad

def one_round(out):
    import posters as P
    size, digits = ('18x23' if P.PRESS else 'a3'), ('-english-digits' if P.ENGLISH else ''); page = (1296, 1656) if P.PRESS else (841.89, 1190.55); done = {}; wrong = []
    for f in P.ALL:
        s = f(); wrong += [f'{s.slug} {size}{digits}: {b}' for b in check(s, P)]
        if P.ENGLISH and s.slug == 'empty-wall': continue
        big = s.scaled(1656 / P.H) if P.PRESS else s; name = f'{s.slug}-{size}{digits}'
        for kind, data in (('svg', big.svg(True).encode()), ('pdf', s.pdf(*page))):
            os.makedirs(os.path.join(out, kind), exist_ok=True); open(os.path.join(out, kind, f'{name}.{kind}'), 'wb').write(data)
        if not P.PRESS: os.makedirs(os.path.join(out, 'preview'), exist_ok=True); open(os.path.join(out, 'preview', f'{s.slug}{digits}.svg'), 'wb').write(s.svg(False, 1).encode())
        done[s.slug] = dict(headline=s.title, fonts=sorted({i['font'] for i in s.items if i['kind'] == 'text'}))
    if not P.PRESS and not P.ENGLISH: import walls; walls.save(out, P)
    print(json.dumps(dict(done=done, wrong=wrong)))

if __name__ == '__main__':
    out = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'files'))
    if os.environ.get('POSTER_ROUND'): one_round(out); sys.exit()
    fonts, wrong, first = {}, [], None
    for size in ('a3', '18x23'):
        for digits in ('bangla', 'english'):
            r = subprocess.run([sys.executable, os.path.abspath(__file__), out], env=dict(os.environ, POSTER_ROUND='1', POSTER=size, DIGITS=digits), capture_output=True, text=True, encoding='utf-8')
            if r.returncode: sys.exit(r.stderr)
            j = json.loads(r.stdout.strip().split('\n')[-1]); wrong += j['wrong']; first = first or j['done']
            for k, v in j['done'].items(): fonts.setdefault(k, set()).update(v['fonts'])
    if wrong: sys.exit('\n'.join(wrong))
    data = dict(kinds=KINDS, posters=[dict(slug=a, kind=k, name=b, use=c, idea=d, headline=first[a]['headline'], fonts=sorted(fonts[a]), digits=a != 'empty-wall') for a, k, b, c, d in INFO])
    open(os.path.join(out, 'posters.json'), 'wb').write((json.dumps(data, ensure_ascii=False, indent=1) + '\n').encode()); print(len(INFO), 'posters,', sum(len(f) for _, _, f in os.walk(out)), 'files in', out)
