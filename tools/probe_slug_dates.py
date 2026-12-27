import re, sys, io, urllib.request, urllib.parse, http.cookiejar
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120 Safari/537.36'
BASE = 'https://testjlpt.com'
CJ = http.cookiejar.CookieJar()
OP = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(CJ))
OP.addheaders = [('User-Agent', UA)]


def go(url):
    try:
        with OP.open(urllib.request.Request(url), timeout=45) as r:
            return r.status, r.read().decode('utf-8', 'replace')
    except urllib.error.HTTPError as e:
        return e.code, ''


for lv, slug in [('n4', 'shin1'), ('n4', 'zet1'), ('n5', 'shin1')]:
    url = '%s/en/jlpt-%s-test-%s/' % (BASE, lv, slug)
    st, h = go(url)
    print('=' * 20, lv, slug, st)
    for pat in [r'<title>(.*?)</title>',
                r'<meta name="description" content="(.*?)"',
                r'<h1[^>]*>(.*?)</h1>',
                r'(\d{4})年(\d{1,2})月']:
        for m in re.findall(pat, h, re.S)[:5]:
            print('   ', re.sub(r'\s+', ' ', str(m))[:150])
