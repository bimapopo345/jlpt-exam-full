import re, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

h = open('raw/n1/201007/bunpou_dokkai.html', encoding='utf-8', errors='replace').read()
for b in re.split(r'<li class="examListItem[^"]*">', h)[1:]:
    if 'name="bp_5_31"' not in b and 'name="bp_6_37"' not in b:
        continue
    ex = re.search(r'data-examtype="(\w+)"', b)
    print('=' * 30, 'examtype:', ex.group(1) if ex else None)
    qt = re.search(r'<div class="examQuestionText">(.*?)</div>\s*<ol', b, re.S)
    body = qt.group(1) if qt else ''
    for m in re.finditer(r'<(p|div)\b([^>]*)>(.*?)</\1>', body, re.S):
        cm = re.search(r'class="([^"]*)"', m.group(2))
        print('  class=%-22s badge=%-5s %s'
              % (cm.group(1) if cm else '(none)',
                 'j-waku-q' in m.group(3),
                 re.sub(r'<[^>]+>', '', m.group(3))[:70]))
    print()
