import re, sys, io, json
import urllib.request, urllib.parse, http.cookiejar
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36'
BASE = 'https://testjlpt.com'
PAGE = BASE + '/en/jlpt-n3-test-201207/'

cj = http.cookiejar.CookieJar()
opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))
opener.addheaders = [('User-Agent', UA), ('Accept-Language', 'en-US,en;q=0.9')]

def req(url, data=None, headers=None, timeout=60):
    hd = {'Accept': '*/*'}
    if headers:
        hd.update(headers)
    body = None
    if data is not None:
        body = urllib.parse.urlencode(data).encode()
        hd['Content-Type'] = 'application/x-www-form-urlencoded'
    r = urllib.request.Request(url, data=body, headers=hd)
    try:
        with opener.open(r, timeout=timeout) as resp:
            return resp.status, resp.read().decode('utf-8', 'replace')
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode('utf-8', 'replace')

st, page = req(PAGE)
print('page', st, len(page), 'cookies', len(cj))
open('recon/page.html', 'w', encoding='utf-8').write(page)

nonces = re.findall(r"nonce:\s*'([0-9a-f]+)'", page)
print('nonces found', set(nonces))

ajax_nonce = re.search(r"jlptExamShowAjax\s*=\s*\{[^}]*nonce:\s*'([0-9a-f]+)'", page).group(1)

for obj in ['mg', 'bp,dk', 'ck']:
    st, body = req(BASE + '/wp-admin/admin-ajax.php', {
        'action': 'jlptExamShow_New',
        '_ajax_nonce': ajax_nonce,
        'examLevel': 'n3',
        'examTurn': '201207',
        'examTypeObj': obj,
        'lang': 'en',
    }, {'X-Requested-With': 'XMLHttpRequest', 'Referer': PAGE, 'Origin': BASE})
    print('%-6s' % obj, st, len(body), body[:120].replace('\n', ' '))
    if st == 200:
        open('recon/ajax_%s.json' % obj.replace(',', '_'), 'w', encoding='utf-8').write(body)
