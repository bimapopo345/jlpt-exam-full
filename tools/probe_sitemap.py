import re, sys, io, json
import urllib.request, urllib.parse
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36'
BASE = 'https://testjlpt.com'

def get(url, accept='*/*'):
    r = urllib.request.Request(url, headers={'User-Agent': UA, 'Accept': accept})
    try:
        with urllib.request.urlopen(r, timeout=60) as resp:
            return resp.status, resp.read().decode('utf-8', 'replace')
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode('utf-8', 'replace')
    except Exception as e:
        return 0, str(e)

print('### sitemap index')
for p in ['/wp-sitemap.xml', '/sitemap_index.xml', '/sitemap.xml', '/robots.txt']:
    st, b = get(BASE + p)
    print('%-22s %s len=%d' % (p, st, len(b)))
    if st == 200 and len(b) < 3000:
        print('   ', b[:800].replace('\n', ' '))
