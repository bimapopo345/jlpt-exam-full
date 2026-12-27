"""Package listening audio into small per-exam archives and publish as GitHub
Release assets (Git LFS quota is exhausted on this account).

Layout: media/jlptnXaud/uYYYYMM/*.m4a -> jlpt-nX-YYYYMM.zip
Each archive expands to jlptNaud/uYYYYMM/... and belongs under media/.
"""
import os, sys, io, json, re, subprocess, zipfile, collections

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

REPO = 'bimapopo345/jlpt-exam-full'
TAG = 'audio-v1'
OUT = 'dist'
MAX_BYTES = 95 * 1024 * 1024


def sh(cmd):
    r = subprocess.run(cmd, shell=True, capture_output=True, text=True, encoding='utf-8')
    return (r.stdout or '').strip(), (r.stderr or '').strip(), r.returncode


def collect():
    """{level: {(year, month): [abs paths]}}"""
    out = collections.defaultdict(lambda: collections.defaultdict(list))
    for d in sorted(os.listdir('media')):
        m = re.match(r'jlpt(n[1-5])aud$', d)
        if not m:
            continue
        lv = m.group(1)
        for sub in sorted(os.listdir(os.path.join('media', d))):
            mm = re.match(r'u(\d{4})(\d{2})$', sub)
            if not mm:
                continue
            p = os.path.join('media', d, sub)
            for f in sorted(os.listdir(p)):
                if f.endswith('.m4a'):
                    out[lv][(int(mm.group(1)), int(mm.group(2)))].append(
                        os.path.join(p, f))
    return out


def write_zip(files, zpath):
    with zipfile.ZipFile(zpath, 'w', zipfile.ZIP_DEFLATED, compresslevel=1) as z:
        for f in files:
            z.write(f, os.path.relpath(f, 'media').replace('\\', '/'))
    return os.path.getsize(zpath)


def build():
    os.makedirs(OUT, exist_ok=True)
    groups = collect()
    assets = []
    for lv in ['n1', 'n2', 'n3', 'n4', 'n5']:
        for (year, month) in sorted(groups.get(lv, {})):
            files = groups[lv][(year, month)]
            turn = '%04d%02d' % (year, month)
            pend, pend_bytes, part = [], 0, 1

            def flush(pend, pend_bytes, part, final=False):
                if not pend:
                    return
                suffix = '' if part == 1 else '-p%d' % part
                name = 'jlpt-%s-%s%s.zip' % (lv, turn, suffix)
                zpath = os.path.join(OUT, name)
                size = write_zip(pend, zpath)
                assets.append((zpath, len(pend), size, lv, turn))
                print('  %-28s %3d files %7.1f MB' % (name, len(pend), size / 1048576))
                return [], 0, part + 1

            for f in files:
                sz = os.path.getsize(f)
                if pend and pend_bytes + sz > MAX_BYTES:
                    pend, pend_bytes, part = flush(pend, pend_bytes, part)
                pend.append(f)
                pend_bytes += sz
            flush(pend, pend_bytes, part, final=True)
    return assets


def main():
    print('=== packaging audio per exam ===')
    assets = build()
    total = sum(a[2] for a in assets)
    print('\ntotal: %d archives, %.1f MB' % (len(assets), total / 1048576))

    print('\n=== release %s ===' % TAG)
    out, err, rc = sh('gh release view %s --repo %s --json tagName' % (TAG, REPO))
    if rc != 0:
        notes = os.path.join(OUT, '_notes.md')
        with open(notes, 'w', encoding='utf-8') as fh:
            fh.write(
                '## JLPT listening audio (N1-N5)\n\n'
                'Audio for the **126-exam / 12581-question** dataset. JSON and every '
                'image are already in the repo (`json/`, `media/jlptnXimg/`).\n\n'
                'GitHub LFS quota cannot hold 2.28 GB, so audio ships as release assets '
                'grouped per exam. Each archive expands to `jlptNaud/uYYYYMM/...` and '
                'belongs under `media/`.\n\n'
                '### Install everything\n\n'
                '```bash\ngit clone https://github.com/%s.git\ncd jlpt-exam-full\n'
                'gh release download %s --repo %s --pattern "*.zip"\n'
                'for f in jlpt-n*-audio.zip; do unzip -o "$f" -d media/; done\n```\n\n'
                '### Install one exam (bot use)\n\n'
                '```bash\ngh release download %s --repo %s --pattern "jlpt-n3-201207.zip"\n'
                'unzip -o jlpt-n3-201207.zip -d media/\n```\n' % (REPO, TAG, REPO, TAG, REPO))
        o, e, rc2 = sh('gh release create %s --repo %s --title "JLPT listening audio (N1-N5)" '
                       '--notes-file "%s"' % (TAG, REPO, notes))
        print('  create rc=%d %s%s' % (rc2, o[:120], e[:160]))

    print('\n=== upload ===')
    ok = fail = 0
    for zpath, n, size, lv, turn in assets:
        o, e, rc = sh('gh release upload %s "%s" --repo %s --clobber' % (TAG, zpath, REPO))
        if rc == 0:
            ok += 1
        else:
            fail += 1
            print('  FAIL %s: %s' % (os.path.basename(zpath), (e or o)[:180]))
    print('  uploaded ok=%d fail=%d' % (ok, fail))

    print('\n=== verify ===')
    o, e, rc = sh('gh release view %s --repo %s --json tagName,assets' % (TAG, REPO))
    if rc == 0:
        d = json.loads(o)
        lst = d.get('assets', [])
        print('tag: %s | assets: %d | %.1f MB'
              % (d.get('tagName'), len(lst), sum(a['size'] for a in lst) / 1048576))
        for a in lst[:6]:
            print('   %-28s %7.1f MB' % (a['name'], a['size'] / 1048576))
        if len(lst) > 6:
            print('   ... %d more' % (len(lst) - 6))
    else:
        print('  verify failed:', e[:200])

    json.dump({'tag': TAG, 'repo': REPO, 'archive_count': len(assets),
               'total_bytes': total,
               'assets': [{'name': os.path.basename(p), 'files': n, 'bytes': s,
                           'level': lv, 'turn': turn} for p, n, s, lv, turn in assets]},
              open(os.path.join(OUT, 'release_manifest.json'), 'w', encoding='utf-8'),
              indent=1)


if __name__ == '__main__':
    main()
