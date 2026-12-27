"""Download every image + audio referenced by the parsed JSON into media/."""
import json, os, sys, io, re, hashlib, time
import urllib.request, urllib.parse
from concurrent.futures import ThreadPoolExecutor, as_completed

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
MEDIA = 'media'


def url_to_rel(url):
    """Map a testjlpt.com uploads URL onto media/<dir>/<file>."""
    p = urllib.parse.urlparse(url)
    path = urllib.parse.unquote(p.path)
    m = re.search(r'/wp-content/uploads/(.+)$', path)
    rel = m.group(1) if m else path.strip('/')
    rel = rel.replace(':', '_')
    return rel


def collect():
    urls = set()
    for lv in os.listdir('json'):
        d = os.path.join('json', lv)
        if not os.path.isdir(d):
            continue
        for fn in os.listdir(d):
            if not fn.endswith('.json'):
                continue
            e = json.load(open(os.path.join(d, fn), encoding='utf-8'))
            for s in e['sections']:
                for q in s['questions']:
                    urls.update(q['images'])
                    urls.update(a['src'] for a in q['audio'] if a.get('src'))
    return sorted(urls)


def download(url):
    rel = os.path.join(MEDIA, url_to_rel(url))
    if os.path.exists(rel) and os.path.getsize(rel) > 0:
        return rel, 'cached', os.path.getsize(rel)
    os.makedirs(os.path.dirname(rel), exist_ok=True)
    delay = 2.0
    for attempt in range(5):
        try:
            req = urllib.request.Request(url, headers={
                'User-Agent': UA, 'Referer': 'https://testjlpt.com/',
                'Accept': '*/*'})
            with urllib.request.urlopen(req, timeout=90) as r:
                data = r.read()
            tmp = rel + '.part'
            open(tmp, 'wb').write(data)
            os.replace(tmp, rel)
            return rel, 'ok', len(data)
        except urllib.error.HTTPError as e:
            if e.code in (429, 503):
                time.sleep(delay)
                delay = min(delay * 2, 45)
                continue
            return rel, 'http%d' % e.code, 0
        except Exception as e:
            time.sleep(delay)
            delay = min(delay * 2, 45)
    return rel, 'fail', 0


def main():
    urls = collect()
    print('media urls:', len(urls))
    ok = fail = 0
    with ThreadPoolExecutor(max_workers=4) as ex:
        futs = [ex.submit(download, u) for u in urls]
        for i, f in enumerate(as_completed(futs), 1):
            rel, st, n = f.result()
            if st in ('ok', 'cached'):
                ok += 1
            else:
                fail += 1
                print('  FAIL', st, rel)
            if i % 50 == 0:
                print('  %d/%d  ok=%d fail=%d' % (i, len(urls), ok, fail))
    print('\nDONE ok=%d fail=%d of %d' % (ok, fail, len(urls)))


if __name__ == '__main__':
    main()
