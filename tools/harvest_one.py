import re, sys, io, json, os
import urllib.request, urllib.parse, http.cookiejar
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
BASE = 'https://testjlpt.com'
EMAIL, PASS = 'bimapopo345@gmail.com', 'Bima1234'
PAGE = BASE + '/en/jlpt-n3-test-201207/'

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
                            'redirect_to': PAGE, 'testcookie': '1'})

st, page = go(PAGE)
print('page', st, len(page))
open('recon/page_loggedin.html', 'w', encoding='utf-8').write(page)

nonce = re.search(r"jlptExamShowAjax\s*=\s*\{[^}]*nonce:\s*'([0-9a-f]+)'", page).group(1)
print('nonce', nonce)

AJAX = BASE + '/wp-admin/admin-ajax.php'
hd = {'X-Requested-With': 'XMLHttpRequest', 'Referer': PAGE, 'Origin': BASE,
      'Accept': 'application/json, text/javascript, */*; q=0.01'}

os.makedirs('raw/n3/201207', exist_ok=True)
for obj in ['mg', 'bp,dk', 'ck']:
    st, body = go(AJAX, {'action': 'jlptExamShow_New', '_ajax_nonce': nonce,
                         'examLevel': 'n3', 'examTurn': '201207',
                         'examTypeObj': obj, 'lang': 'en'}, hd)
    tag = obj.replace(',', '_')
    print('%-6s -> %s len=%d' % (obj, st, len(body)))
    open('raw/n3/201207/%s.json' % tag, 'w', encoding='utf-8').write(body)
    if st == 200:
        try:
            d = json.loads(body)
            print('   success=', d.get('success'), 'keys=', list(d)[:5])
            if isinstance(d.get('data'), dict):
                print('   data keys=', list(d['data']))
                html = d['data'].get('htmlData', '')
                print('   htmlData len=', len(html))
                open('raw/n3/201207/%s.html' % tag, 'w', encoding='utf-8').write(html)
        except Exception as e:
            print('   parse err', e, body[:200])
