import re, sys

fn = sys.argv[1]
h = open(fn, encoding='utf-8', errors='replace').read()

# 1. show all inline <script> blocks without src
scripts = re.findall(r'<script(?![^>]*\bsrc=)[^>]*>(.*?)</script>', h, re.S)
print('inline scripts:', len(scripts))
for i, s in enumerate(scripts):
    s2 = s.strip()
    if len(s2) < 80:
        continue
    print('=' * 30, 'script', i, 'len', len(s2))
    print(s2[:1500])
    print('...')
