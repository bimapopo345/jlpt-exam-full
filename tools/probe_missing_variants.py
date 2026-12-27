"""Probe name variants for the 3 media that 404 on the source."""
import urllib.request, urllib.error, itertools, sys, io

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120 Safari/537.36'


def head(url):
    try:
        r = urllib.request.Request(url, headers={'User-Agent': UA, 'Referer': 'https://testjlpt.com/'})
        with urllib.request.urlopen(r, timeout=30) as resp:
            return resp.status, len(resp.read())
    except urllib.error.HTTPError as e:
        return e.code, 0
    except Exception as e:
        return 'ERR', 0


print('=== N5 shin4 images ===')
base = 'https://testjlpt.com/wp-content/uploads/jlptn5img/'
cands = [
    'ShinN5D4dk32.jpg', 'ShinN5D4dk32-kotae.jpg',
    'ShinN5D4dk32.kotae.jpg', 'Shin4N5dk32.jpg', 'Shin4N5dk32-kotae.jpg',
    'ShinN5D4dk32.JPG', 'shinN5D4dk32.jpg', 'ShinN5D4dk32-1.jpg',
    'ShinN5D4dk32_1.jpg', 'N5D4dk32.jpg', 'ShinN5dk32.jpg',
    'ShinN5D4dk3 2.jpg', 'ShinN5D4dk32 .jpg',
]
for c in cands:
    st, n = head(base + urllib.parse.quote(c))
    print('  %-28s %s %s' % (c, st, n))

print()
print('=== N2 202307 audio MD4 ===')
base2 = 'https://testjlpt.com/wp-content/uploads/jlptn2aud/u202307/'
for c in ['JLPTN2-202307-MD4 (10).m4a', 'JLPTN2-202307-MD4 (11).m4a',
          'JLPTN2-202307-MD4 (12).m4a', 'JLPTN2-202307-MD5 (1).m4a',
          'JLPTN2-202307-MD4(11).m4a', 'JLPTN2-202307-MD4 (11).mp3']:
    st, n = head(base2 + urllib.parse.quote(c))
    print('  %-28s %s %s' % (c, st, n))
