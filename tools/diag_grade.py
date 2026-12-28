import json, glob, os, sys, io, collections
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

exam = json.load(open('json/n3/201207.json', encoding='utf-8'))
for s in exam['sections']:
    nos = [q['q_no'] for q in s['questions']]
    dup = [k for k, v in collections.Counter(nos).items() if v > 1]
    print('%-16s count=%-3d unique q_no=%-3d duplicates=%s'
          % (s['key'], len(nos), len(set(nos)), dup[:10]))

print()
print('--- passage coverage across dataset ---')
tot = with_pass = 0
empty_str = 0
for path in glob.glob('json/*/*.json'):
    if os.path.basename(path).startswith('_'):
        continue
    e = json.load(open(path, encoding='utf-8'))
    for s in e['sections']:
        for q in s['questions']:
            tot += 1
            if q['passage']:
                with_pass += 1
            elif q['passage'] == '':
                empty_str += 1
print('total:', tot, '| passage non-null:', with_pass, '| empty string:', empty_str)

print()
print('--- dokkai questions sample: is passage inside stem? ---')
e = json.load(open('json/n2/201207.json', encoding='utf-8'))
for s in e['sections']:
    if s['key'] != 'bunpou_dokkai':
        continue
    for q in s['questions']:
        if q['subgroup'] == 'dokkai':
            print('q_no', q['q_no'], 'mondai', q['mondai'], 'category', q['category'])
            print('passage:', repr(q['passage'])[:100])
            print('stem[:300]:', q['stem'][:300])
            print()
            break
    break
