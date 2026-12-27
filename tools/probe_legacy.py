"""Inspect the site's own level index pages for legacy (1級-4級 / pre-2010) exams."""
import re, sys, io
import urllib.request, urllib.parse, http.cookiejar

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


print('=== A. every link on each level index page ===')
for lv in ['n1', 'n2', 'n3', 'n4', 'n5']:
    st, html = go('%s/en/jlpt-%s-exams/' % (BASE, lv))
    links = sorted(set(re.findall(r'href="(https://testjlpt\.com/en/[^"]+)"', html)))
    nav = [l for l in links if 'exams' in l or 'test-' in l or 'kyu' in l or 'old' in l]
    print('\n--- %s (status %d, %d links) ---' % (lv.upper(), st, len(links)))
    for l in nav:
        print('   ', l)

print('\n=== B. site navigation / menu links (any level index) ===')
st, home = go(BASE + '/en/')
links = sorted(set(re.findall(r'href="(https://testjlpt\.com/en/[^"]*)"', home)))
guess = [l for l in links if re.search(r'(exams|level|kyu|old|past)', l)]
print('home status', st, 'total links', len(links))
for l in guess:
    print('   ', l)

print('\n=== C. try legacy level index slugs ===')
for slug in ['jlpt-1-exams', 'jlpt-2-exams', 'jlpt-3-exams', 'jlpt-4-exams',
             'kyu-jlpt-exams', 'old-jlpt-exams', 'jlpt-old-exams',
             'jlpt-exams', 'jlpt-level-exams']:
    st, html = go('%s/en/%s/' % (BASE, slug))
    note = ''
    if st == 200:
        t = re.search(r'<title>(.*?)</title>', html, re.S)
        note = t.group(1).strip()[:60] if t else ''
    print('  %-18s %s %s' % (slug, st, note))
