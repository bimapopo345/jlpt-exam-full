import json, glob, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

n = 0
with_res = 0
for f in sorted(glob.glob('json/*/*.json')):
    if '_index' in f:
        continue
    e = json.load(open(f, encoding='utf-8'))
    for s in e['sections']:
        for q in s['questions']:
            n += 1
            if 'audio' not in q:
                print('NO AUDIO KEY in', f, s['key'], q['q_no'])
                break
    if 'sections' in e and e['sections']:
        a = e['sections'][0]['questions'][0]
        if n > 0 and 'audio' not in a:
            print('first question keys:', list(a.keys()))
            break
    break

# collect resolved
cnt = 0
for f in sorted(glob.glob('json/*/*.json')):
    if '_index' in f:
        continue
    e = json.load(open(f, encoding='utf-8'))
    for s in e['sections']:
        for q in s['questions']:
            for a in q.get('audio', []):
                if a.get('resolved_src'):
                    cnt += 1
print('total resolved_src entries:', cnt)
