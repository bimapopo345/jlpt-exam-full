"""Probe whether pre-2010 (old-format 1級-4級) exams exist on testjlpt.com."""
import re, sys, io, json
import urllib.request, urllib.parse, http.cookiejar
from concurrent.futures import ThreadPoolExecutor

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
BASE = 'https://testjlpt.com'

CJ = http.cookiejar.CookieJar()
OP = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(CJ))
OP.addheaders = [('User-Agent', UA)]


def go(url, data=None):
    body = urllib.parse.urlencode(data).encode() if data else None
    hd = {'Content-Type': 'application/x-www-form-urlencoded'} if body else {}
    r = urllib.request.Request(url, data=body, headers=hd)
    try:
        with OP.open(r, timeout=45) as resp:
            return resp.status, resp.read().decode('utf-8', 'replace')
    except urllib.error.HTTPError as e:
        return e.code, ''
    except Exception:
        return 0, ''


go(BASE + '/wp-login.php', {'log': 'bimapopo345@gmail.com', 'pwd': 'Bima1234',
                            'wp-submit': 'Log In', 'redirect_to': BASE + '/en/', 'testcookie': '1'})

print('=== 1. sitemap scan for any jlpt test url ===')
for sm in ['/wp-sitemap.xml', '/sitemap_index.xml']:
    st, b = go(BASE + sm)
    print(sm, st, len(b))
    if st == 200:
        subs = re.findall(r'<loc>([^<]+)</loc>', b)
        print('  sub-sitemaps:', len(subs))
        hits = set()
        for s in subs[:40]:
            if 'post' in s or 'page' in s:
                st2, b2 = go(s)
                if st2 == 200:
                    for u in re.findall(r'<loc>([^<]+)</loc>', b2):
                        if re.search(r'(test-|jlpt-)', u):
                            hits.add(u)
        print('  jlpt urls found in sitemap:', len(hits))
        for h in sorted(hits)[:20]:
            print('   ', h)

print()
print('=== 2. brute force pre-2010 turns ===')
def probe(a):
    lv, turn = a
    st, html = go('%s/en/jlpt-%s-test-%d/' % (BASE, lv, turn))
    if st == 200 and 'startExamBtn' in html:
        t = re.search(r'<title>(.*?)</title>', html, re.S)
        return (lv, turn, t.group(1).strip() if t else '')
    return None

jobs = [(lv, y * 100 + m) for lv in ['n1', 'n2', 'n3', 'n4', 'n5']
        for y in range(1999, 2010) for m in (7, 12)]
found = []
with ThreadPoolExecutor(max_workers=8) as ex:
    for r in ex.map(probe, jobs):
        if r:
            found.append(r)
            print('  HIT', r)
print('pre-2010 exams found:', len(found))

print()
print('=== 3. title pattern check on known 2010 page ===')
st, html = go(BASE + '/en/jlpt-n1-test-201007/')
print('201007 status', st, 'startExamBtn' in html)
