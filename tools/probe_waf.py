import re, sys, io, json
import urllib.request, urllib.parse
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36'
BASE = 'https://testjlpt.com'

def call(url, data=None, ref=None, extra=None):
    hd = {'User-Agent': UA, 'Accept': '*/*', 'Accept-Language': 'en-US,en;q=0.9'}
    if ref:
        hd['Referer'] = ref
        hd['Origin'] = BASE
        hd['X-Requested-With'] = 'XMLHttpRequest'
    if extra:
        hd.update(extra)
    body = None
    if data is not None:
        body = urllib.parse.urlencode(data).encode()
        hd['Content-Type'] = 'application/x-www-form-urlencoded'
    r = urllib.request.Request(url, data=body, headers=hd)
    try:
        with urllib.request.urlopen(r, timeout=45) as resp:
            return resp.status, dict(resp.headers), resp.read().decode('utf-8', 'replace')
    except urllib.error.HTTPError as e:
        return e.code, dict(e.headers), e.read().decode('utf-8', 'replace')

AJAX = BASE + '/wp-admin/admin-ajax.php'
REF = BASE + '/en/jlpt-n3-test-201207/'

print('--- 1. GET admin-ajax.php (no action)')
st, h, b = call(AJAX)
print(st, len(b), repr(b[:60]), '| server:', h.get('Server'), '| cf-ray:', h.get('cf-ray'))

print('--- 2. GET admin-ajax.php?action=heartbeat')
st, h, b = call(AJAX + '?action=heartbeat')
print(st, len(b), repr(b[:120]))

print('--- 3. POST action=heartbeat')
st, h, b = call(AJAX, {'action': 'heartbeat'}, REF)
print(st, len(b), repr(b[:120]))

print('--- 4. POST nopriv action jlptExamShow_New WITHOUT referer')
st, h, b = call(AJAX, {'action': 'jlptExamShow_New', 'examLevel': 'n3', 'examTurn': '201207', 'examTypeObj': 'mg', 'lang': 'en'})
print(st, len(b), repr(b[:120]))

print('--- 5. What does the homepage/JS say about actions?')
html = open('recon/page_fresh.html', encoding='utf-8', errors='replace').read()
actions = set(re.findall(r"append\(\s*'action'\s*,\s*'([^']+)'", html))
actions |= set(re.findall(r'action=([a-zA-Z0-9_]+)', html))
print(sorted(actions))

print('--- 6. list every inline "action" mention')
for m in re.finditer(r"'action'[^,;]{0,80}", html):
    print('   ', m.group(0)[:100])
