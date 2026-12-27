import re, sys, io, json, os, time, random
import urllib.request, urllib.parse, http.cookiejar
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
BASE = 'https://testjlpt.com'
EMAIL, PASS = 'bimapopo345@gmail.com', 'Bima1234'
SECTIONS = [('mg', 'moji_goi'), ('bp,dk', 'bunpou_dokkai'), ('ck', 'choukai')]

CJ = http.cookiejar.CookieJar()
OP = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(CJ))
OP.addheaders = [('User-Agent', UA)]

STATS = {'429': 0, 'ok': 0, 'fail': 0}

def go(url, data=None, hd=None, tries=6):
    """Serial request with exponential backoff on 429/5xx."""
    body = urllib.parse.urlencode(data).encode() if data is not None else None
    h = dict(hd or {})
    if body:
        h['Content-Type'] = 'application/x-www-form-urlencoded'
    delay = 2.0
    for attempt in range(tries):
        r = urllib.request.Request(url, data=body, headers=h)
        try:
            with OP.open(r, timeout=60) as resp:
                return resp.status, resp.read()
        except urllib.error.HTTPError as e:
            if e.code == 429:
                STATS['429'] += 1
                ra = e.headers.get('Retry-After')
                wait = float(ra) if ra and ra.isdigit() else delay
                wait = min(wait, 60) + random.uniform(0, 1.5)
                print('      429 -> sleep %.1fs' % wait)
                time.sleep(wait)
                delay = min(delay * 1.8, 60)
                continue
            if 500 <= e.code < 600:
                time.sleep(delay)
                delay = min(delay * 1.8, 60)
                continue
            return e.code, b''
        except Exception:
            time.sleep(delay)
            delay = min(delay * 1.8, 60)
    return 0, b''

def login():
    go(BASE + '/wp-login.php', {'log': EMAIL, 'pwd': PASS, 'wp-submit': 'Log In',
                               'redirect_to': BASE + '/en/', 'testcookie': '1'})

def paths(lv, turn, name):
    d = 'raw/%s/%d' % (lv, turn)
    return d + '/' + name + '.html', d + '/' + name + '.json'

def have(lv, turn, name):
    ph, pj = paths(lv, turn, name)
    return os.path.exists(ph) and os.path.getsize(ph) > 500

def save(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    if isinstance(data, bytes):
        open(path, 'wb').write(data)
    else:
        open(path, 'w', encoding='utf-8').write(data)

def harvest(lv, turn, nonce_at, ref):
    """Returns (ok, info). nonce refreshed by caller when 400/expired."""
    info = {}
    for obj, name in SECTIONS:
        if have(lv, turn, name):
            info[name] = 'cached'
            continue
        st, raw = go(BASE + '/wp-admin/admin-ajax.php',
                     {'action': 'jlptExamShow_New', '_ajax_nonce': nonce_at,
                      'examLevel': lv, 'examTurn': str(turn),
                      'examTypeObj': obj, 'lang': 'en'},
                     {'X-Requested-With': 'XMLHttpRequest', 'Referer': ref, 'Origin': BASE})
        if st != 200:
            info[name] = st
            continue
        try:
            d = json.loads(raw.decode('utf-8', 'replace'))
            html = d['data']['htmlData']
        except Exception:
            info[name] = 'parsefail'
            continue
        ph, pj = paths(lv, turn, name)
        save(ph, html)
        save(pj, raw.decode('utf-8', 'replace'))
        info[name] = 'ok:%d' % len(html)
        time.sleep(random.uniform(1.2, 2.4))
    ok = all(str(v).startswith(('ok:', 'cached')) for v in info.values())
    return ok, info

def main():
    exams = json.load(open('recon/exams_found.json', encoding='utf-8'))
    order = [(e[0], e[1] * 100 + e[2]) for e in exams]
    # finish partial exams first (fewest missing files)
    def missing(j):
        return sum(0 if have(j[0], j[1], n) else 1 for _, n in SECTIONS)
    order.sort(key=missing)
    print('total exams:', len(order), '| need work:', sum(1 for j in order if missing(j)))
    login()

    cur_nonce, cur_ref, cur_key = None, None, None
    for i, (lv, turn) in enumerate(order, 1):
        miss = missing((lv, turn))
        if miss == 0:
            continue
        ref = '%s/en/jlpt-%s-test-%d/' % (BASE, lv, turn)
        if (lv, turn) != cur_key or cur_nonce is None:
            st, raw = go(ref)
            if st != 200:
                print('  [%3d] %s %s PAGE %s' % (i, lv, turn, st))
                continue
            m = re.search(r"jlptExamShowAjax\s*=\s*\{[^}]*nonce:\s*'([0-9a-f]+)'",
                          raw.decode('utf-8', 'replace'))
            cur_nonce = m.group(1) if m else None
            cur_ref, cur_key = ref, (lv, turn)
            time.sleep(random.uniform(1.0, 2.0))
        if not cur_nonce:
            print('  [%3d] %s %s NO NONCE' % (i, lv, turn))
            continue
        ok, info = harvest(lv, turn, cur_nonce, cur_ref)
        print('  [%3d/%3d] %-3s %s miss=%d ok=%s %s' % (i, len(order), lv, turn, miss, ok, info))
        # nonce expired -> force refresh next loop
        if any(v in (400, 403) for v in info.values()):
            cur_nonce = None
        if STATS['429'] > 25:
            print('  cooling down 60s')
            time.sleep(60)
            STATS['429'] = 0

    # summary
    done = sum(1 for lv, t in order if missing((lv, t)) == 0)
    print('\nCOMPLETE: %d / %d exams' % (done, len(order)))
    print('429 retries:', STATS['429'])

if __name__ == '__main__':
    main()
