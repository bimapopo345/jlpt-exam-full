"""Try the Wayback Machine for the 3 media files that 404 on the live source."""
import urllib.request, urllib.error, urllib.parse, json, sys, io

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120 Safari/537.36'

TARGETS = [
    'https://testjlpt.com/wp-content/uploads/jlptn2aud/u202307/JLPTN2-202307-MD4%20(11).m4a',
    'https://testjlpt.com/wp-content/uploads/jlptn5img/ShinN5D4dk32.jpg',
    'https://testjlpt.com/wp-content/uploads/jlptn5img/ShinN5D4dk32-kotae.jpg',
]

for t in TARGETS:
    api = 'https://archive.org/wayback/available?url=' + urllib.parse.quote(t, safe='')
    try:
        r = urllib.request.Request(api, headers={'User-Agent': UA})
        with urllib.request.urlopen(r, timeout=45) as resp:
            d = json.loads(resp.read().decode())
        snap = d.get('archived_snapshots', {}).get('closest')
        print(t.split('/')[-1])
        print('   ->', snap if snap else 'NO SNAPSHOT')
    except Exception as e:
        print(t.split('/')[-1], 'ERR', type(e).__name__, e)
