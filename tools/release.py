"""Cuts a release and checks that people can use it.
Run: python tools/release.py 1.0.1             do it
     python tools/release.py 1.0.1 --dry-run   show every step and change nothing outside dist/

If it stops half way, run it again with the same version: finished steps are skipped.
It never moves or deletes a tag, and never replaces a file on a published release."""
import hashlib, http.client, json, os, re, subprocess, sys, tempfile, time, urllib.request
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import urljoin
from library import *

D = data(); REPO, SITE = D['repo'], D['site'].rstrip('/') + '/'; OWNER = REPO.split('/')[0]
CDN = f'https://cdn.jsdelivr.net/gh/{REPO}@'; WAIT = 600
class Stop(Exception): pass

def run(*args, ok=(0,)):
    """a program and its arguments, never through a shell"""
    try: r = subprocess.run(args, cwd=ROOT, capture_output=True, text=True, encoding='utf-8')
    except FileNotFoundError: raise Stop(f'{args[0]} is not installed.')
    if ok and r.returncode not in ok: raise Stop(f'"{" ".join(args[:3])}" failed: {(r.stderr or r.stdout).strip()}')
    return r
def out(*args): return run(*args).stdout.strip()
def tool(name, then=''):
    if subprocess.run([sys.executable, name], cwd=ROOT).returncode: raise Stop(f'{name} failed.{then}')
def step(n, text): print(f'\n{n}. {text}', flush=True)
def number(v): return tuple(map(int, v.split('.')))

# ---- What is there now ----
def remote():
    """main and the version tags on GitHub, each with its commit"""
    refs = {}
    for line in out('git', 'ls-remote', 'origin', 'refs/heads/main', 'refs/tags/v*').splitlines():
        sha, ref = line.split('\t'); refs[ref.removesuffix('^{}')] = sha       # the ^{} line comes second and has the commit of a tag
    return refs.get('refs/heads/main'), {r.removeprefix('refs/tags/'): s for r, s in refs.items() if re.fullmatch(r'refs/tags/v\d+\.\d+\.\d+', r)}
def section(v):
    p = path('CHANGELOG.md'); m = re.search(rf'^## {re.escape(v)}[ \t]*\n(.*?)(?=^## |\Z)', read(p) if os.path.exists(p) else '', re.M | re.S)
    return m and m[1].strip()
def published(tag):
    """the release on GitHub, or None"""
    r = run('gh', 'release', 'view', tag, '--repo', REPO, '--json', 'isDraft,assets', ok=None)
    if r.returncode == 0: return json.loads(r.stdout)
    if 'not found' in r.stderr: return None
    raise Stop(f'GitHub did not answer: {r.stderr.strip()}')

def preflight(v):
    """'new', 'committed' or 'tagged': how far an earlier run got"""
    if not re.fullmatch(r'(0|[1-9]\d*)\.(0|[1-9]\d?)\.\d', v): raise Stop(f'{v} is not a valid version. Use three numbers such as 1.0.1, the last from 0 to 9.')
    tag = 'v' + v
    if out('git', 'branch', '--show-current') != 'main': raise Stop('You are not on main.')
    if out('git', 'status', '--porcelain'): raise Stop('There are changes that are not committed. Commit them or put them back first.')
    who = run('gh', 'api', 'user', '--jq', '.login', ok=None); who = who.stdout.strip() if who.returncode == 0 else ''
    if who != OWNER: raise Stop(f'gh is signed in as {who or "nobody"}, not {OWNER}.')
    if not section(v): raise Stop(f'CHANGELOG.md has no section for {v}.')
    head = out('git', 'rev-parse', 'HEAD'); main, tags = remote(); mine = run('git', 'rev-parse', '-q', '--verify', f'refs/tags/{tag}^{{commit}}', ok=None).stdout.strip()
    used = f'{v} is already used by another commit. Tags never move, so choose a higher version.'
    if tag in tags:
        if tags[tag] != head: raise Stop(used)
        return 'tagged'
    if mine and mine != head: raise Stop(used)
    last = max(tags, key=lambda t: number(t[1:]), default=None)
    if last and number(v) <= number(last[1:]): raise Stop(f'{v} is not higher than the last release, {last[1:]}.')
    if main == head: return 'new'
    if out('git', 'log', '-1', '--format=%s') == f'Release {v}' and run('git', 'rev-parse', '-q', '--verify', 'HEAD~1', ok=None).stdout.strip() == main: return 'committed'
    raise Stop('main is not level with origin/main. Pull or push first.')

# ---- Changes ----
def renumber(v):
    write(path('VERSION'), v + '\n'); t = read(path('README.md')); new, n = re.subn(rf'({re.escape(REPO)}@)\d+\.\d+\.\d+', rf'\g<1>{v}', t)
    if not n: raise Stop('README.md has no CDN address to update.')
    write(path('README.md'), new)
def publish(tag, v, made):
    now = published(tag)
    if now is None:
        with tempfile.TemporaryDirectory() as tmp:
            notes = os.path.join(tmp, 'notes.md'); write(notes, section(v) + '\n')
            run('gh', 'release', 'create', tag, *made, '--repo', REPO, '--verify-tag', '--title', f'Bangla Fonts {v}', '--notes-file', notes)
        return f'{len(made)} files'
    have = {a['name'] for a in now['assets']}; left = made if now['isDraft'] else [p for p in made if os.path.basename(p) not in have]
    if left: run('gh', 'release', 'upload', tag, *left, '--repo', REPO, *(['--clobber'] if now['isDraft'] else []))
    if now['isDraft']: run('gh', 'release', 'edit', tag, '--repo', REPO, '--draft=false')       # a draft is not public yet, so its files may be replaced
    return f'was there already, {len(left)} files added' if left else 'was there already'

# ---- What people will use ----
def get(url, **headers):
    with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'bangla-fonts-release', **headers}), timeout=60) as r: return r.read(), r.headers
def verify(v, wait=WAIT):
    """the site, the downloads and the CDN. Tries again until everything is right or the time is up"""
    end = time.time() + wait; releases = f'https://github.com/{REPO}/releases'
    def need(ok, why):
        if not ok: raise Stop(why)
    def patient(job):
        name, test = job; delay = 5
        while True:
            try: test(); return None
            except (Stop, OSError, http.client.HTTPException) as e: why = f'{name}: {e}'
            if time.time() + delay > end: return why
            time.sleep(delay); delay = min(delay * 1.5, 30)
    def all_of(title, jobs):
        with ThreadPoolExecutor(6) as pool: bad = [w for w in pool.map(patient, jobs) if w]
        if bad: raise Stop(f'{title}: {len(bad)} of {len(jobs)} are wrong after {wait // 60} minutes. First: {bad[0]}')
        print(f'   {title}: {len(jobs)} fine', flush=True)

    def footer(p): return lambda: need(f'Bangla Fonts {v}<' in get(f'{SITE}{p}?{time.time():.0f}')[0].decode(), 'the footer has another version')
    all_of('Pages with this version', [(p or 'index', footer(p)) for p in ['', 'posters/', *(f['slug'] + '/' for f in families())]])

    sums = {}
    def list_sums(): sums.update(reversed(line.split()) for line in get(f'{releases}/download/v{v}/SHA256SUMS.txt')[0].decode().splitlines())
    all_of('Checksums', [('SHA256SUMS.txt', list_sums)]); want = {f['name'] + '.zip' for f in families()} | {'bangla-fonts.zip', 'bangla-posters.zip'}
    if set(sums) != want: raise Stop('SHA256SUMS.txt does not list the right zips.')
    def zipped(n): return lambda: need(hashlib.sha256(get(f'{releases}/latest/download/{n}')[0]).hexdigest() == sums[n], 'is not the file in SHA256SUMS.txt')
    all_of('Downloads', [(n, zipped(n)) for n in sorted(sums)])

    fonts = set()
    def sheet(n):
        def test():
            url = f'{CDN}{v}/css/{n}'; t = get(url)[0].decode(); need(v in t.split('\n')[0], 'has another version'); fonts.update(urljoin(url, u) for u in re.findall(r'url\("([^"]+)"\)', t))
        return test
    all_of('Stylesheets on jsDelivr', [(n, sheet(n)) for n in [f['slug'] + '.css' for f in families()] + ['all.css']])
    if len(fonts) != len(files()): raise Stop(f'The stylesheets name {len(fonts)} fonts, not {len(files())}.')
    def font(u):
        def test():
            body, h = get(u, Origin='https://example.com'); need(h.get('Access-Control-Allow-Origin'), 'other sites may not load it')
            need(body == read_bytes(os.path.join(WOFF2, u.split('/')[-1])), 'is not the same file as here')
        return test
    all_of('Fonts on jsDelivr', [(u.split('/')[-1], font(u)) for u in sorted(fonts)])

# ---- All together ----
def release(v, dry):
    tag = 'v' + v
    step(1, 'Preflight'); state = preflight(v); before = version(); print({'new': '   All good', 'committed': '   The release commit is here from an earlier run. Going on from there', 'tagged': f'   {tag} is on GitHub already. Going on from there'}[state])
    fresh = state == 'new'
    step(2, f'Version {before} to {v} in VERSION and README.md' if before != v else f'Version {v} is set already')
    if fresh and not dry: renumber(v)
    step(3, 'Build and check' if fresh else 'Build and check: done before')
    if fresh and dry: print('   python tools/build.py\n   python tools/check.py')
    elif fresh:
        undo = ' Nothing was pushed. "git status" shows what changed and "git restore ." puts it back.'
        tool('tools/build.py', undo)
        if before == v and out('git', 'status', '--porcelain', '--', 'fonts'): raise Stop('The fonts changed but their version did not. Find out why before releasing.' + undo)
        tool('tools/check.py', undo)
    step(4, 'Package' + (f'. A real run packs {v}, this one packs {before}' if dry and before != v else ''))
    tool('tools/package.py'); dist = path('dist'); made = [os.path.join(dist, n) for n in sorted(os.listdir(dist))]
    step(5, f'Commit "Release {v}", tag {tag}, push both')
    if dry: print('   Would do this' if state != 'tagged' else '   Done before')
    elif state == 'tagged': print('   Done before')
    else:
        if fresh: run('git', 'add', '--all'); run('git', 'commit', '--allow-empty', '-m', f'Release {v}')
        if run('git', 'rev-parse', '-q', '--verify', f'refs/tags/{tag}', ok=None).returncode: run('git', 'tag', '-a', tag, '-m', f'Bangla Fonts {v}')
        run('git', 'push', '--atomic', 'origin', 'main', tag); print('   Pushed')
    step(6, f'Publish {tag} with {len(made)} files')
    if dry: print('   ' + ', '.join(map(os.path.basename, made)) + '\n   Notes: ' + section(v).replace('\n', '\n          '))
    else: print('   ' + publish(tag, v, made))
    step(7, 'Verify what people will use')
    if dry: print(f'   {SITE}\n   https://github.com/{REPO}/releases/latest/download/*.zip\n   {CDN}{v}/css/*.css and the fonts they name')
    else: verify(v)
    step(8, 'Links'); print(f'   Site      {SITE}\n   Release   https://github.com/{REPO}/releases/tag/{tag}\n   Download  https://github.com/{REPO}/releases/latest/download/bangla-fonts.zip\n   CDN       {CDN}{v}/css/all.css')
    if dry: print('\nDry run. Nothing outside dist/ changed.')

if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if a != '--dry-run']
    if len(args) != 1 or args[0].startswith('-'): sys.exit('Run: python tools/release.py 1.0.1 [--dry-run]')
    try: release(args[0], '--dry-run' in sys.argv)
    except Stop as e: sys.exit(f'\nStopped. {e}')
