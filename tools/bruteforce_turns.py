import re, sys, io, json, os
import urllib.request, urllib.parse, http.cookiejar
from concurrent.futures import ThreadPoolExecutor
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
BASE = 'https://testjlpt.com'
EMAIL, PASS = 'bimapopo345@gmail.com', 'Bima1234'

CJ = http.cookiejar.CookieJar()
OP = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(CJ))
OP.addheaders = [('User-Agent', UA)]

def go(url, data=None):
    body = urllib.parse.urlencode(data).encode() if data is not None else None
    hd = {'Content-Type': 'application/x-www-form-urlencoded'} if body else {}
    r = urllib.request.Request(url, data=body, headers=hd)
    try:
        with OP.open(r, timeout=60) as resp:
            return resp.status, resp.read().decode('utf-8', 'replace')
    except urllib.error.HTTPError as e:
        return e.code, ''
    except Exception:
        return 0, ''

go(BASE + '/wp-login.php', {'log': EMAIL, 'pwd': PASS, 'wp-submit': 'Log In',
                            'redirect_to': BASE + '/en/', 'testcookie': '1'})

def probe(args):
    lv, y, m = args
    url = '%s/en/jlpt-%s-test-%d%02d/' % (BASE, lv, y, m)
    st, html = go(url)
    if st != 200:
        return None
    title = re.search(r'<title>(.*?)</title>', html, re.S)
    t = title.group(1).strip() if title else ''
    if '404' in t or not re.search(r'jlpt-%s-test' % lv, url):
        return None
    # confirm it's a real exam page (has examContent / startExamBtn)
    real = 'startExamBtn' in html or 'examContent' in html
    return (lv, y, m, url, t, real)

jobs = [(lv, y, m) for lv in ['n1', 'n2', 'n3', 'n4', 'n5']
        for y in range(1999, 2027) for m in (7, 12)]

found = []
with ThreadPoolExecutor(max_workers=12) as ex:
    for r in ex.map(probe, jobs):
        if r:
            found.append(r)
            print('%-3s %d%02d  real=%-5s  %s' % (r[0], r[1], r[2], r[5], r[4][:70]))

found.sort()
with open('recon/exams_found.json', 'w', encoding='utf-8') as f:
    json.dump(found, f, ensure_ascii=False, indent=1)
print()
print('TOTAL FOUND:', len(found))
