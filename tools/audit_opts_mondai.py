import json, glob, sys, io, collections
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

by_mondai = collections.Counter()
for f in sorted(glob.glob('json/*/*.json')):
    if '_index' in f or '_missing' in f:
        continue
    e = json.load(open(f, encoding='utf-8'))
    for s in e['sections']:
        for q in s['questions']:
            if len(q['options']) != 4:
                by_mondai[(s['key'], q['mondai'], len(q['options']))] += 1
print('non-4-option questions grouped by mondai:')
for k, v in sorted(by_mondai.items(), key=lambda x: -x[1]):
    print('  section=%-16s mondai=%-8s options=%d  count=%d' % (k[0], k[1], k[2], v))
