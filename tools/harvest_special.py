"""Harvest the special-slug exams (shin1..8, zet1..3) that the date brute-force missed."""
import re, sys, io, json, os, time, random
import urllib.request, urllib.parse, http.cookiejar

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
BASE = 'https://testjlpt.com'
SECTIONS = [('mg', 'moji_goi'), ('bp,dk', 'bunpou_dokkai'), ('ck', 'choukai')]

CJ = http.cookiejar.CookieJar()
OP = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(CJ))
OP.addheaders = [('User-Agent', UA)]


def go(url, data=None, hd=None, tries=5):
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
                time.sleep(delay)
                delay = min(delay * 1.8, 60)
                continue
            return e.code, b''
        except Exception:
            time.sleep(delay)
            delay = min(delay * 1.8, 60)
    return 0, b''


go(BASE + '/wp-login.php', {'log': 'bimapopo345@gmail.com', 'pwd': 'Bima1234',
                            'wp-submit': 'Log In', 'redirect_to': BASE + '/en/', 'testcookie': '1'})

slugs = json.load(open('recon/exams_all_slugs.json', encoding='utf-8'))
jobs = [(lv, s) for lv, ss in slugs.items() for s in ss if not s.isdigit()]
print('special-slug exams:', len(jobs))

manifest = []
for i, (lv, slug) in enumerate(jobs, 1):
    ref = '%s/en/jlpt-%s-test-%s/' % (BASE, lv, slug)
    st, raw = go(ref)
    if st != 200:
        print('  [%2d/%2d] %-3s %-6s PAGE %s' % (i, len(jobs), lv, slug, st))
        continue
    html = raw.decode('utf-8', 'replace')
    m = re.search(r"jlptExamShowAjax\s*=\s*\{[^}]*nonce:\s*'([0-9a-f]+)'", html)
    nonce = m.group(1) if m else None
    title = re.search(r'<title>(.*?)</title>', html, re.S)
    title = title.group(1).strip() if title else ''
    if not nonce:
        print('  [%2d/%2d] %-3s %-6s NO NONCE' % (i, len(jobs), lv, slug))
        continue

    info = {}
    for obj, name in SECTIONS:
        st2, body = go(BASE + '/wp-admin/admin-ajax.php',
                       {'action': 'jlptExamShow_New', '_ajax_nonce': nonce,
                        'examLevel': lv, 'examTurn': slug,
                        'examTypeObj': obj, 'lang': 'en'},
                       {'X-Requested-With': 'XMLHttpRequest', 'Referer': ref, 'Origin': BASE})
        if st2 != 200:
            info[name] = st2
            continue
        try:
            d = json.loads(body.decode('utf-8', 'replace'))
            h2 = d['data']['htmlData']
        except Exception:
            info[name] = 'parsefail'
            continue
        d_dir = 'raw/%s/%s' % (lv, slug)
        os.makedirs(d_dir, exist_ok=True)
        open(d_dir + '/' + name + '.html', 'w', encoding='utf-8').write(h2)
        open(d_dir + '/' + name + '.json', 'w', encoding='utf-8').write(body.decode('utf-8', 'replace'))
        info[name] = 'ok:%d' % len(h2)
        time.sleep(random.uniform(1.2, 2.2))
    ok = all(str(v).startswith('ok:') for v in info.values())
    print('  [%2d/%2d] %-3s %-6s ok=%-5s %s | %s' %
          (i, len(jobs), lv, slug, ok, info, title[:40]))
    manifest.append({'level': lv, 'slug': slug, 'title': title, 'ok': ok, 'sections': info})

json.dump(manifest, open('recon/special_harvest.json', 'w', encoding='utf-8'),
          ensure_ascii=False, indent=1)
print('\ndone:', sum(1 for m in manifest if m['ok']), '/', len(jobs))
