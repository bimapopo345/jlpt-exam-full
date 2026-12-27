"""Audit dataset completeness: answers, options, images, audio, transcripts."""
import json, glob, os, sys, io, collections
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

tot = collections.Counter()
per_cat = collections.Counter()
missing = []

for f in sorted(glob.glob('json/*/*.json')):
    if '_index' in f:
        continue
    e = json.load(open(f, encoding='utf-8'))
    for s in e['sections']:
        for q in s['questions']:
            tot['q'] += 1
            per_cat[q['category']] += 1
            if q['answer'] is None:
                tot['no_answer'] += 1
            if len(q['options']) < 2:
                tot['no_options'] += 1
            if len(q['options']) == 4:
                tot['four_options'] += 1
            for img in q['images']:
                tot['img'] += 1
                if not img['available']:
                    tot['img_missing'] += 1
                    missing.append(('img', f, s['key'], q['q_no'], img['url']))
            for a in q['audio']:
                tot['audio'] += 1
                if not a['available']:
                    tot['audio_missing'] += 1
                    missing.append(('audio', f, s['key'], q['q_no'], a['src']))
            if s['key'] == 'choukai':
                tot['choukai'] += 1
                if q['script']:
                    tot['choukai_with_script'] += 1
            if q['passage']:
                tot['with_passage'] += 1

print('=== TOTALS ===')
for k, v in sorted(tot.items()):
    print('  %-22s %d' % (k, v))
print('\n=== CATEGORIES ===')
for k, v in per_cat.most_common():
    print('  %-20s %d' % (k, v))
print('\n=== MISSING MEDIA (%d) ===' % len(missing))
seen = set()
for kind, f, sec, qno, u in missing:
    if u in seen:
        continue
    seen.add(u)
    print('  %-6s %s %s q%s %s' % (kind, f, sec, qno, u))

json.dump([{'type': k, 'file': f, 'section': s, 'q_no': q, 'url': u}
           for k, f, s, q, u in missing],
          open('json/_missing_media.json', 'w', encoding='utf-8'),
          ensure_ascii=False, indent=1)
print('\nwrote json/_missing_media.json')
