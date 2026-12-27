"""Categorise every question that does not have exactly 4 options."""
import json, glob, sys, io, collections
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

buckets = collections.Counter()
samples = collections.defaultdict(list)

for f in sorted(glob.glob('json/*/*.json')):
    if '_index' in f or '_missing' in f:
        continue
    e = json.load(open(f, encoding='utf-8'))
    for s in e['sections']:
        for q in s['questions']:
            n = len(q['options'])
            if n == 4:
                continue
            key = '%s/%dopts' % (s['key'], n)
            buckets[key] += 1
            if len(samples[key]) < 3:
                samples[key].append({
                    'file': f, 'section': s['key'], 'q_no': q['q_no'],
                    'mondai': q['mondai'], 'category': q['category'],
                    'stem': (q['stem'] or '')[:120],
                    'opts': [o['text'][:40] for o in q['options']],
                    'answer': q['answer'],
                })

total = 0
print('=== non-4-option buckets ===')
for k, v in sorted(buckets.items(), key=lambda x: -x[1]):
    total += v
    print('  %-28s %d' % (k, v))
print('  TOTAL:', total)

print('\n=== samples ===')
for k, items in samples.items():
    print('\n---', k)
    for it in items:
        print('  ', it['file'], it['section'], 'q%s' % it['q_no'],
              it['mondai'], 'cat=%s' % it['category'], 'ans=%s' % it['answer'])
        print('     stem:', it['stem'])
        print('     opts:', it['opts'])
