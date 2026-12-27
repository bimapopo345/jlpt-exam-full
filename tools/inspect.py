import re, sys, glob, os

def dump(fn):
    h = open(fn, encoding='utf-8', errors='replace').read()
    print('=' * 60)
    print(fn, len(h))
    links = sorted(set(re.findall(r'href="(https://testjlpt\.com/en/[^"]*)"', h)))
    tests = [l for l in links if 'test-' in l]
    print('test links:', len(tests))
    for t in tests[:80]:
        print('  ', t)

for fn in glob.glob('recon/*.html'):
    dump(fn)
