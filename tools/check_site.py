"""Static release check for the deployable site (no browser needed).

Usage:  python check_site.py <folder-to-publish> [--external]

Blocking checks (exit code 1 on any failure):
  * only allowed file types; no hidden files; no private/dev/archive-looking names
  * no forbidden text (old emails, Instagram, localhost, local paths, TODO...) and no
    personal strings inside images
  * every local link, image, script, font and download resolves; every image decodes
  * per page: lang, title, description 50-160 chars, one h1, alt text on every image
  * contact details are the approved ones (same as the resume PDF)
  * SEO: when canonical URLs are present, every page has a canonical, Open Graph and
    Twitter tags; the preview image and icons exist; sitemap.xml lists every page except
    404; robots.txt points to the sitemap; 404.html is noindex
  --external   also tests external links. Third-party sites often block bots, so these
               produce warnings only and never fail the check.

Private patterns (client surnames, personal handles) are NOT stored in this file because
this file is published in the public repository. Put one regular expression per line in
private-patterns.txt next to this script (kept local, never published) or in the file named
by the KJ_PRIVATE_PATTERNS environment variable. The check applies them when present.
"""
import os, re, sys, urllib.parse, urllib.request

args = [a for a in sys.argv[1:] if not a.startswith('--')]
EXTERNAL = '--external' in sys.argv
ROOT = os.path.abspath(args[0] if args else os.path.join(os.path.dirname(__file__), '..', '..', 'production'))
ALLOWED_EXT = {'.html', '.css', '.js', '.jpg', '.jpeg', '.png', '.svg', '.woff2', '.pdf', '.txt', '.ico', '.xml'}
BAD_NAME = re.compile(r'(private|archive|pending|experimental|ai-enhanced|recovered|backup|\.bak|~$|draft|notes|checkpoint|\.py$|\.md$|\.docx$|\.psd$|\.rvt$|\.zip$|\.env|\.yml$|\.json$)', re.I)
BAD_TEXT = [r'instagram', r'gmail\.com', r'localhost', r'127\.0\.0\.1', r'OneDrive', r'C:\\Users', r'lorem ipsum', r'TODO', r'FIXME', r'internal note']
APPROVED_EMAILS = {'joh24040@byui.edu'}   # must match the resume PDF
APPROVED_PHONE = '2087165575'             # digits only; must match the resume PDF
PRIVATE = []
_pp = os.environ.get('KJ_PRIVATE_PATTERNS') or os.path.join(os.path.dirname(os.path.abspath(__file__)), 'private-patterns.txt')
if os.path.exists(_pp):
    PRIVATE = [l.strip() for l in open(_pp, encoding='utf-8') if l.strip() and not l.startswith('#')]
BAD_TEXT += PRIVATE

problems, warnings = [], []
files = []
for d, _, fs in os.walk(ROOT):
    for f in fs:
        files.append(os.path.relpath(os.path.join(d, f), ROOT).replace('\\', '/'))
read = lambda f: open(os.path.join(ROOT, f), encoding='utf-8').read()

# 1. file types and names
for f in files:
    ext = os.path.splitext(f)[1].lower()
    if ext not in ALLOWED_EXT: problems.append(f'file type not allowed: {f}')
    if any(part.startswith('.') for part in f.split('/')): problems.append(f'hidden file or folder: {f}')
    if BAD_NAME.search(f) and not f.startswith('fonts/'): problems.append(f'suspicious file name: {f}')

# 2. referenced assets
html = [f for f in files if f.endswith('.html')]
refs = set()
def add_ref(base, u):
    u = u.split('#')[0].split('?')[0]
    if not u or re.match(r'(https?:|mailto:|tel:|data:|javascript:)', u): return
    u = urllib.parse.unquote(u)
    path = os.path.normpath(os.path.join(os.path.dirname(base), u)).replace('\\', '/') if not u.startswith('/') else u.lstrip('/')
    refs.add(path)
    if not os.path.exists(os.path.join(ROOT, path)): problems.append(f'{base}: missing target {u}')
for f in html + [x for x in files if x.endswith('.css')]:
    s = read(f)
    pat = r'(?:href|src)="([^"]+)"' if f.endswith('.html') else r'url\(["\']?([^)"\']+)'
    for u in re.findall(pat, s): add_ref(f, u)
    for u in re.findall(r'(?:data-href|data-src)="([^"]+)"', s): add_ref(f, u)
for f in [x for x in files if x.endswith('.js')]:
    s = open(os.path.join(ROOT, f), encoding='utf-8', errors='ignore').read()
    if len(s) > 2_000_000: s = s[:200000]
    for u in re.findall(r'["\']((?:images|files|fonts)/[^"\']+\.[a-z0-9]+)["\']', s): add_ref('index.html', u)
for f in files:
    if f in refs or f.endswith('.html') or f in ('favicon.ico', 'robots.txt', 'sitemap.xml', 'images/brand/og-card.jpg') or (f.startswith('fonts/') and f.endswith('.txt')): continue
    warnings.append(f'not referenced by any page/CSS/JS: {f}')

# 3. page basics + forbidden text
for f in html:
    s = read(f)
    body = re.sub(r'<script.*?</script>|<style.*?</style>', '', s, flags=re.S)
    if '<html lang=' not in s: problems.append(f'{f}: no lang attribute')
    if not re.search(r'<title>[^<]+</title>', s): problems.append(f'{f}: no title')
    m = re.search(r'<meta name="description" content="([^"]*)"', s)
    if f != '404.html' and not (m and 50 <= len(m.group(1)) <= 160): problems.append(f'{f}: description missing or not 50-160 characters')
    h1 = len(re.findall(r'<h1[ >]', body))
    if h1 != 1 and f != 'index.html': problems.append(f'{f}: {h1} h1 elements')
    for img in re.findall(r'<img\b[^>]*>', body):
        if 'alt=' not in img: problems.append(f'{f}: image without alt: {img[:70]}')
    for pat in BAD_TEXT:
        if re.search(pat, s, re.I): problems.append(f'{f}: forbidden text (pattern {"#" + str(BAD_TEXT.index(pat)) if pat in PRIVATE else "/" + pat + "/"})')
    for c in re.findall(r'<!--(?!\s*/?(?:SKILLMAP|FOOTER|SEO))(.*?)-->', s, flags=re.S):
        warnings.append(f'{f}: HTML comment: {c.strip()[:60]}')
    for m in re.findall(r'mailto:([^"]+)"', s):
        if m.lower() not in APPROVED_EMAILS: problems.append(f'{f}: unapproved email {m}')
    for t in re.findall(r'tel:([^"]+)"', s):
        if APPROVED_PHONE not in re.sub(r'\D', '', t): problems.append(f'{f}: unapproved phone {t}')

# 3b. images decode; no GPS or personal strings inside image files
try:
    from PIL import Image
    for f in files:
        if f.lower().endswith(('.jpg', '.jpeg', '.png')):
            p = os.path.join(ROOT, f)
            try:
                with Image.open(p) as im:
                    im.load()
                    if 34853 in im.getexif(): problems.append(f'{f}: GPS location in image metadata')
            except Exception as e:
                problems.append(f'{f}: image does not decode ({e})')
            raw = open(p, 'rb').read()
            for pat in [r'OneDrive', r'C:\\Users', r'gmail\.com'] + PRIVATE:
                if re.search(pat.encode(), raw, re.I): problems.append(f'{f}: personal string inside image file')
except ImportError:
    warnings.append('Pillow not installed: images not decoded or scanned for metadata')

# 3c. SEO and social sharing (enforced once canonical URLs are configured)
idx = read('index.html') if 'index.html' in files else ''
canon = re.search(r'<link rel="canonical" href="(https?://[^"]+?)/?(?:index\.html)?"', idx)
if canon:
    base = canon.group(1).rstrip('/')
    for f in html:
        s = read(f)
        if f == '404.html':
            if 'name="robots" content="noindex"' not in s: problems.append('404.html: should be noindex')
            continue
        want = base + '/' + ('' if f == 'index.html' else f)
        if f'<link rel="canonical" href="{want}">' not in s: problems.append(f'{f}: canonical should be {want}')
        for tag in ('og:title', 'og:description', 'og:url', 'og:image', 'twitter:card', 'twitter:image'):
            if tag not in s: problems.append(f'{f}: missing {tag}')
        if 'rel="icon"' not in s or 'apple-touch-icon' not in s: problems.append(f'{f}: missing icon links')
    for need in ('images/brand/og-card.jpg', 'images/brand/apple-touch-icon.png', 'favicon.ico'):
        if need not in files: problems.append(f'missing {need}')
    if 'og-card.jpg' in files or 'images/brand/og-card.jpg' in files:
        try:
            from PIL import Image
            if Image.open(os.path.join(ROOT, 'images/brand/og-card.jpg')).size != (1200, 630): problems.append('og-card.jpg should be 1200x630')
        except Exception: pass
    if 'sitemap.xml' not in files: problems.append('sitemap.xml missing')
    else:
        sm = read('sitemap.xml')
        for f in html:
            if f == '404.html': continue
            u = base + '/' + ('' if f == 'index.html' else f)
            if f'<loc>{u}</loc>' not in sm: problems.append(f'sitemap.xml missing {u}')
        if '404' in sm: problems.append('sitemap.xml lists the 404 page')
    if 'robots.txt' not in files: problems.append('robots.txt missing')
    elif f'Sitemap: {base}/sitemap.xml' not in read('robots.txt') or 'Disallow: /' in re.sub(r'Disallow:\s*\n', '', read('robots.txt')): problems.append('robots.txt: needs the sitemap line and must not block the site')
else:
    warnings.append('canonical URLs not configured yet: SEO tags, sitemap and robots.txt not checked')

# 4. optional external links (warnings only)
if EXTERNAL:
    seen = set()
    for f in html:
        for l in re.findall(r'href="(https?://[^"]+)"', read(f)):
            if l in seen: continue
            seen.add(l)
            try:
                code = urllib.request.urlopen(urllib.request.Request(l, headers={'User-Agent': 'Mozilla/5.0'}), timeout=20).status
            except urllib.error.HTTPError as e: code = e.code
            except Exception as e: code = type(e).__name__
            if code != 200: warnings.append(f'external link {code}: {l} (third-party sites may block bots; check by hand)')
    print(f'{len(seen)} external links tested')

# 5. summary
total = sum(os.path.getsize(os.path.join(ROOT, f)) for f in files)
print(f'{ROOT}\n{len(files)} files, {len(html)} pages, {total/1e6:.1f} MB; largest: ' +
      ', '.join(f'{f} {os.path.getsize(os.path.join(ROOT, f))/1e6:.1f} MB' for f in sorted(files, key=lambda x: -os.path.getsize(os.path.join(ROOT, x)))[:3]) +
      f'; private patterns loaded: {len(PRIVATE)}')
for w in warnings: print('WARN ', w)
for p in problems: print('FAIL ', p)
print('RESULT:', 'FAIL' if problems else 'PASS', f'({len(problems)} problems, {len(warnings)} warnings)')
sys.exit(1 if problems else 0)
