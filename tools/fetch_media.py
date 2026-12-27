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
            if not fn.endswith('.json') or fn.startswith('_'):
                continue
            e = json.load(open(os.path.join(d, fn), encoding='utf-8'))
            if 'sections' not in e:
                continue
            for s in e['sections']:
                for q in s['questions']:
                    for img in q['images']:
                        # postprocess.py rewrites images into {url, local, available}
                        urls.add(img['url'] if isinstance(img, dict) else img)
                    for a in q['audio']:
                        if a.get('src'):
                            urls.add(a['src'])
    return sorted(urls)


def url_candidates(url):
    """Some audio URLs on the source use a broken 'MDs' marker where the real
    file is 'MD1'. Verified: JLPTN1-201012-MDs (1).m4a -> 404,
    JLPTN1-201012-MD1 (1).m4a -> 200. Yield the original first, then fixes."""
    yield url
    # source URLs are percent-encoded ("%20(1)"), so match both forms
    fixed = re.sub(r'MD([sS])((?:\s|%20)*\(\d+\))?\.', r'MD1\2.', url)
    if fixed != url:
        yield fixed
        yield fixed.replace('%20', ' ')


def download(url):
    rel = os.path.join(MEDIA, url_to_rel(url))
    if os.path.exists(rel) and os.path.getsize(rel) > 0:
        return rel, 'cached', os.path.getsize(rel)
    os.makedirs(os.path.dirname(rel), exist_ok=True)
    delay = 2.0
    last = 'fail'
    for candidate in url_candidates(url):
        for attempt in range(4):
            try:
                req = urllib.request.Request(candidate, headers={
                    'User-Agent': UA, 'Referer': 'https://testjlpt.com/',
                    'Accept': '*/*'})
                with urllib.request.urlopen(req, timeout=90) as r:
                    data = r.read()
                tmp = rel + '.part'
                open(tmp, 'wb').write(data)
                os.replace(tmp, rel)
                return rel, 'ok' if candidate == url else 'ok-fixed', len(data)
            except urllib.error.HTTPError as e:
                if e.code in (429, 503):
                    time.sleep(delay)
                    delay = min(delay * 2, 45)
                    continue
                last = 'http%d' % e.code
                break  # try next candidate variant
            except Exception:
                time.sleep(delay)
                delay = min(delay * 2, 45)
    return rel, last, 0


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
            elif st == 'ok-fixed':
                ok += 1
                print('  FIXED MDs->MD1:', rel)
            else:
                fail += 1
                print('  FAIL', st, rel)
            if i % 50 == 0:
                print('  %d/%d  ok=%d fail=%d' % (i, len(urls), ok, fail))
    print('\nDONE ok=%d fail=%d of %d' % (ok, fail, len(urls)))


if __name__ == '__main__':
    main()
