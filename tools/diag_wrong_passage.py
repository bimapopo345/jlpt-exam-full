import json, glob, os, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

# show wrong-passage cases (bunpou/goi with passage)
shown = 0
for path in sorted(glob.glob('json/*/*.json')):
    if os.path.basename(path).startswith('_'):
        continue
    e = json.load(open(path, encoding='utf-8'))
    for s in e['sections']:
        for q in s['questions']:
            if q.get('passage') and q['category'] in ('bunpou', 'bunpou_fill',
                                                      'bunpou_ordering', 'goi'):
                shown += 1
                if shown > 3:
                    raise SystemExit
                print('=' * 25, path, q['q_id'], q['category'])
                print('PASSAGE:', repr(q['passage'])[:280])
                print('STEM   :', repr(q['stem'])[:280])
                print()
