import re, sys, io, json
import urllib.request, urllib.parse, http.cookiejar
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
BASE = 'https://testjlpt.com'
EMAIL, PASS = 'bimapopo345@gmail.com', 'Bima1234'

CJ = http.cookiejar.CookieJar()
OP = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(CJ))
OP.addheaders = [('User-Agent', UA)]

def go(url, data=None, hd=None):
    body = urllib.parse.urlencode(data).encode() if data is not None else None
    h = dict(hd or {})
    if body:
        h['Content-Type'] = 'application/x-www-form-urlencoded'
    r = urllib.request.Request(url, data=body, headers=h)
    try:
        with OP.open(r, timeout=90) as resp:
            return resp.status, resp.read().decode('utf-8', 'replace')
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode('utf-8', 'replace')

go(BASE + '/wp-login.php', {'log': EMAIL, 'pwd': PASS, 'wp-submit': 'Log In',
                            'redirect_to': BASE + '/en/', 'testcookie': '1'})

allmap = {}
for lv in ['n1', 'n2', 'n3', 'n4', 'n5']:
    st, html = go(BASE + '/en/jlpt-%s-exams/' % lv)
    turns = sorted(set(re.findall(r'jlpt-%s-test-(\d{6})' % lv, html)))
    print(lv, st, 'turns:', len(turns), turns)
    allmap[lv] = turns

json.dump(allmap, open('recon/turn_index.json', 'w'), indent=1)

uniq = sorted({t for v in allmap.values() for t in v})
print()
print('union turns:', len(uniq))
print(uniq)
