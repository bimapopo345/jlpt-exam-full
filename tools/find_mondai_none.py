import json, glob, sys, io, collections, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

# Which files/questions have mondai None?
files = collections.Counter()
for f in sorted(glob.glob('json/*/*.json')):
    if '_index' in f or '_missing' in f:
        continue
    e = json.load(open(f, encoding='utf-8'))
    for s in e['sections']:
        for q in s['questions']:
            if q['mondai'] is None:
                files[(f, s['key'])] += 1
print('files with mondai=None:')
for k, v in files.items():
    print('  ', k, v)
