"""Full enumeration of every exam link across all index pages (incl. pagination + special slugs)."""
import re, sys, io, json, urllib.request, urllib.parse, http.cookiejar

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


go(BASE + '/wp-login.php', {'log': 'bimapopo345@gmail.com', 'pwd': 'Bima1234',
                            'wp-submit': 'Log In', 'redirect_to': BASE + '/en/', 'testcookie': '1'})

all_found = {}
for lv in ['n1', 'n2', 'n3', 'n4', 'n5']:
    found = []
    page = 1
    while True:
        url = '%s/en/jlpt-%s-exams/' % (BASE, lv) if page == 1 else \
              '%s/en/jlpt-%s-exams/%d/' % (BASE, lv, page)
        st, html = go(url)
        if st != 200:
            break
        # every exam link for this level: test-<digits> or test-<slug>
        links = re.findall(r'/en/jlpt-%s-test-([a-zA-Z0-9]+)' % lv, html)
        new = [l for l in links if l not in found]
        for l in links:
            if l not in found:
                found.append(l)
        print('%-3s page %d status=%d links=%d new=%d' % (lv, page, st, len(links), len(new)))
        if not new:
            break
        page += 1
        if page > 10:
            break
    all_found[lv] = found
    print('   ->', lv, len(found), sorted(found))

json.dump(all_found, open('recon/exams_all_slugs.json', 'w', encoding='utf-8'),
          ensure_ascii=False, indent=1)

total = sum(len(v) for v in all_found.values())
print('\nTOTAL exam links:', total)
special = {lv: [t for t in ts if not t.isdigit()] for lv, ts in all_found.items()}
print('special slugs:', {k: v for k, v in special.items() if v})
