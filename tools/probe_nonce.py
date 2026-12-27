import re, sys, io, json
import urllib.request, urllib.parse
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36'
BASE = 'https://testjlpt.com'

def post(url, data, ref, nonce_header=None):
    hd = {
        'User-Agent': UA,
        'Content-Type': 'application/x-www-form-urlencoded',
        'X-Requested-With': 'XMLHttpRequest',
        'Referer': ref,
        'Origin': BASE,
        'Accept': 'application/json, text/javascript, */*; q=0.01',
    }
    if nonce_header:
        hd['X-WP-Nonce'] = nonce_header
    body = urllib.parse.urlencode(data).encode()
    r = urllib.request.Request(url, data=body, headers=hd)
    try:
        with urllib.request.urlopen(r, timeout=45) as resp:
            return resp.status, resp.read().decode('utf-8', 'replace')
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode('utf-8', 'replace')

def get(url):
    r = urllib.request.Request(url, headers={'User-Agent': UA})
    with urllib.request.urlopen(r, timeout=45) as resp:
        return resp.read().decode('utf-8', 'replace')

# 1. fresh page with cache-buster
page_url = BASE + '/en/jlpt-n3-test-201207/?nocache=%d' % __import__('random').randint(100000, 999999)
html = get(page_url)
nonce = re.search(r"jlptExamShowAjax\s*=\s*\{[^}]*nonce:\s*'([0-9a-f]+)'", html).group(1)
print('fresh nonce:', nonce)
open('recon/page_fresh.html', 'w', encoding='utf-8').write(html)

ajax = BASE + '/wp-admin/admin-ajax.php'
ref_clean = BASE + '/en/jlpt-n3-test-201207/'

variants = [
    ('A. baseline _ajax_nonce', {'action': 'jlptExamShow_New', '_ajax_nonce': nonce, 'examLevel': 'n3', 'examTurn': '201207', 'examTypeObj': 'mg', 'lang': 'en'}),
    ('B. bad nonce',            {'action': 'jlptExamShow_New', '_ajax_nonce': 'deadbeef00', 'examLevel': 'n3', 'examTurn': '201207', 'examTypeObj': 'mg', 'lang': 'en'}),
    ('C. unknown action',       {'action': 'does_not_exist_xyz', '_ajax_nonce': nonce}),
    ('D. no nonce',             {'action': 'jlptExamShow_New', 'examLevel': 'n3', 'examTurn': '201207', 'examTypeObj': 'mg', 'lang': 'en'}),
]

for label, data in variants:
    st, body = post(ajax, data, ref_clean)
    print('%-26s %s len=%-6d %r' % (label, st, len(body), body[:160]))
