import re, sys, io, json, os, time, hashlib
import urllib.request, urllib.parse, http.cookiejar
from concurrent.futures import ThreadPoolExecutor, as_completed
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
BASE = 'https://testjlpt.com'
EMAIL, PASS = 'bimapopo345@gmail.com', 'Bima1234'
SECTIONS = [('mg', 'moji_goi'), ('bp,dk', 'bunpou_dokkai'), ('ck', 'choukai')]

CJ = http.cookiejar.CookieJar()
OP = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(CJ))
OP.addheaders = [('User-Agent', UA)]

LOCK = __import__('threading').Lock()

def go(url, data=None, hd=None):
    body = urllib.parse.urlencode(data).encode() if data is not None else None
    h = dict(hd or {})
    if body:
        h['Content-Type'] = 'application/x-www-form-urlencoded'
    r = urllib.request.Request(url, data=body, headers=h)
    for attempt in range(3):
        try:
            with OP.open(r, timeout=60) as resp:
                return resp.status, resp.read()
        except urllib.error.HTTPError as e:
            return e.code, b''
        except Exception:
            time.sleep(1.5 * (attempt + 1))
    return 0, b''

def login():
    st, _ = go(BASE + '/wp-login.php', {'log': EMAIL, 'pwd': PASS, 'wp-submit': 'Log In',
                                        'redirect_to': BASE + '/en/', 'testcookie': '1'})

def get_nonce(lv, turn):
    st, raw = go('%s/en/jlpt-%s-test-%d/' % (BASE, lv, turn))
    html = raw.decode('utf-8', 'replace')
    m = re.search(r"jlptExamShowAjax\s*=\s*\{[^}]*nonce:\s*'([0-9a-f]+)'", html)
    return (m.group(1) if m else None), html

def save(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    mode = 'wb' if isinstance(data, bytes) else 'w'
    with open(path, mode, **({} if isinstance(data, bytes) else {'encoding': 'utf-8'})) as f:
        f.write(data)

def harvest_exam(job):
    lv, turn = job
    out = {'level': lv, 'turn': turn, 'sections': {}, 'ok': False}
    nonce, page = get_nonce(lv, turn)
    if not nonce:
        out['error'] = 'no nonce'
        return out
    ref = '%s/en/jlpt-%s-test-%d/' % (BASE, lv, turn)
    for obj, name in SECTIONS:
        hd = {'X-Requested-With': 'XMLHttpRequest', 'Referer': ref, 'Origin': BASE}
        st, raw = go(BASE + '/wp-admin/admin-ajax.php',
                     {'action': 'jlptExamShow_New', '_ajax_nonce': nonce,
                      'examLevel': lv, 'examTurn': str(turn),
                      'examTypeObj': obj, 'lang': 'en'}, hd)
        if st != 200:
            out['sections'][name] = {'status': st}
            continue
        try:
            d = json.loads(raw.decode('utf-8', 'replace'))
            html = d.get('data', {}).get('htmlData', '')
        except Exception:
            out['sections'][name] = {'status': 'parse-fail'}
            continue
        save('raw/%s/%d/%s.json' % (lv, turn, name.replace(',', '_')), raw)
        save('raw/%s/%d/%s.html' % (lv, turn, name.replace(',', '_')), html)
        out['sections'][name] = {'status': 200, 'bytes': len(html),
                                 'imgs': sorted(set(re.findall(r'<img[^>]+src="([^"]+)"', html))),
                                 'audios': sorted(set(re.findall(r'<source[^>]+src="([^"]+)"', html)))}
    out['ok'] = all(v.get('status') == 200 for v in out['sections'].values())
    return out

def main():
    exams = json.load(open('recon/exams_found.json', encoding='utf-8'))
    jobs = [(e[0], e[1] * 100 + e[2]) for e in exams]
    print('exams to harvest:', len(jobs))
    login()
    results = []
    done = 0
    with ThreadPoolExecutor(max_workers=6) as ex:
        futs = {ex.submit(harvest_exam, j): j for j in jobs}
        for f in as_completed(futs):
            r = f.result()
            results.append(r)
            done += 1
            if not r['ok'] or done % 10 == 0:
                print('  [%3d/%3d] %s %s ok=%s %s' % (done, len(jobs), r['level'], r['turn'], r['ok'],
                                                     {k: v.get('status') for k, v in r['sections'].items()}))
    results.sort(key=lambda r: (r['level'], r['turn']))
    save('recon/harvest_manifest.json', json.dumps(results, ensure_ascii=False, indent=1))
    print('OK:', sum(1 for r in results if r['ok']), '/', len(results))

if __name__ == '__main__':
    main()
