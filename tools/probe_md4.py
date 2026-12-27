import urllib.request, urllib.error, urllib.parse
UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120 Safari/537.36'
base = 'https://testjlpt.com/wp-content/uploads/jlptn2aud/u202307/'
cands = [
    'JLPTN2-202307-MD4%20(11).m4a',
    'JLPTN2-202307-MD4%20(10).m4a',
    'JLPTN2-202307-MD4%20(11).mp3',
    'JLPTN2-202307-MD4(11).m4a',
    'JLPTN2-202307-MD4%20(11).M4A',
    'JLPTN2-202307-MD5%20(1).m4a',
]
for c in cands:
    u = base + c
    try:
        r = urllib.request.Request(u, headers={'User-Agent': UA, 'Referer': 'https://testjlpt.com/'})
        with urllib.request.urlopen(r, timeout=30) as resp:
            print(resp.status, len(resp.read()), c)
    except urllib.error.HTTPError as e:
        print(e.code, c)
    except Exception as e:
        print('ERR', c, type(e).__name__)
