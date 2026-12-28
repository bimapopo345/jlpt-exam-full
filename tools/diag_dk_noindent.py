import re, glob, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

shown = 0
for path in sorted(glob.glob('raw/*/*/*.html')):
    h = open(path, encoding='utf-8', errors='replace').read()
    for b in re.split(r'<li class="examListItem[^"]*">', h)[1:]:
        ex = re.search(r'data-examtype="(\w+)"', b)
        if not ex or ex.group(1) != 'dkType':
            continue
        qt = re.search(r'<div class="examQuestionText">(.*?)</div>\s*<ol', b, re.S)
        body = qt.group(1) if qt else ''
        if 'jlpt-dk-indent' in body:
            continue
        shown += 1
        if shown > 4:
            raise SystemExit
        print('=' * 25, path, 'block', shown)
        print('length:', len(body))
        print(body[:1200])
        print()
